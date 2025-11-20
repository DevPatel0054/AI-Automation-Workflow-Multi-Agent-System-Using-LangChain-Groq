# ai_automation/config.py

import logging
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()  # loads GROQ_API_KEY from .env

# --- Logging setup ---
logger = logging.getLogger("ai_automation")
logger.setLevel(logging.INFO)

handler = logging.StreamHandler()
formatter = logging.Formatter(
    "[%(asctime)s] [%(levelname)s] %(name)s - %(message)s",
    datefmt="%H:%M:%S",
)
handler.setFormatter(formatter)

# Avoid adding multiple handlers if file is imported multiple times
if not logger.handlers:
    logger.addHandler(handler)


def get_llm():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY not set. Please create a .env file with GROQ_API_KEY=...")

    llm = ChatGroq(
        groq_api_key=api_key,
        model="llama-3.1-8b-instant",  # updated model
        temperature=0.2,
    )
    return llm

