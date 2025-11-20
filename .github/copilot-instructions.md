# Copilot Instructions for AI Automation Workflow – Multi-Agent System Using LangChain + Groq

## Project Overview
- Multi-agent pipeline for classifying and summarizing research paper abstracts
- Uses LangChain and Groq LLaMA-3.1 models
- Input: `data/papers.json` (list of abstracts)
- Output: `data/output.json` (topic-wise Markdown summaries)

## Architecture & Key Files
- `ai_automation/agents.py`: Defines two agents
  - `ClassificationAgent`: Classifies abstracts, outputs JSON (`topic`, `confidence`, `reason`)
  - `TopicSummaryAgent`: Summarizes papers by topic, outputs Markdown
- `ai_automation/workflow.py`: Orchestrates the pipeline
  - Loads input, runs agents, groups by topic, saves output
- `ai_automation/config.py`: Centralizes config
  - Loads env vars, sets up Groq client, global logger
- `main.py`: Entry point, runs the workflow
- `data/papers.json`: Input data
- `data/output.json`: Output data
- `tests/`: Unit tests (mock LLM calls)

## Developer Workflows
- **Setup**: Create `.env` with `GROQ_API_KEY`, install from `requirements.txt`
- **Run**: `python main.py` (processes input, generates output)
- **Test**: `pytest tests/` (all LLM calls are mocked)

## Patterns & Conventions
- **Agents**: Always return structured output (JSON for classification, Markdown for summaries)
- **Error Handling**: Agents fallback to safe defaults if LLM output is invalid
- **Logging**: Use the global logger from `config.py` for all runtime events
- **Data Flow**: Sequential—classify, group, summarize, save
- **Testing**: Use `unittest.mock` to avoid real API calls

## Integration Points
- **LangChain**: Used for prompt templates and LLM orchestration
- **Groq**: LLM backend, configured via `config.py`
- **Environment Variables**: API key via `.env`

## Examples
- ClassificationAgent output:
  ```json
  {"topic": "Machine Learning", "confidence": 0.9, "reason": "Mentions convolutional neural networks."}
  ```
- TopicSummaryAgent output:
  ```md
  # Databases
  ## Summary
  - Key insight 1
  Total papers: 1
  ```

## Tips for AI Agents
- Use the provided logger for all diagnostics
- Mock LLM calls in tests to ensure reliability
- Follow the data flow: load → classify → group → summarize → save
- Reference `config.py` for any LLM or logging setup
- Maintain structured outputs for downstream processing

---
For more details, see `README.md` and source files in `ai_automation/`.
