"""
Simple Streamlit UI for the Agentic Job Finder
"""
import streamlit as st
import os
from agentic_job_finder import run_agent
from tools.ai_helpers import AIHelper

st.set_page_config(page_title="AI Job Agent", page_icon="🤖", layout="wide")

st.title("🤖 AI Job Search Agent")
st.markdown("The agent will search for jobs autonomously using SerpAPI")

# Check for OpenAI API key
openai_available = bool(os.getenv("OPENAI_API_KEY"))

# Sidebar
st.sidebar.header("Search Criteria")
query = st.sidebar.text_input("Job Title/Keywords", "Software Engineer")
location = st.sidebar.text_input("Location", "New York")
max_age_days = st.sidebar.number_input("Max Job Age (days)", min_value=1, max_value=90, value=7, step=1, 
                                        help="Only show jobs posted within this many days")

# AI Features toggle
st.sidebar.markdown("---")
st.sidebar.subheader("🤖 AI Features")
if openai_available:
    use_ai = st.sidebar.checkbox("Enable AI Summaries", value=True, 
                                  help="Generate AI summaries and extract requirements (uses OpenAI)")
    st.sidebar.success("✅ OpenAI API connected")
else:
    use_ai = False
    st.sidebar.warning("⚠️ Set OPENAI_API_KEY for AI features")

# Run agent
if st.sidebar.button("🚀 Run Agent", type="primary"):
    with st.spinner("🤖 Agent is searching..."):
        results = run_agent(query=query, location=location, max_age_days=max_age_days, use_ai=use_ai)
        st.session_state["results"] = results
    
    st.success(f"✅ Found {results['total_found']} jobs!")
    st.rerun()

# Display results
if "results" in st.session_state:
    results = st.session_state["results"]
    
    # Agent thinking
    with st.expander("🧠 Agent Activity", expanded=False):
        for msg in results.get("messages", []):
            if hasattr(msg, 'content'):
                st.write(f"- {msg.content}")
    
    # Jobs
    st.header(f"📋 Jobs Found ({results['total_found']})")
    
    jobs = results.get("jobs", [])
    if jobs:
        for i, job in enumerate(jobs, 1):
            with st.expander(f"{i}. {job['title']} - {job.get('company', 'Unknown')}", expanded=(i<=3)):
                # AI Summary (if available)
                if job.get('ai_summary'):
                    st.info(f"**🤖 AI Summary:** {job['ai_summary']}")
                
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.markdown(f"**Company:** {job.get('company', 'N/A')}")
                    st.markdown(f"**Location:** {job.get('location', 'N/A')}")
                    st.markdown(f"**Posted:** {job.get('date_posted', 'N/A')}")
                    
                    if job.get('salary'):
                        st.markdown(f"**Salary:** {job['salary']}")
                    
                    # AI Requirements (if available)
                    if job.get('ai_requirements'):
                        with st.expander("📋 Key Requirements (AI-Extracted)", expanded=False):
                            st.write(job['ai_requirements'])
                    
                    # Generate Cover Letter button
                    if openai_available:
                        if st.button(f"✍️ Generate Cover Letter", key=f"cover_{i}"):
                            with st.spinner("Generating cover letter..."):
                                try:
                                    ai_helper = AIHelper()
                                    cover_letter = ai_helper.generate_cover_letter(job)
                                    st.session_state[f"cover_letter_{i}"] = cover_letter
                                except Exception as e:
                                    st.error(f"Error: {e}")
                        
                        # Show generated cover letter
                        if f"cover_letter_{i}" in st.session_state:
                            with st.expander("📧 Cover Letter", expanded=True):
                                st.write(st.session_state[f"cover_letter_{i}"])
                    
                    if job.get('description'):
                        with st.expander("📄 Full Description"):
                            st.write(job['description'])
                
                with col2:
                    if job.get('job_url'):
                        st.link_button("🔗 View Job", job['job_url'])
    else:
        st.info("No jobs found. Try different search terms.")
else:
    st.info("👈 Enter search criteria and click 'Run Agent' to start")
    
    st.markdown("### How it works:")
    st.markdown("""
    1. Agent searches job boards via SerpAPI
    2. Filters by date autonomously
    3. (Optional) Generates AI summaries and extracts requirements
    4. All powered by LangGraph + OpenAI
    """)

