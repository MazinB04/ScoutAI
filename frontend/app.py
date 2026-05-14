import streamlit as st
import requests
import os

# Configuration
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

st.set_page_config(
    page_title="ScoutAI | Research Agent",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern minimal UI
st.markdown("""
<style>
    .main {
        background-color: #f8f9fa;
        font-family: 'Inter', sans-serif;
    }
    .stButton>button {
        background-color: #0d6efd;
        color: white;
        border-radius: 6px;
        padding: 0.5rem 1rem;
        border: none;
        transition: all 0.2s;
    }
    .stButton>button:hover {
        background-color: #0b5ed7;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .report-container {
        background-color: white;
        padding: 2rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        margin-top: 2rem;
    }
    .source-card {
        background-color: white;
        padding: 1rem;
        border-radius: 6px;
        border-left: 4px solid #0d6efd;
        margin-bottom: 1rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.title("🔍 ScoutAI")
    st.markdown("Your autonomous AI research assistant.")
    st.markdown("---")
    st.markdown("### How it works")
    st.markdown("1. Enter a complex research query.")
    st.markdown("2. ScoutAI breaks it down and searches the web.")
    st.markdown("3. It synthesizes multiple sources.")
    st.markdown("4. Generates a fully cited report.")
    
    st.markdown("---")
    st.markdown("Made with Streamlit, FastAPI & ChromaDB")

# Main interface
st.title("Deep Research Agent")
st.markdown("Ask any question and let the agent do the heavy lifting.")

query = st.text_input("Enter your research query:", placeholder="E.g., What are the latest advancements in solid-state batteries?")

if st.button("Start Research", type="primary"):
    if not query.strip():
        st.warning("Please enter a query to begin.")
    else:
        with st.spinner("ScoutAI is planning research and searching the web... This may take a minute."):
            try:
                response = requests.post(
                    f"{BACKEND_URL}/api/research",
                    json={"query": query},
                    timeout=120 # Research can take a while
                )
                
                if response.status_code == 200:
                    data = response.json()
                    
                    st.success("Research completed!")
                    
                    # Layout: Two columns for report and sources
                    col1, col2 = st.columns([2, 1])
                    
                    with col1:
                        st.markdown("### 📄 Research Report")
                        st.markdown(f"<div class='report-container'>", unsafe_allow_html=True)
                        st.markdown(data.get("report", "No report generated."))
                        st.markdown("</div>", unsafe_allow_html=True)
                        
                    with col2:
                        st.markdown("### 📚 Sources & Citations")
                        with st.expander("View Search Plan"):
                            st.write("Sub-queries used:")
                            for sq in data.get("sub_queries", []):
                                st.markdown(f"- {sq}")
                                
                        st.markdown("#### References retrieved")
                        for i, source in enumerate(data.get("sources", [])):
                            st.markdown(f"""
                            <div class='source-card'>
                                <strong>[{i+1}] <a href='{source.get("url")}' target='_blank'>{source.get("title")}</a></strong><br/>
                                <small>{source.get("url")}</small>
                            </div>
                            """, unsafe_allow_html=True)
                            
                else:
                    st.error(f"Error from server: {response.status_code} - {response.text}")
            except Exception as e:
                st.error(f"Failed to connect to the backend: {e}")
