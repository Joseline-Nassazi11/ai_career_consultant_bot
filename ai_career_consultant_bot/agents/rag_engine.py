"""
RAG (Retrieval Augmented Generation) engine
Handles query translation, conversation summarization, and tool-based processing
"""

import json
import logging
from typing import List, Dict
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage

from core.config import (
    CONVERSATION_SUMMARY_THRESHOLD,
    TOP_K_DOCUMENTS,
    SIMILARITY_THRESHOLD,
    MAX_HISTORY_MESSAGES
)
from agents.tools import TOOLS
from utils.utils import retry_on_error

logger = logging.getLogger(__name__)


# QUERY TRANSLATION

def translate_query(user_query: str, chat_history: List, llm: ChatOpenAI) -> str:
    """
    Reformulate user query for better semantic retrieval from the knowledge base.
    
    Args:
        user_query: Original user query
        chat_history: Recent conversation messages
        llm: ChatOpenAI instance
        
    Returns:
        Reformulated query optimized for semantic search
        
    Raises:
        ValueError: If input is invalid
        ConnectionError: If API is unreachable
        TimeoutError: If request times out
    """
    try:
        history_text = ""
        for m in chat_history[-3:]:
            role = "User" if m["role"] == "user" else "Assistant"
            history_text += f"{role}: {m['content'][:100]}\n"

        prompt = f"""Reformulate the user's question into a clear, keyword-rich query 
optimized for semantic search in a career guidance knowledge base.
Expand abbreviations, add context, be specific. Return ONLY the reformulated query.

Recent conversation:
{history_text}
User question: {user_query}
Reformulated query:"""

        response = llm.invoke([HumanMessage(content=prompt)])
        translated = response.content.strip().strip('"')
        logger.info(f"[query_translation] '{user_query}' → '{translated}'")
        return translated
    
    except (ValueError, TypeError, AttributeError) as e:
        logger.warning(f"[query_translation] input error: {e}")
        return user_query
    except (ConnectionError, TimeoutError) as e:
        logger.error(f"[query_translation] network error: {e}")
        return user_query
    except Exception as e:
        logger.error(f"[query_translation] unexpected error: {e}")
        return user_query


# CONVERSATION SUMMARIZATION

def summarize_conversation(messages: List[Dict], llm: ChatOpenAI) -> str:
    """
    Summarize conversation history to reduce token usage in long chats.
    
    Args:
        messages: List of message dictionaries
        llm: ChatOpenAI instance
        
    Returns:
        Summarized conversation context (empty string if conversation is short)
        
    Raises:
        ValueError: If messages format is invalid
        ConnectionError: If API timeout occurs
    """
    if len(messages) < CONVERSATION_SUMMARY_THRESHOLD:
        return ""  # No need to summarize short conversations
    
    try:
        # Get messages to summarize (all but last 4)
        to_summarize = messages[:-4]
        
        conversation_text = "\n".join([
            f"{m['role'].upper()}: {m['content']}"
            for m in to_summarize
        ])
        
        prompt = f"""Summarize the following conversation in 2-3 sentences, 
focusing on the main topics discussed and key decisions made:

{conversation_text}

Summary:"""
        
        response = llm.invoke([HumanMessage(content=prompt)])
        summary = response.content.strip()
        
        logger.info(f"[conversation_summary] Generated summary for {len(to_summarize)} messages")
        return summary
    
    except (ValueError, json.JSONDecodeError) as e:
        logger.error(f"[conversation_summary] parsing error: {e}")
        return ""
    except (ConnectionError, TimeoutError) as e:
        logger.error(f"[conversation_summary] network error - OpenAI timeout: {e}")
        import streamlit as st
        st.warning("⚠️ Network timeout during summarization. Continuing without summary.")
        return ""
    except Exception as e:
        logger.error(f"[conversation_summary] unexpected error: {e}")
        return ""


# AGENT PROCESSING WITH TOOLS

