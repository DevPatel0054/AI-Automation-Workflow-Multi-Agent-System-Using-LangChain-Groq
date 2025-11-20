# ai_automation/workflow.py

import json
from collections import defaultdict
from pathlib import Path
from typing import Dict, List

from .config import logger
from .agents import ClassificationAgent, TopicSummaryAgent


def load_papers(path: str) -> List[Dict]:
    logger.info(f"Loading papers from {path}")
    data_path = Path(path)
    with data_path.open("r", encoding="utf-8") as f:
        papers = json.load(f)
    logger.info(f"Loaded {len(papers)} papers.")
    return papers


def run_workflow(input_path: str, output_path: str) -> Dict:
    """
    Main orchestration function:
    1. Load papers
    2. Classify each paper (Agent 1)
    3. Group by topic
    4. Summarize each topic (Agent 2)
    5. Save JSON to output file
    6. Return the result dict for testing
    """

    classification_agent = ClassificationAgent()
    summary_agent = TopicSummaryAgent()

    papers = load_papers(input_path)

    # Step 2: classify each paper
    logger.info("Starting classification of papers.")
    classified_papers = []
    for p in papers:
        cls = classification_agent.classify(p["abstract"])
        logger.info(
            f"Paper '{p.get('title', 'unknown')}' "
            f"classified as topic '{cls.get('topic')}' "
            f"(confidence={cls.get('confidence')})"
        )
        enriched = {**p, "classification": cls}
        classified_papers.append(enriched)

    # Step 3: group by topic
    logger.info("Grouping papers by topic.")
    topics: Dict[str, List[Dict]] = defaultdict(list)
    for p in classified_papers:
        topic = p["classification"].get("topic", "Unknown")
        topics[topic].append(p)

    # Step 4: summarize each topic
    logger.info("Summarizing topics.")
    topic_summaries: Dict[str, str] = {}
    for topic, grouped_papers in topics.items():
        summary_md = summary_agent.summarize_topic(topic, grouped_papers)
        logger.info(f"Summary for topic '{topic}' generated.")
        topic_summaries[topic] = summary_md

    # Step 5: build final result schema
    result = {
        "num_papers": len(papers),
        "topics": [
            {
                "topic": topic,
                "num_papers": len(grouped_papers),
                "papers": grouped_papers,
                "summary_markdown": topic_summaries[topic],
            }
            for topic, grouped_papers in topics.items()
        ],
    }

    # Step 6: save to JSON
    logger.info(f"Saving result to {output_path}")
    out_path = Path(output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)

    logger.info("Workflow complete.")
    return result
