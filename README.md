# AI Career Consultant Bot 💼

Advanced RAG-powered career guidance chatbot with tool calling, analytics dashboard, and MCP server integration.

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![LangChain](https://img.shields.io/badge/LangChain-0.3.x-green.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.31+-red.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

---

## 🌟 Features

### Core Functionality
- 🤖 **GPT-4o Powered** - Advanced AI career advice using OpenAI's latest models
- 🔍 **Advanced RAG** - Query translation and semantic search for better context retrieval
- 🛠️ **3 Specialized Tools** - Job market data, salary analysis, skills gap assessment
- 📊 **Real-time Analytics** - Track usage, costs, and performance metrics
- 🔌 **MCP Server** - Professional tool integration for Claude Desktop
- 🎨 **Premium Dark UI** - Glass morphism design with smooth animations

### Advanced Features
- ✅ Custom document upload for personalized knowledge base
- ✅ Citation scores showing source relevance
- ✅ Conversation summarization for long chats
- ✅ PDF/JSON/TXT export options
- ✅ User preference persistence
- ✅ Input sanitization against prompt injection
- ✅ Vectorstore caching for faster startup
- ✅ Rate limiting (10 requests/60 seconds)
- ✅ Cost tracking per interaction
- ✅ Retry logic with exponential backoff

---

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))
- Git (for cloning the repository)

### Installation

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd ai_career_consultant_bot

# 2. Create and activate virtual environment
python -m venv .venv

# Windows
.venv\Scripts\activate

# Mac/Linux
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
```

### Environment Setup

**IMPORTANT:** The app requires an OpenAI API key to function.

```bash
# 4. Create your .env file from the template
cp .env.example .env

# 5. Open .env in your text editor and add your API key
# Replace 'sk-your-api-key-here' with your actual OpenAI API key
```

Your `.env` file should look like this:

```env
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxx

# Optional settings (uncomment to customize)
# DEFAULT_MODEL=gpt-4o-mini
# DEFAULT_TEMPERATURE=0.7
```

> **Security Note:** Never commit your `.env` file to git. It's already listed in `.gitignore` for your protection.

### Running the App

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

### Getting an OpenAI API Key

1. Go to [OpenAI Platform](https://platform.openai.com/api-keys)
2. Sign up or log in
3. Click "Create new secret key"
4. Copy the key (starts with `sk-`)
5. Paste it into your `.env` file

> **Cost Note:** This app uses pay-as-you-go OpenAI API. See [Cost Management](#-cost-management) below for pricing details.

---

## 📁 Project Structure

The project follows a clean, modular architecture:

```
ai_career_consultant_bot/
├── .env.example             # Environment variable template (rename to .env)
├── .gitignore               # Git ignore patterns (protects .env)
├── app.py                   # Main Streamlit application
├── mcp_server.py            # MCP server for Claude Desktop integration
├── requirements.txt         # Python dependencies
├── test_app.py              # Comprehensive test suite
├── README.md                # This file
├── core/
│   ├── __init__.py
│   └── config.py            # All configuration constants
├── agents/
│   ├── __init__.py
│   ├── knowledge_base.py    # Career documents and vector store
│   ├── tools.py             # Career consultant tools (3 tools)
│   └── rag_engine.py        # Query translation and tool processing
├── utils/
│   ├── __init__.py
│   ├── utils.py             # Retry logic, sanitization, rate limiting
│   └── export_utils.py      # PDF/JSON/TXT export functionality
└── ui/
    ├── __init__.py
    ├── ui_components.py     # Reusable UI elements and CSS styling
    └── analytics.py         # Analytics dashboard and visualizations