@retry_on_error(max_attempts=3, delay=1.0)
def process_with_tools(user_input: str, chat_history: List,
                        llm: ChatOpenAI, vectorstore) -> Dict:
    """
    RAG + tool calling pipeline with retry logic for robustness.
    
    Args:
        user_input: User's query
        chat_history: Previous conversation messages
        llm: ChatOpenAI instance
        vectorstore: FAISS vector store
        
    Returns:
        Dict containing response, translated query, tool calls, sources, and scores
        
    Raises:
        ConnectionError: If OpenAI API is unreachable
        TimeoutError: If API request times out
        ValueError: If input is invalid
    """
    try:
        # 1. Query translation (advanced RAG)
        translated = translate_query(user_input, chat_history, llm)

        # 2. Structured retrieval with scores
        docs_scores  = vectorstore.similarity_search_with_score(translated, k=TOP_K_DOCUMENTS)
        relevant_docs = [doc for doc, score in docs_scores if score < SIMILARITY_THRESHOLD][:3]
        if not relevant_docs:
            relevant_docs = [doc for doc, _ in docs_scores[:2]]
        context = "\n\n---\n\n".join(d.page_content for d in relevant_docs)

        # 3. Add conversation summary for long chats
        summary = ""
        if len(chat_history) > CONVERSATION_SUMMARY_THRESHOLD:
            summary = summarize_conversation(chat_history, llm)
            if summary:
                context = f"Previous conversation summary: {summary}\n\n{context}"

        # 4. Build messages with few-shot examples for better prompt engineering
        system = f"""You are an expert AI Career Consultant specialising in tech careers.

Knowledge base context:
{context}

Use the tools to provide data-driven answers when the user asks about:
- Job market trends → use search_job_market_data
- Salaries / compensation → use calculate_salary_range  
- Skills or learning paths → use analyze_skills_gap

Always give specific, actionable advice. Cite knowledge base sources when relevant.

EXAMPLES:

User: "What's the salary for a data scientist with 3 years experience in San Francisco?"
Assistant: [Calls calculate_salary_range tool, then provides specific salary ranges with percentiles]

User: "I know Python and SQL. What do I need to become a machine learning engineer?"
Assistant: [Calls analyze_skills_gap tool, then provides specific learning path with matched skills and gaps]

User: "Is AI engineering in demand?"
Assistant: [Calls search_job_market_data tool, then provides demand level, growth rate, and top skills needed]"""

        messages = [SystemMessage(content=system)]
        for m in chat_history[-MAX_HISTORY_MESSAGES:]:
            messages.append(HumanMessage(content=m["content"]) if m["role"] == "user"
                            else AIMessage(content=m["content"]))
        messages.append(HumanMessage(content=user_input))

        # 5. LLM with tools: bind tools to the LLM.
        llm_tools = llm.bind_tools(TOOLS)
        response  = llm_tools.invoke(messages)

        tool_calls_info = []
        final_response  = response.content

        # 6. Execute tool calls if any: The ReAct pattern (Reason + Act + Observe)
        if getattr(response, "tool_calls", None):
            messages.append(response)

            for tc in response.tool_calls:
                tool_result = None
                for t in TOOLS:
                    if t.name == tc["name"]:
                        tool_result = t.invoke(tc["args"])
                        break

                tool_result = tool_result or json.dumps({"error": f"Tool {tc['name']} not found"})

                tool_calls_info.append({
                    "name":   tc["name"],
                    "input":  json.dumps(tc["args"], indent=2),
                    "result": tool_result
                })

                messages.append(ToolMessage(
                    content=str(tool_result),
                    tool_call_id=tc["id"]
                ))

            final_response = llm.invoke(messages).content

        return {
            "response":         final_response,
            "translated_query": translated,
            "tool_calls":       tool_calls_info,
            "sources":          relevant_docs,
            "docs_scores":      docs_scores[:3]  # Include scores for citation
        }
    
    except (ConnectionError, TimeoutError) as e:
        logger.error(f"[process_with_tools] Network error: {e}")
        raise ConnectionError(f"Failed to connect to OpenAI API: {e}")
    except (ValueError, TypeError, KeyError) as e:
        logger.error(f"[process_with_tools] Invalid input: {e}")
        raise ValueError(f"Invalid request format: {e}")
    except json.JSONDecodeError as e:
        logger.error(f"[process_with_tools] JSON parsing error: {e}")
        raise ValueError(f"Failed to parse tool response: {e}")
    except Exception as e:
        logger.error(f"[process_with_tools] Unexpected error: {e}")
        raise