# Talent Market Scout – AI-Powered Job Market Research Agent

Talent Market Scout is an AI-powered job market research agent built using Python and LangGraph. It analyzes real job postings based on a user's preferred job role, location, experience level, and work mode.

The agent uses an LLM to identify ambiguous requests and ask follow-up questions through Human-in-the-Loop (HITL) interaction. It retrieves job postings using the Adzuna API, analyzes hiring trends, and generates structured JSON and Markdown reports.

## Features

- **AI-Powered Request Understanding:** Uses an LLM to identify unclear or incomplete job search requests.
- **Human-in-the-Loop (HITL):** Asks clarification questions and resumes execution using LangGraph.
- **Real-Time Job Search:** Retrieves job postings through the Adzuna API.
- **Data Cleaning:** Normalizes job information and removes duplicate postings.
- **Automatic Retry:** Broadens the search when fewer than 10 job postings are found, with a maximum of two retries.
- **Market Analysis:** Identifies in-demand skills, top employers, salary insights, and hiring demand.
- **Structured Reports:** Generates both JSON and readable Markdown reports.
- **Error Handling:** Handles API errors, missing credentials, and invalid responses.

## Tech Stack

- Python
- LangGraph
- LangChain
- Groq LLM API
- Adzuna Jobs API
- Pydantic
- Requests
- Python-dotenv

## Project Structure

```text
talent-market-scout/
│
├── main.py
├── graph.py
├── state.py
├── tools.py
├── prompts.py
├── schemas.py
├── analysis.py
│
├── samples/
│   ├── clear_request.json
│   ├── clear_report.json
│   ├── clear_report.md
│   ├── ambiguous_request.json
│   ├── ambiguous_report.json
│   ├── ambiguous_report.md
│   ├── latest_report.json
│   └── latest_report.md
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Prerequisites

- Python 3.11 or later
- Groq API key
- Adzuna API credentials

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Anushka-Nawale/talent-market-scout.git
cd talent-market-scout
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

Add your API credentials:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b

ADZUNA_APP_ID=your_adzuna_app_id
ADZUNA_APP_KEY=your_adzuna_app_key
```

**Important:** Never upload your actual `.env` file or API credentials to GitHub.

## Run the Project

From the project directory, run:

```bash
python main.py
```

Enter the requested details:

- Job role
- Location
- Experience level
- Work mode

If the request is ambiguous, the agent asks clarification questions before proceeding.

## How It Works

1. The user provides job search preferences.
2. The LLM checks whether the request is sufficiently clear.
3. If clarification is needed, LangGraph pauses execution using Human-in-the-Loop.
4. The user provides the missing information, and the graph resumes.
5. The agent retrieves job postings from Adzuna.
6. The retrieved postings are normalized and deduplicated.
7. If too few postings are found, the agent broadens the search and retries.
8. Python analysis calculates job demand, salary insights, employer demand, and skill trends.
9. The final report is generated in JSON and Markdown formats.

## Architecture

```mermaid
flowchart TD
    A[User Input] --> B[Check Request Clarity]
    B --> C{Request Clear?}
    C -->|No| D[HITL Clarification]
    D --> B
    C -->|Yes| E[Search Job Postings]
    E --> F[Normalize and Deduplicate]
    F --> G{Enough Jobs?}
    G -->|No, retries available| H[Broaden Search]
    H --> E
    G -->|Yes or retries exhausted| I[Analyze Market]
    I --> J[Generate Reports]
    J --> K[JSON and Markdown Output]
```

## Sample Outputs

The `samples/` directory contains example inputs and generated reports for:

- **Clear Request:** A specific job search request that proceeds directly to job retrieval and analysis.
- **Ambiguous Request:** An incomplete request that triggers clarification before the agent continues.

Each scenario includes its input and corresponding JSON and Markdown output.

## Limitations

- Job search results depend on the availability and coverage of the Adzuna API.
- Salary insights are based only on available employer-disclosed salary information; predicted salaries are excluded.
- Experience level and work mode are collected but are not currently used as strict filters on job postings.
- LangGraph MemorySaver maintains conversation state in memory and does not persist it across application restarts.
- Hiring demand is estimated from the number of retrieved postings and should not be treated as a complete measure of the job market.

## Future Improvements

- Add more job data sources.
- Improve job filtering by experience level and work mode.
- Add persistent storage for reports and conversation history.
- Develop a web-based dashboard for interactive market insights.

## Author

**Anushka Nawale**

- GitHub: https://github.com/Anushka-Nawale
- LinkedIn: https://www.linkedin.com/in/anushkanawale/