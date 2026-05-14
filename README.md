# ScoutAI - Deep Research Agent 🔍

ScoutAI is a full-stack, AI-powered deep research assistant designed to autonomously search the web, gather information from multiple sources, synthesize context, and generate comprehensive, citation-aware research reports using LLMs.

## 🌟 Features

- **Autonomous Research Planning**: Breaks down complex queries into targeted search strategies.
- **Web Search Integration**: Uses Tavily API (optimized for LLM search) with Serper API as a fallback.
- **Vector Memory**: Context aggregation using ChromaDB to store and manage retrieved information.
- **Citation-Aware Reporting**: Generates structured Markdown reports with inline citations linking directly to source materials.
- **Modern UI**: Clean, minimal Streamlit dashboard.
- **Modular Architecture**: Built with FastAPI and abstracted LLM providers. Defaults to **OpenAI GPT-5.4-mini** for high-speed, cost-efficient reasoning, but supports Gemini.
- **Docker-Ready**: Simple deployment with `docker-compose`.

## 🏗 Architecture

```text
User Query
   ↓
Planner Agent (LLM) breaks down query
   ↓
Search Tool (Tavily/Serper) retrieves web content
   ↓
Vector Store (ChromaDB) aggregates context
   ↓
Summarizer Agent (LLM) synthesizes findings
   ↓
Research Report Generator (LLM) with Citations
```

## 🚀 Setup & Installation

### Option 1: Docker (Recommended)

1. Clone the repository or navigate to the project directory.
2. Copy the `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
3. Add your API keys to the `.env` file (OpenAI/Gemini, and Tavily).
4. Run with Docker Compose:
   ```bash
   docker-compose up --build
   ```
5. Open your browser:
   - Frontend: `http://localhost:8501`
   - Backend API Docs: `http://localhost:8000/docs`

### Option 2: Local Setup (Python 3.11+)

1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set up your `.env` file as described above.
4. Start the FastAPI Backend:
   ```bash
   uvicorn backend.main:app --reload --port 8000
   ```
5. In a new terminal, start the Streamlit Frontend:
   ```bash
   streamlit run frontend/app.py
   ```

## 🔑 Environment Variables

- `OPENAI_API_KEY`: Your OpenAI API key (if using OpenAI).
- `GEMINI_API_KEY`: Your Google Gemini API key (if using Gemini).
- `TAVILY_API_KEY`: Your Tavily API key (recommended for search).
- `SERPER_API_KEY`: Your Serper API key (fallback for search).
- `LLM_PROVIDER`: Set to `openai` or `gemini`.
- `BACKEND_URL`: URL for the frontend to connect to the backend (default: `http://localhost:8000`).

## 💡 Example Queries

- "What are the latest advancements in solid-state batteries for electric vehicles?"
- "Analyze the current state of the global semiconductor supply chain."
- "What are the key differences between Transformer models and State Space Models like Mamba?"

## 📂 Project Structure

- `backend/`: FastAPI application containing the agent logic, search integrations, and LLM integrations.
- `frontend/`: Streamlit dashboard for user interaction.
- `requirements.txt`: Python dependencies.
- `Dockerfile` & `docker-compose.yml`: Containerization configs.

## 🤝 Future Enhancements
- Multi-agent collaboration (Critic Agent to review the report).
- Persistent research history per user.
- Export functionality (PDF/Markdown downloads).
- Advanced chunking and semantic search retrieval over large documents.

## 🤖 Model Choice: GPT-5.4-mini

ScoutAI defaults to OpenAI's **GPT-5.4-mini** model. This lightweight model was specifically chosen to optimize for:
1. **Agent Efficiency**: Research agents require multiple sequential calls (planning, synthesizing, reasoning). A fast model ensures the user isn't left waiting.
2. **Cost Effectiveness**: Aggregating web context and generating full reports can consume a lot of tokens. Using an efficient model keeps costs down while maintaining strong reasoning abilities.
3. **Async Support**: Native async OpenAI integration ensures the FastAPI backend can handle multiple requests concurrently without blocking.