```

### Module Responsibilities

| Module | Purpose |
|--------|---------|
| `app.py` | Main application entry point, Streamlit UI, chat interface |
| `core/config.py` | All configuration constants and settings |
| `agents/knowledge_base.py` | Career documents, FAISS vector store creation |
| `agents/tools.py` | Job market search, salary calc, skills gap analysis |
| `agents/rag_engine.py` | Query translation, summarization, tool calling |
| `utils/utils.py` | Retry decorator, input sanitization, rate limiting, cost tracking |
| `utils/export_utils.py` | PDF, JSON, TXT export functionality |
| `ui/ui_components.py` | CSS styling, hero header, sidebar brand, input hints |
| `ui/analytics.py` | Dashboard charts, metrics cards, export buttons |
| `mcp_server.py` | MCP server for Claude Desktop integration |

---

## 🔧 Configuration

### Environment Variables

All configuration is managed through environment variables in your `.env` file:

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | ✅ Yes | None | Your OpenAI API key |
| `DEFAULT_MODEL` | No | `gpt-4o-mini` | Model to use (`gpt-4o`, `gpt-4o-mini`, `gpt-3.5-turbo`) |
| `DEFAULT_TEMPERATURE` | No | `0.7` | Creativity level (0.0 = deterministic, 1.0 = creative) |

### User Preferences

The app remembers your preferences across sessions:
- Selected model (gpt-4o, gpt-4o-mini, gpt-3.5-turbo)
- Temperature setting (creativity level)

---

## 🛠️ Tools

The bot includes three specialized career consulting tools:

### 1. Search Job Market Data
```python
search_job_market_data(query="data scientist", location="United States")
```
**Returns:** Demand level, growth projections, median salary, top required skills, hiring industries

**Example use:** "What's the job market like for AI engineers?"

### 2. Calculate Salary Range
```python
calculate_salary_range(job_title="Software Engineer", years_experience=5, location="San Francisco")
```
**Returns:** 25th, 50th, 75th, 90th percentile salaries and experience level classification

**Example use:** "What salary should I expect as a Senior Data Scientist in New York?"

### 3. Analyze Skills Gap
```python
analyze_skills_gap(current_skills="Python, SQL, Excel", target_role="Data Scientist")
```
**Returns:** Skills match percentage, critical gaps, learning path, estimated time to job-ready

**Example use:** "I know Python and SQL. What do I need to become a machine learning engineer?"

---

## 🔌 MCP Server Setup

The MCP (Model Context Protocol) server makes your career tools available directly in **Claude Desktop** — access real career data while coding without switching to a browser.

### Step 1: Install MCP

```bash
pip install mcp
```

### Step 2: Test the Server

```bash
python mcp_server.py
```

You should see:
```
Career Consultant MCP Server starting (stdio mode)...
```

Press `Ctrl+C` to stop. This confirms the server works!

### Step 3: Install Claude Desktop

Download from: [https://claude.ai/download](https://claude.ai/download)

### Step 4: Configure Claude Desktop

**Windows:**
1. Press `Win + R`, type `%APPDATA%`, press Enter
2. Create folder `Claude` (if it doesn't exist)
3. Inside, create `claude_desktop_config.json`

**Mac:**
```bash
mkdir -p ~/Library/Application\ Support/Claude
cd ~/Library/Application\ Support/Claude
touch claude_desktop_config.json
```

**Configuration file content:**

```json
{
  "mcpServers": {
    "career-tools": {
      "command": "C:/path/to/your/.venv/Scripts/python.exe",
      "args": [
        "C:/path/to/your/ai_career_consultant_bot/mcp_server.py"
      ]
    }
  }
}
```

> **Important:** Replace paths with your actual project path. Use forward slashes even on Windows. Use your virtual environment's Python to ensure all packages are available.

### Step 5: Restart Claude Desktop

Fully quit and reopen Claude Desktop. Click the `+` button in the chat input — you should see `career-tools` with a blue toggle!

### Step 6: Test It!

Ask Claude Desktop:
- "What's the job market for data scientists?"
- "What salary for AI engineer with 3 years experience in San Francisco?"
- "I know Python and SQL, what skills do I need to become a data scientist?"

### Available MCP Tools

| Tool | Description |
|------|-------------|
| `search_job_market_data` | Job demand, salary, required skills |
| `calculate_salary_range` | Salary percentiles by experience/location |
| `analyze_skills_gap` | Skills match % and learning path |

---

## 📊 Analytics Dashboard

Track your usage with comprehensive analytics:

| Metric | Description |
|--------|-------------|
| Total Messages | Conversation length |
| Tool Calls | Number of tool executions |
| Estimated Tokens | Token usage tracking |
| Estimated Cost | Running cost in USD |

### Visualizations
- **Tool Usage Breakdown** - Bar chart showing which tools are used most
- **Conversation Flow** - Message length over time
- **Cost Per Interaction** - Line chart tracking costs
- **RAG Query Translations** - Table showing original vs. translated queries

### Export Options
- **JSON** - Full session data with metadata
- **TXT** - Plain text conversation export
- **PDF** - Formatted PDF report (requires `reportlab`)

To enable PDF export:
```bash
pip install reportlab
```

---

## 🧪 Testing

The project includes comprehensive tests covering:
- Rate limiting functionality
- Tool calling and validation
- Query translation and fallbacks
- Cost calculation across models
- Input sanitization and security
- Conversation summarization
- PDF export functionality

### Running Tests

```bash
# Run all tests
pytest test_app.py -v

# Run with coverage report
pytest test_app.py --cov=. --cov-report=html

# Run specific test class
pytest test_app.py::TestRateLimiting -v
```

### Test Coverage

The test suite uses `pytest.mark.parametrize` for efficient coverage:
- 8 test classes
- 20+ individual tests
- Parametrized tests for multiple input combinations
- Mock-based tests for API calls

---

## 🔒 Security

### Input Sanitization
Protects against prompt injection by blocking patterns like:
- "ignore previous instructions"
- "you are now"
- "system:"
- "<|im_start|>"

Suspicious inputs are truncated to 500 characters.

### Rate Limiting
- **Limit**: 10 requests per 60 seconds
- **Purpose**: Prevent API abuse and control costs

### API Key Management
- Keys stored in `.env` file only
- Never hardcoded in source code
- `.env` automatically ignored by git
- `.env.example` provided as a safe template

---

## 📐 Code Quality

### Error Handling

The app uses specific exception types for better debugging:

```python
try:
    result = process_with_tools(...)
