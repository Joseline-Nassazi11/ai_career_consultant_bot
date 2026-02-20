"""
AI Career Consultant Bot - Modular Version
Main application file using clean module structure

Architecture:
- config.py: All configuration constants
- knowledge_base.py: Career documents and RAG setup
- tools.py: Career consultant tools
- utils.py: Retry logic, sanitization, rate limiting, cost tracking
- rag_engine.py: Query translation, summarization, tool processing
- export_utils.py: PDF, JSON, TXT export
- ui_components.py: Reusable UI elements and CSS
- analytics.py: Analytics dashboard
"""

import streamlit as st
import os
import logging
from datetime import datetime
from collections import deque
from langchain_openai import ChatOpenAI

# Import all modules
from core.config import (
    PAGE_TITLE, PAGE_ICON, LAYOUT, INITIAL_SIDEBAR_STATE,
    DEFAULT_MODEL, DEFAULT_TEMPERATURE, MAX_TOKENS,
    MAX_INPUT_LENGTH, RATE_LIMIT_REQUESTS
)
from agents.knowledge_base import create_knowledge_base
from agents.rag_engine import process_with_tools
from utils.utils import sanitize_input, check_rate_limit, calculate_cost, estimate_tokens
from ui.ui_components import (
    CUSTOM_CSS, render_hero_header, render_sidebar_brand, render_input_hint
)
from ui.analytics import render_analytics_dashboard

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

#  Page config 
st.set_page_config(
    page_title=PAGE_TITLE,
    page_icon=PAGE_ICON,
    layout=LAYOUT,
    initial_sidebar_state=INITIAL_SIDEBAR_STATE
)

# CSS
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# SESSION STATE INITIALIZATION

