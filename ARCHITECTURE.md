# Talent Market Scout – System Architecture

## 1. Project Overview

Talent Market Scout is an AI-powered job market research agent built using Python and LangGraph. It accepts a user's job role, location, experience level, and preferred work mode, retrieves real job postings through the Adzuna API, and generates a structured job market analysis.

The system uses an LLM for request clarity detection and LangGraph for workflow orchestration and Human-in-the-Loop (HITL) interaction.

## 2. Architecture and Components

The application follows a state-based workflow implemented using LangGraph.

**Main components:**

- **main.py – User Interface:** Accepts user inputs through the command-line interface, handles clarification responses, invokes the graph, and saves the final reports.
- **state.py – Shared State:** Defines the state structure used to pass user preferences, job postings, analysis results, and report data between graph nodes.
- **graph.py – Workflow Orchestration:** Defines the LangGraph workflow, manages node execution, HITL interruptions, job-search retries, and report generation.
- **prompts.py – Prompt Management:** Contains the prompt used by the LLM to identify unclear or incomplete user requests.
- **tools.py – Job Search and Data Processing:** Connects to the Adzuna API, retrieves job postings, normalizes job data, and removes duplicates.
- **schemas.py – Data Validation:** Defines Pydantic models to validate request clarity and structured market analysis.
- **analysis.py – Market Analysis:** Performs Python-based analysis of job demand, salary information, employer demand, and in-demand skills.

## 3. Workflow

1. **User Input:** The user enters job role, location, experience level, and work mode.
2. **Request Clarity Check:** The Groq-powered LLM checks whether the request contains sufficient information.
3. **HITL Clarification:** If information is missing or ambiguous, LangGraph pauses execution using `interrupt()`. The user provides clarification, and execution resumes using `Command(resume=...)`.
4. **Job Search:** The agent retrieves relevant job postings from the Adzuna API.
5. **Data Processing:** Job information is normalized and duplicate postings are removed.
6. **Retry Mechanism:** If fewer than 10 postings are found, the search is broadened and retried, with a maximum of two retries.
7. **Market Analysis:** Python functions calculate job demand, salary insights, top employers, and skill trends.
8. **Report Generation:** Pydantic validates the structured report, which is saved in JSON and Markdown formats.

## 4. Technology Stack

- **Language:** Python
- **Workflow Orchestration:** LangGraph
- **LLM Integration:** Groq API with an OpenAI-compatible model
- **Job Data Source:** Adzuna API
- **Validation:** Pydantic
- **Environment Management:** Python-dotenv
- **HTTP Requests:** Requests
- **State Management:** LangGraph MemorySaver

## 5. Output and Limitations

The application generates structured JSON and readable Markdown reports containing job demand, salary insights, employer information, skills, hiring outlook, and data limitations.

The quality of the analysis depends on the job postings returned by Adzuna. Experience level and work mode are collected but are not currently applied as strict API filters. Salary insights use employer-disclosed salary information, excluding predicted salaries. MemorySaver maintains state in memory and does not persist across application restarts.

**Repository:** https://github.com/Anushka-Nawale/talent-market-scout-agent