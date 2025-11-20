import json
from typing import Dict, List
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableSequence

from .config import get_llm, logger

# Agent 1: classifies a paper abstract into a topic
class ClassificationAgent:

    # This function returns a dict with keys: topic, confidence, reason 
    def __init__(self):
        llm = get_llm()

        prompt = ChatPromptTemplate.from_messages([
            (
                "system",
                "You are a research-paper topic classifier. "
                "Given an abstract, you MUST respond in valid JSON with "
                'keys: "topic", "confidence", and "reason". '
                "Use short labels like 'Machine Learning', 'Databases', "
                "'Robotics', 'Security', etc.",
            ),
            (
                "human",
                "Abstract:\n{abstract}\n\n"
                "Return JSON only, no extra text."
            ),
        ])

        # chain: prompt -> llm
        self.chain: RunnableSequence = prompt | llm

    # This function return the dict described above
    def classify(self, abstract: str) -> Dict:
        logger.info("ClassificationAgent: classifying abstract.")
        response = self.chain.invoke({"abstract": abstract})
        text = response.content

        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            # Fallback: try to find JSON-like substring or wrap
            logger.warning("ClassificationAgent: JSON parse failed, wrapping in fallback.")
            data = {"topic": text.strip(), "confidence": "unknown", "reason": "LLM free-form output"}

        return data

# Agent 2: summarizes a topic given multiple papers
class TopicSummaryAgent:
    """
    Agent 2: takes a topic + list of (title, abstract) and returns a Markdown summary.
    """

    # This function returns a Markdown string
    def __init__(self):
        llm = get_llm()

        prompt = ChatPromptTemplate.from_messages([
            (
                "system",
                "You are a helpful research assistant. "
                "Given a topic and multiple papers, produce a short Markdown summary. "
                "Use bullet points and keep it concise."
            ),
            (
                "human",
                "Topic: {topic}\n\n"
                "Papers:\n{papers_text}\n\n"
                "Write a Markdown summary with:\n"
                "- 1 sentence overview of the topic\n"
                "- 2-4 bullet points highlighting key insights\n"
                "- A final line: 'Total papers: N' (replace N)."
            ),
        ])

        self.chain: RunnableSequence = prompt | llm

    # This function returns the Markdown string
    def summarize_topic(self, topic: str, papers: List[Dict]) -> str:
        """
        papers: list of dicts with at least 'title' and 'abstract'.
        """
        logger.info(f"TopicSummaryAgent: summarizing topic '{topic}' with {len(papers)} papers.")

        joined = "\n\n".join(
            f"- Title: {p['title']}\n  Abstract: {p['abstract']}"
            for p in papers
        )

        response = self.chain.invoke({"topic": topic, "papers_text": joined})
        return response.content
