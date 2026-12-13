
import os
import json

from dotenv import load_dotenv
from langchain_groq import ChatGroq

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import interrupt

from state import TalentMarketState
from tools import search_jobs, remove_duplicates
from analysis import analyze_market
from schemas import RequestClarity, MarketReport, MarketAnalysis
from prompts import REQUEST_CLARITY_PROMPT


# --------------------------------------------------
# ENVIRONMENT CONFIGURATION
# --------------------------------------------------

load_dotenv(override=True)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing from .env")


# --------------------------------------------------
# LLM CONFIGURATION
# --------------------------------------------------

llm = ChatGroq(
    model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
    temperature=0,
    api_key=GROQ_API_KEY
)

clarity_llm = llm.with_structured_output(
    RequestClarity,
    method="json_mode"
)


# --------------------------------------------------
# COUNTRY AND CURRENCY CONFIGURATION
# --------------------------------------------------

COUNTRY_DETAILS = {
    "india": {"code": "in", "currency": "INR"},
    "in": {"code": "in", "currency": "INR"},

    "usa": {"code": "us", "currency": "USD"},
    "us": {"code": "us", "currency": "USD"},
    "united states": {"code": "us", "currency": "USD"},

    "uk": {"code": "gb", "currency": "GBP"},
    "gb": {"code": "gb", "currency": "GBP"},
    "united kingdom": {"code": "gb", "currency": "GBP"},

    "canada": {"code": "ca", "currency": "CAD"},
    "ca": {"code": "ca", "currency": "CAD"},

    "australia": {"code": "au", "currency": "AUD"},
    "au": {"code": "au", "currency": "AUD"}
}


def get_country_details(location: str):
    """
    Identify the Adzuna country code and salary currency
    from the last part of the location.
    """

    location_parts = [
        part.strip()
        for part in location.split(",")
        if part.strip()
    ]

    if not location_parts:
        raise ValueError("A valid location is required.")

    country_name = location_parts[-1].casefold()

    details = COUNTRY_DETAILS.get(country_name)

    if details is None:
        raise ValueError(
            "Please provide a supported country in the location. "
            "Supported countries: India, USA, UK, Canada and Australia."
        )

    return details, location_parts


# --------------------------------------------------
# NODE 1: CHECK REQUEST CLARITY
# --------------------------------------------------

def check_request(state: TalentMarketState):

    user_details = {
        "role": state["role"],
        "location": state["location"],
        "experience_level": state["experience_level"],
        "work_mode": state["work_mode"]
    }

    prompt = (
        REQUEST_CLARITY_PROMPT
        + "\n\nUser request:\n"
        + json.dumps(user_details, indent=2)
    )

    result = clarity_llm.invoke(prompt)

    return {
        "is_request_clear": result.is_clear,
        "clarification_questions": result.clarification_questions
    }


# --------------------------------------------------
# NODE 2: HUMAN-IN-THE-LOOP CLARIFICATION
# --------------------------------------------------

def clarify_request(state: TalentMarketState):

    questions = state["clarification_questions"]

    answers = interrupt({
        "message": "Your job search request needs clarification.",
        "questions": questions,
        "required_fields": [
            "role",
            "location",
            "experience_level",
            "work_mode"
        ]
    })

    if not isinstance(answers, dict):
        raise ValueError(
            "Clarification answers must be provided as a dictionary."
        )

    updated_details = {}

    fields = [
        "role",
        "location",
        "experience_level",
        "work_mode"
    ]

    for field in fields:

        value = answers.get(field)

        if value is not None and str(value).strip():
            updated_details[field] = str(value).strip()

    updated_answers = {
        **state.get("clarification_answers", {}),
        **updated_details
    }

    return {
        **updated_details,
        "clarification_answers": updated_answers
    }


# --------------------------------------------------
# ROUTING: CHECK WHETHER CLARIFICATION IS REQUIRED
# --------------------------------------------------

def route_after_clarity(state: TalentMarketState):

    if state["is_request_clear"]:
        return "search_jobs"

    return "clarify_request"


# --------------------------------------------------
# NODE 3: SEARCH JOB POSTINGS
# --------------------------------------------------

def search_job_postings(state: TalentMarketState):

    role = state["role"]
    location = state["location"]

    country_details, location_parts = get_country_details(location)

    country = country_details["code"]

    # Initial search using the complete location
    jobs = search_jobs(
        role=role,
        location=location,
        country=country
    )

    retry_count = 0

    # Prepare broader location options
    broader_locations = []

    if len(location_parts) > 1:

        # First retry: remove the country from the location
        broader_locations.append(
            ", ".join(location_parts[:-1])
        )

    # Second retry: search across the country
    country_location = {
        "in": "India",
        "us": "United States",
        "gb": "United Kingdom",
        "ca": "Canada",
        "au": "Australia"
    }[country]

    broader_locations.append(country_location)

    # Remove duplicate locations
    broader_locations = list(dict.fromkeys(broader_locations))

    # Retry at most two times if fewer than 10 jobs are found
    for broader_location in broader_locations:

        if len(jobs) >= 10 or retry_count >= 2:
            break

        if broader_location.casefold() == location.casefold():
            continue

        retry_count += 1

        print(
            f"Too few jobs. Retrying with location: "
            f"{broader_location}"
        )

        additional_jobs = search_jobs(
            role=role,
            location=broader_location,
            country=country
        )

        # Combine results and remove duplicate postings
        jobs = remove_duplicates(jobs + additional_jobs)

    return {
        "job_postings": jobs,
        "total_jobs_found": len(jobs),
        "retry_count": retry_count,
        "search_query": f"{role} in {location}"
    }


