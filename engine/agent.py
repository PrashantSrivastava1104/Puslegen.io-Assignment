import os
import json
import logging
import google.generativeai as genai
from dotenv import load_dotenv
import streamlit as st

# Load environment variables
load_dotenv()
logger = logging.getLogger(__name__)

# Configure Gemini
api_key = os.getenv("GEMINI_API_KEY")
if api_key:
    genai.configure(api_key=api_key)
else:
    logger.warning("GEMINI_API_KEY not found in environment variables.")

from .prompt_template import SYSTEM_PROMPT

import time
import random

class Agent:
    def __init__(self):
        # Using 'gemini-flash-latest' which is usually the most stable/generous free tier
        self.model = genai.GenerativeModel('gemini-flash-latest')

    def analyze_content(self, content: str) -> list:
        """
        Sends content to Gemini and retrieves structured modules.
        """
        if not content:
            return []

        prompt = SYSTEM_PROMPT.format(content=content[:50000])
        
        # Retry logic for 429 (Rate Limit) errors
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = self.model.generate_content(prompt)
                text_response = response.text
                
                # Clean up potential markdown formatting
                clean_text = text_response.strip()
                if clean_text.startswith("```json"):
                    clean_text = clean_text[7:]
                if clean_text.endswith("```"):
                    clean_text = clean_text[:-3]
                
                return json.loads(clean_text)
            
            except Exception as e:
                if "429" in str(e):
                    wait_time = (2 ** attempt) + random.uniform(0, 1)
                    logger.warning(f"Rate Limit hit. Retrying in {wait_time:.2f}s...")
                    time.sleep(wait_time)
                else:
                    logger.error(f"AI Analysis failed: {e}")
                    return []
        
        return []

# @st.cache_data is a function decorator. We need a standalone function to wrap the agent call for caching to work effectively across reruns.
@st.cache_data(show_spinner=False)
def get_ai_response(content: str):
    """
    Cached function to call the AI agent.
    """
    agent = Agent()
    return agent.analyze_content(content)