def initialize_session_state():
    """Initialize session state with default values using constants."""
    defaults = {
        "messages":           [],
        "tool_log":           [],
        "cost_log":           [],
        "query_log":          [],
        "request_timestamps": deque(maxlen=RATE_LIMIT_REQUESTS),
        "active_tab":         "💬 Chat",
        "custom_documents":   [],
        "user_preferences":   {
            "model": DEFAULT_MODEL,
            "temperature": DEFAULT_TEMPERATURE,
        }
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v



# MAIN APP

def main():
    """Main application entry point."""
    initialize_session_state()

    # SIDEBAR 
    with st.sidebar:
        render_sidebar_brand()

        # API Key - Hidden (loads from .env only)
        st.markdown('<div class="sidebar-card">', unsafe_allow_html=True)
        st.markdown('<div class="sidebar-header">🔑 Connection</div>', unsafe_allow_html=True)

        # Load from .env file only (no input box)
        api_key = os.getenv("OPENAI_API_KEY", "")

        if api_key:
            st.success("✅ Connected")

            if "vectorstore" not in st.session_state:
                with st.spinner("Building knowledge base…"):
                    try:
                        # @st.cache_resource can hash the argument without a TypeError.
                        custom_docs = st.session_state.get("custom_documents") or []
                        st.session_state.vectorstore = create_knowledge_base(
                            tuple(custom_docs)
                        )
                    except Exception as e:
                        st.error(f"❌ {e}")
                        st.stop()
        else:
            st.error("❌ No API key found")
            st.info("💡 Check your `.env` file has: `OPENAI_API_KEY=sk-...`")
            st.stop()

        st.markdown('</div>', unsafe_allow_html=True)

        # Document Upload
        st.markdown('<div class="sidebar-card">', unsafe_allow_html=True)
        st.markdown('<div class="sidebar-header">📄 Custom Documents</div>', unsafe_allow_html=True)
        uploaded_files = st.file_uploader(
            "Upload additional knowledge",
            type=['txt', 'md'],
            accept_multiple_files=True,
            label_visibility="collapsed",
            key="doc_uploader"
        )

        if uploaded_files:
            new_docs = []
            for file in uploaded_files:
                content = file.read().decode('utf-8')
                new_docs.append(content)

            if new_docs != st.session_state.get("custom_documents", []):
                st.session_state.custom_documents = new_docs
                with st.spinner("Updating knowledge base..."):
                    # Clear cache to force rebuild with custom documents
                    # Without this, @st.cache_resource returns the old vector store
                    create_knowledge_base.clear()
                    st.session_state.vectorstore = create_knowledge_base(tuple(new_docs))
                st.success(f"✅ Added {len(new_docs)} documents to knowledge base")
        
        # Handle case when user removes all uploaded files
        elif st.session_state.get("custom_documents"):
            st.session_state.custom_documents = []
            with st.spinner("Resetting to base knowledge..."):
                create_knowledge_base.clear()
                st.session_state.vectorstore = create_knowledge_base()
            st.info("↻ Reset to base career knowledge")
        
        # Show current custom doc count
        if st.session_state.get("custom_documents"):
            st.caption(f"📎 {len(st.session_state.custom_documents)} custom doc(s) active")
        
        st.markdown('</div>', unsafe_allow_html=True)

        # Model Settings
        st.markdown('<div class="sidebar-card">', unsafe_allow_html=True)
        st.markdown('<div class="sidebar-header">⚙️ Model Settings</div>', unsafe_allow_html=True)

        saved_model = st.session_state.user_preferences.get("model", DEFAULT_MODEL)
        model_options = ["gpt-4o-mini", "gpt-4o", "gpt-3.5-turbo"]

        model = st.selectbox(
            "Model",
            model_options,
            index=model_options.index(saved_model) if saved_model in model_options else 0,
            label_visibility="collapsed"
        )
        st.session_state.user_preferences["model"] = model

        st.caption("Creativity level")
        temperature = st.slider(
            "Creativity",
            0.0, 1.0,
            st.session_state.user_preferences.get("temperature", DEFAULT_TEMPERATURE),
            0.1,
            label_visibility="collapsed"
        )
        st.session_state.user_preferences["temperature"] = temperature
        st.markdown('</div>', unsafe_allow_html=True)

        # Live Stats
        st.markdown('<div class="sidebar-card">', unsafe_allow_html=True)
        st.markdown('<div class="sidebar-header">📊 Session Stats</div>', unsafe_allow_html=True)

        stats_container = st.container()
        with stats_container:
            total_messages = len(st.session_state.get("messages", []))
            total_tools    = len(st.session_state.get("tool_log", []))
            total_cost     = sum(c.get("cost", 0) for c in st.session_state.get("cost_log", []))

            sc1, sc2 = st.columns(2)
            sc1.metric("Messages", total_messages)
            sc2.metric("Tools", total_tools)
            st.metric("Est. Cost", f"${total_cost:.4f}")

        st.markdown('</div>', unsafe_allow_html=True)

        # Rate Limit
        st.markdown('<div class="sidebar-card">', unsafe_allow_html=True)
        st.markdown('<div class="sidebar-header">⚡ Usage</div>', unsafe_allow_html=True)
        remaining = RATE_LIMIT_REQUESTS - len(
            st.session_state.get("request_timestamps", []))
        st.progress(remaining / RATE_LIMIT_REQUESTS,
                    text=f"{remaining}/{RATE_LIMIT_REQUESTS} requests left")
        st.markdown('</div>', unsafe_allow_html=True)

        # Actions
        st.markdown('<div class="sidebar-card">', unsafe_allow_html=True)
        st.markdown('<div class="sidebar-header">🎛️ Actions</div>', unsafe_allow_html=True)
        if st.button("🗑️ Clear Chat"):
            for k in ["messages", "tool_log", "cost_log", "query_log"]:
                st.session_state[k] = []
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

        # MCP Info
        st.markdown("""
<div class="sidebar-card" style="border:1px solid rgba(99,102,241,0.3); background:rgba(99,102,241,0.08);">
  <div class="sidebar-header">🔌 MCP Server</div>
  <p style="font-size:0.8rem; opacity:0.75; margin:0;">
    Tools available as MCP server.<br>
    Run: <code style="background:rgba(255,255,255,0.1);padding:2px 5px;border-radius:4px;">python mcp_server.py</code>
  </p>
</div>
""", unsafe_allow_html=True)

    # HERO HEADER
    render_hero_header()

    # TABS 
    tab_chat, tab_analytics, tab_about = st.tabs(["💬 Chat", "📊 Analytics", "ℹ️ About"])

    # CHAT TAB 
    with tab_chat:
        st.markdown('<span class="section-header">💬 Career Guidance Chat</span>', unsafe_allow_html=True)
        st.markdown(
            "Get personalised career guidance: job market insights, salary analysis, "
            "skills gap assessment, and transition planning."
        )

        # Render message history
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

                if message.get("translated_query") and \
                   message["translated_query"] != message.get("original_query"):
                    st.caption(f"🔍 Translated query: *{message['translated_query']}*")

                if message.get("tool_calls"):
                    for tc in message["tool_calls"]:
                        with st.expander(f"🛠️ Tool used: {tc['name']}", expanded=False):
                            st.markdown("**Input:**")
                            st.code(str(tc["input"])[:300], language="json")
                            st.markdown("**Result:**")
                            st.code(str(tc["result"])[:500], language="json")

                if message.get("sources"):
                    with st.expander("📚 Knowledge Base Sources"):
                        docs_scores = message.get("docs_scores", [])
                        for i, (doc, score) in enumerate(docs_scores, 1):
                            # Clamp to 0–100 range to handle L2 distances > 1
                            relevance = max(0.0, min(100.0, (1 - score) * 100))
                            st.info(f"**Source {i}** (relevance: {relevance:.1f}%): {doc.page_content[:300]}…")

        render_input_hint()

        if prompt := st.chat_input("Ask me anything about your career…"):
            # Rate limit check
            allowed, wait = check_rate_limit()
            if not allowed:
                st.warning(f"⏳ Rate limit reached. Please wait {wait:.0f}s before sending again.")
                st.stop()

            # Sanitize input
            prompt = sanitize_input(prompt.strip())

            if not prompt:
                st.warning("Please enter a message.")
                st.stop()
            if len(prompt) > MAX_INPUT_LENGTH:
                st.warning(f"Message too long (max {MAX_INPUT_LENGTH} characters).")
                st.stop()

            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            # : Build the full assistant message dict in session state
            # BEFORE calling st.rerun() so history is always consistent.
            # All UI rendering for this turn happens here; st.rerun() is called
            # only after everything is safely stored in session state.
            with st.chat_message("assistant"):
                with st.spinner("Thinking…"):
                    try:
                        model_name  = st.session_state.user_preferences.get("model", DEFAULT_MODEL)
                        temperature = st.session_state.user_preferences.get("temperature", DEFAULT_TEMPERATURE)

                        llm = ChatOpenAI(
                            model=model_name,
                            temperature=temperature,
                            max_tokens=MAX_TOKENS
                        )
                        result = process_with_tools(
                            prompt,
                            st.session_state.messages[:-1],
                            llm,
                            st.session_state.vectorstore
                        )

                        response     = result["response"]
                        translated_q = result["translated_query"]
                        tool_calls   = result["tool_calls"]
                        sources      = result["sources"]
                        docs_scores  = result.get("docs_scores", [])

                        st.markdown(response)

                        if translated_q != prompt:
                            st.caption(f"🔍 Translated query: *{translated_q}*")

                        for tc in tool_calls:
                            st.session_state.tool_log.append(tc["name"])
                            with st.expander(f"🛠️ Tool used: {tc['name']}", expanded=True):
                                st.markdown("**Input:**")
                                st.code(str(tc["input"])[:300], language="json")
                                st.markdown("**Result:**")
                                st.code(str(tc["result"])[:500], language="json")

                        if sources:
                            with st.expander("📚 Knowledge Base Sources"):
                                for i, (doc, score) in enumerate(docs_scores, 1):
                                    # Clamp to 0–100 to handle L2 distances > 1
                                    relevance = max(0.0, min(100.0, (1 - score) * 100))
                                    st.info(f"**Source {i}** (relevance: {relevance:.1f}%): {doc.page_content[:300]}…")

                        cost   = calculate_cost(prompt + translated_q, response, model_name)
                        tokens = estimate_tokens(prompt + response)
                        st.session_state.cost_log.append(
                            {"cost": cost, "tokens": tokens,
                             "timestamp": datetime.now().isoformat()}
                        )

                        st.session_state.query_log.append({
                            "original":     prompt,
                            "translated":   translated_q,
                            "tools_called": [tc["name"] for tc in tool_calls]
                        })

                        # Store complete assistant message before rerun
                        st.session_state.messages.append({
                            "role":             "assistant",
                            "content":          response,
                            "original_query":   prompt,
                            "translated_query": translated_q,
                            "tool_calls":       tool_calls,
                            "sources":          [d.page_content[:300] for d in sources],
                            "docs_scores":      docs_scores
                        })

                        st.rerun()

                    except ConnectionError as e:
                        st.error("🌐 **Connection Error**: Unable to reach OpenAI API. Please check your internet connection.")
                        logger.error(f"Connection error: {e}", exc_info=True)
                    except TimeoutError as e:
                        st.error("⏱️ **Timeout Error**: The request took too long. Please try again.")
                        logger.error(f"Timeout error: {e}", exc_info=True)
                    except ValueError as e:
                        st.error(f"⚠️ **Input Error**: {str(e)}")
                        logger.error(f"Value error: {e}", exc_info=True)
                    except Exception as e:
                        st.error(f"❌ **Unexpected Error**: {str(e)}")
                        st.info("💡 If this persists, try refreshing the page or clearing your chat history.")
                        logger.error(f"Unexpected error: {e}", exc_info=True)

    # ANALYTICS TAB 
    with tab_analytics:
        render_analytics_dashboard()

    # ABOUT TAB
    with tab_about:
        st.markdown('<span class="section-header">ℹ️ About This Project</span>', unsafe_allow_html=True)
        st.markdown("""
        **AI Career Consultant** is a RAG-powered chatbot built with LangChain and Streamlit.

        ### Modular Architecture

        The app is split into clean, maintainable modules:

        | Module | Purpose |
        |--------|---------|
        | `config.py` | All configuration constants |
        | `knowledge_base.py` | Career documents and vector store |
        | `tools.py` | Career consultant tools |
        | `utils.py` | Retry, sanitization, rate limiting, cost tracking |
        | `rag_engine.py` | Query translation, summarization, tool processing |
        | `export_utils.py` | PDF/JSON/TXT export |
        | `ui_components.py` | Reusable UI elements and CSS |
        | `analytics.py` | Analytics dashboard |
        | `app.py` | Main application (this file) |

        ### Core Features

        | Feature | Implementation |
        |---------|---------------|
        | Vector Store | FAISS with OpenAI embeddings (cached) |
        | Chunking | RecursiveCharacterTextSplitter (1000 tokens, 200 overlap) |
        | Query Translation | Advanced RAG — query reformulated before retrieval |
        | Tool Calling | LangChain 1.x `bind_tools()` + `ToolMessage` |
        | Rate Limiting | 10 requests per 60 seconds |
        | Cost Tracking | Per-message token and cost estimation |
        | Security | Input sanitization against prompt injection |
        | Conversation Memory | Auto-summarization for chats >10 messages |

        ### Tools Available

        | Tool | Description |
        |------|-------------|
        | `search_job_market_data` | Job demand, salary, required skills |
        | `calculate_salary_range` | Salary percentiles by experience/location |
        | `analyze_skills_gap` | Skills match % and learning path |

        ### MCP Server Setup

        **Installation:**
        """)

        st.code("""pip install mcp
python mcp_server.py""", language="bash")

        st.markdown("""
        **Configuration:**

        Add to `.vscode/mcp.json`:
        """)

        st.code("""{
    "servers": {
        "career-tools": {
        "command": "python",
        "args": ["mcp_server.py"]
        }
    }
}""", language="json")

        st.markdown("""
        ### Project Structure

        Your project follows a clean, modular architecture:
```
        ai_career_consultant_bot/
        ├── app.py                 # Main application
        ├── core/
        │   ├── __init__.py
        │   └── config.py          # Configuration constants
        ├── agents/
        │   ├── __init__.py
        │   ├── knowledge_base.py  # Career documents & vector store
        │   ├── tools.py           # Career consultant tools
        │   └── rag_engine.py      # RAG processing
        ├── utils/
        │   ├── __init__.py
        │   ├── utils.py           # Helper functions
        │   └── export_utils.py    # PDF/JSON/TXT export
        └── ui/
            ├── __init__.py
            ├── ui_components.py   # UI styling
            └── analytics.py       # Analytics dashboard
```

        ### Key Features

        ✅ **Advanced RAG** - Query translation before retrieval
        ✅ **3 Specialized Tools** - Job market, salary, skills gap
        ✅ **Real-time Analytics** - Track usage and costs
        ✅ **Security** - Input sanitization against prompt injection
        ✅ **Professional UI** - Dark theme with glass morphism
        ✅ **Export Options** - PDF, JSON, TXT formats

        ### Tech Stack

        - **Frontend:** Streamlit
        - **LLM:** OpenAI GPT-4o / GPT-4o-mini
        - **Framework:** LangChain 1.x
        - **Vector Store:** FAISS
        - **Embeddings:** OpenAI text-embedding-ada-002

        ---

        **Built with ❤️ for career guidance**
        """)


if __name__ == "__main__":
    main()