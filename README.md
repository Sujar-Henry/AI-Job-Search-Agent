# Simple AI Job Agent

Simple autonomous job search agent using LangGraph and SerpAPI with optional AI-powered features.

## What Makes This Agentic?

This agent autonomously:
- Uses SerpAPI as a tool to search for jobs
- Filters by date and location
- Optionally generates AI summaries and extracts requirements with OpenAI
- Returns results through a LangGraph workflow

Built with **LangGraph** for agent orchestration, **SerpAPI** for live job data, and **OpenAI** for AI features.

## Architecture

Simple LangGraph workflow:
1. **Search Node** - Agent calls SerpAPI tool to find jobs
2. **Return Results** - Agent presents findings

## Files

- `agentic_job_finder.py` — Simple LangGraph agent
- `streamlit_agent.py` — UI for the agent
- `tools/search_backends.py` — SerpAPI connector
- `job_finder_core.py` — Basic utilities

## Requirements

- Python 3.9+
- See `requirements.txt`

## Setup

```bash
pip install -r requirements.txt
```

Create `.env` file with API keys:

```bash
SERPAPI_API_KEY=your_serpapi_key_here
OPENAI_API_KEY=your_openai_key_here  # Optional - for AI features
```

- Get SerpAPI key at https://serpapi.com/
- Get OpenAI key at https://platform.openai.com/

## Usage

### Run the Agent

```bash
# Web UI
streamlit run streamlit_agent.py

# Or CLI
python agentic_job_finder.py
```

The agent will search for jobs using SerpAPI and present results.

## Notes

- **Simple agent**: Uses LangGraph for autonomous workflow
- **SerpAPI tool**: Agent calls SerpAPI to search jobs
- **AI features**: Optional OpenAI integration for summaries, requirements, and cover letters
- Works without API keys using mock data
- Clean and straightforward implementation

