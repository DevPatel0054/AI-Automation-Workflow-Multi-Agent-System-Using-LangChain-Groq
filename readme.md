# AI Automation Workflow – Multi-Agent System Using LangChain + Groq

## Overview
This project implements a **multi-agent AI automation pipeline** using **LangChain** and **Groq’s free LLaMA-3.1 models**.  
The system takes **research paper abstracts**, classifies them into topics using Agent 1, and then generates topic-wise Markdown summaries using Agent 2.

The workflow demonstrates:
- Multi-agent collaboration  
- Multi-step orchestration  
- Structured LLM outputs (JSON + Markdown)
- Logging & reasoning trace  
- Configurable LLM backend  
- Clean project structure  
- Unit testing  

This fulfills all project requirements from the assignment.

---

# System Architecture

The full architecture includes:  
- **Two LLM Agents**
- **One orchestrator (workflow manager)**
- **Input data processor**
- **Output generator**
- **Logging layer (runtime transparency)**
- **Configuration layer (LLM + keys + logging)**  

---

##  Architecture Diagram (High-Level Workflow)

                ┌────────────────────────┐
                │   data/papers.json      │
                │  (input abstracts)      │
                └───────────┬────────────┘
                            │
                            ▼
               ┌──────────────────────────┐
               │ Agent 1: Classifier      │
               │ - Takes abstract         │
               │ - Outputs JSON topic     │
               └───────────┬─────────────┘
                           │
                           ▼
              ┌───────────────────────────┐
              │   Workflow Orchestrator    │
              │ - Groups papers by topic   │
              └───────────┬───────────────┘
                          │
                          ▼
            ┌──────────────────────────────┐
            │ Agent 2: Topic Summarizer    │
            │ - Takes topic + papers       │
            │ - Outputs Markdown summary   │
            └───────────┬──────────────────┘
                        │
                        ▼
            ┌──────────────────────────────┐
            │   data/output.json           │
            │  (final structured output)   │
            └──────────────────────────────┘


---

# Detailed Explanation of Every File

---

## **1. `config.py` — Configuration Layer**
This file handles:
- Loading environment variables (`GROQ_API_KEY`)
- Setting up logging
- Creating the Groq LLM client
- Providing a reusable `get_llm()` function for all agents

### What it does:
- Initializes a Groq client using:  
  `model="llama-3.1-8b-instant"`  
- Creates a **global logger** used everywhere
- Makes LLM usage consistent across the project

---

## **2. `agents.py` — Agent Definitions**
This file defines the two AI agents:

### **Agent 1 — ClassificationAgent**
- Input: a single research paper abstract  
- Output: structured JSON object  

Example:
```json
{
  "topic": "Machine Learning",
  "confidence": 0.9,
  "reason": "Mentions convolutional neural networks and CIFAR-10 dataset."
}
```

### **Agent 2 — TopicSummaryAgent**

Agent 2 takes the grouped papers from Agent 1 and generates a short, clean **Markdown summary** for each topic.

#### **Input**
- `topic` → e.g., "Databases"
- `papers` → list of papers under that topic (title + abstract)

#### **Output**
A Markdown summary such as:
```md
# Databases
## Summary
- Key insight 1
- Key insight 2
Total papers: 1
```


## Installation & How to Run

Follow these steps to get the project up and running.

### 1. Create & Activate Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate   # macOS/Linux
# .venv\Scripts\activate    # Windows
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Set Up Environment Variables

Create a `.env` file in the project root:

```bash
GROQ_API_KEY=gsk_your_actual_groq_key_here
```

### 4. Run the Project

```bash
python main.py
```

### 5. Run Tests

The project includes unit tests to verify workflow correctness. Run tests with:

```bash
pytest tests/
```

Or with verbose output:

```bash
pytest tests/ -v
```

The test suite includes:
- **TestLoadPapers**: Verifies JSON file loading functionality
- **TestClassificationAgent**: Tests agent classification behavior and JSON parsing
- **TestTopicSummaryAgent**: Tests Markdown summary generation
- **TestWorkflowIntegration**: End-to-end workflow test with mocked agents

All tests use mocking to avoid actual API calls during testing, making them fast and reliable.

---

## Testing

The project includes **5 unit tests** organized into 4 test classes:

1. **`test_load_papers_valid_json`**: Verifies loading valid JSON files
2. **`test_load_papers_empty_list`**: Tests handling of empty input
3. **`test_classify_returns_valid_structure`**: Ensures classification returns expected JSON structure
4. **`test_classify_handles_invalid_json`**: Tests graceful handling of invalid LLM responses
5. **`test_summarize_topic_returns_markdown`**: Verifies Markdown output format
6. **`test_summarize_topic_with_multiple_papers`**: Tests summarization with multiple papers
7. **`test_workflow_groups_papers_by_topic`**: End-to-end integration test verifying topic grouping

Tests use `unittest.mock` to mock LLM calls, ensuring:
- Fast execution (no API calls)
- Reliable results (no network dependencies)
- Cost-free testing (no API usage)

---

## Agent Structure & Reasoning Chain

### Agent 1: ClassificationAgent
- **Purpose**: Classify research paper abstracts into topics
- **Input**: Raw abstract text (string)
- **Processing**: Uses LangChain prompt template with system instructions for JSON output
- **Output**: Structured JSON with `topic`, `confidence`, and `reason` fields
- **Error Handling**: Falls back to safe defaults if JSON parsing fails

### Agent 2: TopicSummaryAgent
- **Purpose**: Generate Markdown summaries for grouped papers by topic
- **Input**: Topic name (string) + list of paper dictionaries
- **Processing**: Formats papers into text, uses LangChain prompt for Markdown generation
- **Output**: Markdown-formatted summary string
- **Structure**: Includes overview, key insights, and paper count

### Workflow Orchestrator
- **Step 1**: Load papers from JSON file
- **Step 2**: Classify each paper using Agent 1 (sequential processing)
- **Step 3**: Group papers by topic using Python `defaultdict`
- **Step 4**: Generate summaries for each topic using Agent 2
- **Step 5**: Assemble final result structure
- **Step 6**: Save to JSON output file

### Logging & Transparency
All steps log their actions using Python's `logging` module:
- Paper loading progress
- Classification results (topic, confidence)
- Topic grouping status
- Summary generation completion
- File save confirmations

Logs are formatted with timestamps and log levels for easy debugging.# AI-Automation-Workflow-Multi-Agent-System-Using-LangChain-Groq