except ConnectionError:
    st.error("Unable to reach OpenAI API")
except TimeoutError:
    st.error("Request took too long, please try again")
except ValueError as e:
    st.error(f"Input error: {e}")
except Exception as e:
    st.error(f"Unexpected error: {e}")
```

### Retry Logic

API calls automatically retry on network errors with exponential backoff:
- Attempt 1: Immediate
- Attempt 2: 1 second delay
- Attempt 3: 2 second delay
- Attempt 4: 4 second delay (max)

### Docstrings

All functions use Google-style docstrings:

```python
def calculate_cost(input_text: str, output_text: str, model: str) -> float:
    """
    Calculate estimated cost for API call.
    
    Args:
        input_text: Input prompt text
        output_text: Generated response text
        model: Model name
        
    Returns:
        Estimated cost in USD
    """
```

---

## 💡 Usage Tips

### Example Queries

```
✅ "What's the job market like for AI engineers?"
✅ "Calculate salary range for data scientist with 3 years experience in San Francisco"
✅ "Analyze skills gap: current - Python, SQL; target - Data Scientist"
✅ "What skills do I need to transition from software engineer to ML engineer?"
✅ "Is remote work common for data science roles?"
```

### Custom Knowledge Base

1. Click **"📄 Custom Documents"** in sidebar
2. Upload `.txt` or `.md` files
3. Knowledge base rebuilds automatically
4. Your documents become searchable!

**Example use cases:**
- Upload your company's career ladder document
- Add specific industry reports
- Include job descriptions you're targeting

---

## 📈 Cost Management

Understanding API costs helps you budget effectively:

| Model | Input (per 1K tokens) | Output (per 1K tokens) | Use Case |
|-------|----------------------|------------------------|----------|
| **gpt-4o-mini** | $0.00015 | $0.0006 | **Recommended** - Best value |
| gpt-4o | $0.005 | $0.015 | Complex queries |
| gpt-3.5-turbo | $0.0005 | $0.0015 | Budget option |

### Cost Estimation
- Average message: ~500 tokens = $0.0003 (gpt-4o-mini)
- 1000 messages: ~$0.30
- The analytics dashboard tracks your actual usage

### Tips to Reduce Costs
- Use **gpt-4o-mini** as default (20x cheaper than gpt-4o)
- Keep messages concise
- Avoid uploading very large documents
- Monitor the cost dashboard regularly

---

## 🐛 Troubleshooting

### "Module not found" errors
```bash
# Make sure you're in the virtual environment
pip install -r requirements.txt
```

### "Invalid API key" error
1. Check your `.env` file exists (not `.env.example`)
2. Verify the key starts with `sk-`
3. Confirm the key at https://platform.openai.com/api-keys
4. Restart the Streamlit app after changing `.env`

### PDF export not working
```bash
pip install reportlab
```

### MCP server not connecting in Claude Desktop
1. Verify `mcp` is installed: `pip install mcp`
2. Use your virtual environment Python path in the config
3. Use forward slashes in paths (even on Windows)
4. Fully quit and restart Claude Desktop
5. Check Help → View Logs in Claude Desktop for errors

### Rate limit warnings
Wait 60 seconds between requests or increase `RATE_LIMIT_REQUESTS` in `config.py`

---

## 📝 Project Requirements Met

### Core Requirements ✅
- ✅ RAG Implementation with FAISS and OpenAI embeddings
- ✅ 3+ tool calls (job market, salary, skills gap)
- ✅ Domain specialization (career consulting)
- ✅ LangChain integration (1.x compatible)
- ✅ Error handling and logging
- ✅ Input validation and rate limiting
- ✅ Professional Streamlit UI

### Optional Tasks Implemented ✅
- ✅ Token usage and cost tracking
- ✅ Tool call result visualization
- ✅ Conversation export (JSON, TXT, PDF)
- ✅ Advanced caching strategies
- ✅ Real-time analytics dashboard
- ✅ Multi-model support
- ✅ Conversation history and summarization
- ✅ MCP server implementation (Hard task)
- ✅ Custom document upload
- ✅ Input sanitization and security
- ✅ Query translation (Advanced RAG)
- ✅ Source citations with relevance scores

---

## 🤝 Contributing

This is a learning project, but suggestions are welcome! Key areas for improvement:
- Additional career-related tools
- More sophisticated RAG strategies (e.g., RAPTOR, ColBERT)
- Fine-tuning for domain-specific responses
- Multi-language support

---

## 📄 License

MIT License - feel free to use this project for learning and development!

---

## 🙏 Acknowledgments

- Built with [LangChain](https://python.langchain.com/)
- UI powered by [Streamlit](https://streamlit.io/)
- AI models by [OpenAI](https://openai.com/)
- MCP protocol by [Anthropic](https://anthropic.com/)

---

**Built with ❤️ for career guidance and AI learning**

⭐ Star this repo if you find it helpful!
