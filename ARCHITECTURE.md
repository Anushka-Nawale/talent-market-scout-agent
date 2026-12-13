# Talent Market Scout – System Architecture

## 1. Architecture Overview

Talent Market Scout is an AI-powered job market research agent built using Python and LangGraph. It accepts job preferences such as role, location, experience level, and work mode, retrieves real job postings using the Adzuna API, and generates structured JSON and Markdown market reports.

The application uses Groq-powered LLM integration for request clarity detection, LangGraph for workflow orchestration, Pydantic for data validation, and Python for deterministic market analysis.

### Main Components

| Component | Responsibility |
|---|---|
| `main.py` | CLI input, clarification handling, graph execution, and report saving |
| `graph.py` | LangGraph nodes, routing, HITL, retries, and report generation |
| `state.py` | Typed shared workflow state |
| `prompts.py` | LLM prompt for request clarity detection |
| `tools.py` | Adzuna API integration, data normalization, and deduplication |
| `schemas.py` | Pydantic models for structured validation |
| `analysis.py` | Job demand, salary, employer, and skill analysis |

## 2. Workflow

1. User provides job role, location, experience level, and work mode.
2. The Groq LLM checks whether the request is clear and sufficiently specific.
3. If clarification is required, the graph pauses for user input. Otherwise, it proceeds directly to job search.
4. Job postings are retrieved from the Adzuna API.
5. Results are normalized and duplicate postings are removed.
6. If fewer than 10 postings are found, the search is broadened and retried, up to two times.
7. Python analysis calculates job demand, salary insights, top employers, and in-demand skills.
8. Pydantic validates the structured report, which is saved as JSON and Markdown.

## 3. Human-in-the-Loop

Human-in-the-Loop interaction is implemented using LangGraph's `interrupt()` and `Command(resume=...)` mechanisms.

The LLM identifies missing or ambiguous information, such as an unspecified work mode or an unclear job role. The graph pauses and presents clarification questions to the user. After the user responds, the workflow resumes from the interrupted point rather than restarting the entire process.

A LangGraph `MemorySaver` checkpointer maintains the workflow state during execution.

## 4. Failure Modes and Handling

- **Missing API credentials:** The application checks required environment variables and reports configuration errors.
- **API authentication or rate-limit errors:** HTTP errors are handled and reported.
- **Network failures and invalid API responses:** Request exceptions, timeouts, and invalid response structures are handled.
- **Duplicate job postings:** Results are normalized and deduplicated before analysis.
- **Insufficient job results:** The search is broadened and retried up to two times.
- **Missing salary information:** Salary insights use employer-disclosed salaries only; predicted salaries are excluded.
- **Limited job-market coverage:** Reports disclose limitations when few postings or insufficient salary data are available.

## 5. Technology Stack

- Python
- LangGraph and LangChain
- Groq LLM API (`openai/gpt-oss-120b`)
- Adzuna Jobs API
- Pydantic
- Requests
- Python-dotenv
- LangGraph MemorySaver

## 6. What's Next

- Apply experience-level and work-mode filters more strictly.
- Integrate additional job data sources for broader market coverage.
- Add persistent storage for reports and conversation history.
- Introduce a web dashboard for interactive market insights.
- Improve LLM output validation and add fallback handling for malformed responses.

## 7. Output

The agent produces JSON and Markdown reports containing job demand, salary insights, employer demand, in-demand skills, hiring outlook, and data limitations.

**Repository:** https://github.com/Anushka-Nawale/talent-market-scout-agent