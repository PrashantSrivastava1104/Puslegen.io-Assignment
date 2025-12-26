import streamlit as st
import time
import json
import logging
from crawler.spider import crawl_website
from crawler.parser import parse_url
from engine.agent import get_ai_response
from utils.validator import validate_url
from utils.formatter import format_as_json

# Configure Logger
logging.basicConfig(filename='logs/app.log', level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

st.set_page_config(
    page_title="Pulse - Module Extraction AI",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for "Founding Engineer" Aesthetic
st.markdown("""
<style>
    /* Dark Theme & Typography */
    .stApp {
        background-color: #0a0118;
        color: #fafafa;
        font-family: 'Inter', sans-serif;
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #ffffff !important;
        font-weight: 600;
    }
    h1 {
        background: -webkit-linear-gradient(45deg, #a855f7, #ec4899, #f97316);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    /* Cards */
    .module-card {
        background: linear-gradient(135deg, rgba(168, 85, 247, 0.1) 0%, rgba(236, 72, 153, 0.1) 100%);
        border: 1px solid rgba(168, 85, 247, 0.3);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 15px;
        transition: all 0.3s ease;
        box-shadow: 0 4px 6px rgba(168, 85, 247, 0.1);
    }
    .module-card:hover {
        transform: translateY(-3px);
        border-color: #a855f7;
        box-shadow: 0 8px 16px rgba(168, 85, 247, 0.2);
    }
    .confidence-badge {
        background: linear-gradient(135deg, #a855f7, #ec4899);
        color: #ffffff;
        padding: 4px 12px;
        border-radius: 16px;
        font-size: 0.8em;
        font-weight: 600;
        float: right;
    }

    /* Buttons */
    .stButton>button {
        background: linear-gradient(135deg, #a855f7 0%, #ec4899 50%, #f97316 100%);
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: bold;
        padding: 0.5rem 2rem;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: scale(1.05);
        box-shadow: 0 8px 20px rgba(168, 85, 247, 0.4);
    }
</style>
""", unsafe_allow_html=True)

# Sidebar: History
if 'history' not in st.session_state:
    st.session_state.history = []

with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/2103/2103633.png", width=50) # DNA/AI Icon
    st.title("Pulse History")
    if st.button("Clear Cache & History"):
        st.cache_data.clear()
        st.session_state.history = []
        st.rerun()
    
    for item in reversed(st.session_state.history):
        st.caption(f"🕒 {item}")

# Main Layout
st.title("🧬 Pulse: Module Extraction AI")
st.markdown("### Automated Product Architecture Inference")
st.markdown("Enter a help documentation URL to extract structured Modules and Submodules.")

url_input = st.text_input("Documentation URL", placeholder="https://help.instagram.com/")

if st.button("Extract Modules"):
    if not url_input:
        st.warning("Please enter a URL.")
    else:
        # Clean URL
        url_input = url_input.strip()
        
        if not validate_url(url_input):
            st.error("Invalid URL. Please check formatting and reachability.")
        else:
            status_container = st.container()
            progress_bar = status_container.progress(0)
            status_text = status_container.empty()

            try:
                # Step 1: Crawling
                status_text.markdown("**🕸️ Crawling website... (This may take 10-30 seconds)**")
                links = crawl_website(url_input, max_depth=1)
                logging.info(f"Found {len(links)} links for {url_input}")
                progress_bar.progress(30)
                
                # Step 2: Parsing
                status_text.markdown(f"**📄 Parsing content from {len(links)} pages...**")
                full_content = ""
                for i, link in enumerate(links):
                    status_text.markdown(f"**📄 Parsing page {i+1}/{len(links)}...**")
                    content = parse_url(link)
                    if content:
                        full_content += f"\n--- Source: {link} ---\n{content}\n"
                progress_bar.progress(60)

                if not full_content:
                    st.error("No content could be extracted. The site might be blocking scrapers.")
                    logging.error(f"Extraction failed for {url_input}")
                else:
                    # Step 3: AI Inference
                    status_text.markdown("**🧠 AI analysing architecture definitions...**")
                    result_data = get_ai_response(full_content)
                    progress_bar.progress(90)
                    
                    # Step 4: Display
                    if result_data:
                        st.success("Extraction Complete!")
                        st.session_state.history.append(url_input)
                        
                        # Save to JSON file
                        timestamp = int(time.time())
                        filename = f"extraction_{timestamp}.json"
                        filepath = f"outputs/{filename}"
                        
                        import os
                        os.makedirs("outputs", exist_ok=True)
                        with open(filepath, "w", encoding='utf-8') as f:
                            json.dump(result_data, f, indent=2, ensure_ascii=False)
                        
                        # Download button
                        with open(filepath, 'r', encoding='utf-8') as f:
                            json_str = f.read()
                        st.download_button(
                            label="📥 Download JSON Output",
                            data=json_str,
                            file_name=filename,
                            mime="application/json"
                        )

                        # Rich UI Display
                        for module in result_data:
                            score = module.get('confidence_score', 0.0)
                            score_percent = int(score * 100)
                            
                            st.markdown(f"""
                            <div class="module-card">
                                <span class="confidence-badge">Confidence: {score_percent}%</span>
                                <h3>📦 {module.get('module', 'Unknown Module')}</h3>
                                <p>{module.get('Description', '')}</p>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            with st.expander(f"View {len(module.get('Submodules', {}))} Submodules"):
                                submodules = module.get('Submodules', {})
                                if isinstance(submodules, dict):
                                    for sub_name, sub_desc in submodules.items():
                                        st.markdown(f"**🔹 {sub_name}**: {sub_desc}")
                                elif isinstance(submodules, list):
                                    for sub in submodules:
                                        st.write(sub)

                        # Raw JSON Tab
                        with st.expander("View Raw JSON Output"):
                            st.code(format_as_json(result_data), language='json')
                    
                    else:
                        st.error("AI returned no results. Try a different URL.")
                    
                    progress_bar.progress(100)
                    status_text.empty()

            except Exception as e:
                st.error(f"An error occurred: {str(e)}")
                logging.error(f"App critical failure: {e}")
