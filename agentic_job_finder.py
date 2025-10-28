"""
Simple Agentic Job Finder - Uses LangGraph with SerpAPI tool.
Agent searches for jobs, filters by date, and uses AI for summaries.
"""
import os
from typing import TypedDict, List, Dict, Optional
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.tools import tool
from dotenv import load_dotenv

from tools.search_backends import SerpAPISearcher, MockSearcher
from tools.ai_helpers import AIHelper
from job_finder_core import filter_jobs

load_dotenv()


class AgentState(TypedDict):
    """Simple state for the agent"""
    messages: List
    query: str
    location: str
    max_age_days: int
    jobs: List[Dict]
    use_ai: bool


@tool
def search_jobs_tool(query: str, location: str = "") -> List[Dict]:
    """Search for jobs using SerpAPI or mock data."""
    api_key = os.getenv("SERPAPI_API_KEY")
    if api_key:
        searcher = SerpAPISearcher(api_key)
    else:
        searcher = MockSearcher()
    
    results = searcher.search_jobs(query, location)
    return results


def search_node(state: AgentState) -> AgentState:
    """Agent searches for jobs and filters by date"""
    query = state["query"]
    location = state["location"]
    max_age_days = state.get("max_age_days", 30)
    use_ai = state.get("use_ai", False)
    
    state["messages"].append(
        AIMessage(content=f"Searching for '{query}' jobs in '{location}'...")
    )
    
    # Search
    jobs = search_jobs_tool.invoke({"query": query, "location": location})
    
    # Filter by date
    filtered_jobs = filter_jobs(
        jobs,
        max_age_days=max_age_days,
        top_k=50
    )
    
    # Add AI summaries if enabled
    if use_ai and filtered_jobs:
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            try:
                ai_helper = AIHelper(api_key)
                state["messages"].append(
                    AIMessage(content=f"Generating AI summaries for jobs...")
                )
                
                for job in filtered_jobs[:10]:  # Only summarize top 10 to save costs
                    job["ai_summary"] = ai_helper.summarize_job(job)
                    job["ai_requirements"] = ai_helper.extract_key_requirements(job)
            except Exception as e:
                state["messages"].append(
                    AIMessage(content=f"AI features unavailable: {str(e)}")
                )
    
    state["jobs"] = filtered_jobs
    state["messages"].append(
        AIMessage(content=f"Found {len(filtered_jobs)} jobs posted within {max_age_days} days")
    )
    
    return state


def create_agent_graph():
    """Build simple LangGraph workflow"""
    workflow = StateGraph(AgentState)
    
    workflow.add_node("search", search_node)
    workflow.set_entry_point("search")
    workflow.add_edge("search", END)
    
    return workflow.compile()


def run_agent(query: str, location: str = "", max_age_days: int = 30, use_ai: bool = False) -> Dict:
    """
    Run the agent to search for jobs.
    
    Args:
        query: Job search query (e.g., "Python Developer")
        location: Location filter (e.g., "Remote", "San Francisco")
        max_age_days: Only show jobs posted within this many days
        use_ai: Whether to generate AI summaries and requirements (requires OPENAI_API_KEY)
    
    Returns:
        Dict with jobs and agent messages
    """
    agent = create_agent_graph()
    
    initial_state = {
        "messages": [HumanMessage(content=f"Find {query} jobs")],
        "query": query,
        "location": location,
        "max_age_days": max_age_days,
        "use_ai": use_ai,
        "jobs": []
    }
    
    final_state = agent.invoke(initial_state)
    
    return {
        "jobs": final_state.get("jobs", []),
        "messages": final_state.get("messages", []),
        "total_found": len(final_state.get("jobs", []))
    }


if __name__ == "__main__":
    # Simple example
    print("🤖 Starting job search agent...\n")
    
    results = run_agent(
        query="Software Engineer",
        location="New York",
        max_age_days=14
    )
    
    print(f"\n✅ Found {results['total_found']} jobs posted within 14 days\n")
    
    for i, job in enumerate(results['jobs'][:5], 1):
        print(f"{i}. {job['title']} at {job.get('company', 'Unknown')}")
        print(f"   Location: {job.get('location', 'N/A')}")
        print(f"   Posted: {job.get('date_posted', 'N/A')}")
        if job.get('job_url'):
            print(f"   URL: {job['job_url']}")
        print()