# --------------------------------------------------
# NODE 4: ANALYSE MARKET DATA
# --------------------------------------------------

def analyse_market(state: TalentMarketState):

    country_details, _ = get_country_details(state["location"])

    currency = country_details["currency"]

    result = analyze_market(
        jobs=state["job_postings"],
        role=state["role"],
        location=state["location"],
        experience_level=state["experience_level"],
        work_mode=state["work_mode"],
        currency=currency
    )

    return {
        "market_analysis": result
    }


# --------------------------------------------------
# NODE 5: GENERATE FINAL REPORT
# --------------------------------------------------


def generate_report(state: TalentMarketState):

    analysis_data = state["market_analysis"]

    # Validate calculated statistics using Pydantic
    analysis = MarketAnalysis.model_validate(analysis_data)

    report = MarketReport(
        report_title=(
            f"{state['role']} Market Report - "
            f"{state['location']}"
        ),
        analysis=analysis
    )

    final_json = report.model_dump()

    analysis = final_json["analysis"]
    salary = analysis["salary_insights"]

    def format_salary(value):
        if value is None:
            return "Not disclosed"

        return f"{value:,.2f} {salary['currency']}"

    def format_job_count(count):
        return f"{count} job" if count == 1 else f"{count} jobs"

    employers = analysis["top_employers"]
    skills = analysis["top_skills"]

    employer_text = (
        "\n".join(
            f"- {item['company_name']}: "
            f"{format_job_count(item['job_count'])}"
            for item in employers
        )
        if employers else "- No employer data available."
    )

    skill_text = (
        "\n".join(
            f"- {item['skill']}: "
            f"{format_job_count(item['job_count'])} "
            f"({item['percentage']}%)"
            for item in skills
        )
        if skills else "- No matching skills identified."
    )

    limitations_text = (
        "\n".join(
            f"- {item}"
            for item in analysis["data_limitations"]
        )
        if analysis["data_limitations"]
        else "- No additional limitations reported."
    )

    # Generate a clean hiring outlook directly from report data
    total_jobs = analysis["total_relevant_jobs"]
    demand_level = analysis["demand_level"]

    if total_jobs == 0:
        hiring_outlook = (
            "No job postings were returned by the search. "
            "Try broadening the search."
        )
    else:
        hiring_outlook = (
            f"The search returned {total_jobs} job postings for "
            f"{analysis['role']} in {analysis['location']}. "
            f"The observed sample demand is {demand_level}. "
            "This result is based only on retrieved postings and "
            "should not be treated as a complete measure of the "
            "overall job market."
        )

    # Keep JSON and Markdown hiring outlook consistent
    analysis["hiring_outlook"] = hiring_outlook

    markdown = f"""# {final_json['report_title']}

## Job Market Overview

- **Role:** {analysis['role']}
- **Location:** {analysis['location']}
- **Total Jobs Found:** {total_jobs}
- **Observed Sample Demand:** {demand_level}
- **Search Retries:** {state.get('retry_count', 0)}

## Salary Insights

- **Currency:** {salary['currency']}
- **Minimum Salary:** {format_salary(salary['minimum_salary'])}
- **Median Salary:** {format_salary(salary['median_salary'])}
- **Maximum Salary:** {format_salary(salary['maximum_salary'])}
- **25th Percentile:** {format_salary(salary['percentile_25'])}
- **75th Percentile:** {format_salary(salary['percentile_75'])}
- **Salary Disclosed Jobs:** {salary['salary_disclosed_jobs']}
- **Salary Disclosure:** {salary['salary_disclosure_percentage']}%

## Top Employers

{employer_text}

## In-Demand Skills

{skill_text}

## Hiring Outlook

{hiring_outlook}

## Data Limitations

{limitations_text}
"""

    return {
        "final_json": final_json,
        "final_markdown": markdown
    }

# --------------------------------------------------
# BUILD LANGGRAPH WORKFLOW
# --------------------------------------------------

def build_graph():

    workflow = StateGraph(TalentMarketState)

    # Register graph nodes
    workflow.add_node("check_request", check_request)
    workflow.add_node("clarify_request", clarify_request)
    workflow.add_node("search_jobs", search_job_postings)
    workflow.add_node("analyse_market", analyse_market)
    workflow.add_node("generate_report", generate_report)

    # Starting point
    workflow.add_edge(START, "check_request")

    # Conditional routing after clarity check
    workflow.add_conditional_edges(
        "check_request",
        route_after_clarity,
        {
            "clarify_request": "clarify_request",
            "search_jobs": "search_jobs"
        }
    )

    # Recheck after human clarification
    workflow.add_edge("clarify_request", "check_request")

    # Continue the workflow
    workflow.add_edge("search_jobs", "analyse_market")
    workflow.add_edge("analyse_market", "generate_report")
    workflow.add_edge("generate_report", END)

    # In-memory checkpointing for HITL pause/resume
    memory = MemorySaver()

    return workflow.compile(checkpointer=memory)
