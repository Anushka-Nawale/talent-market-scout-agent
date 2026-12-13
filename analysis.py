
import re
import math

from collections import Counter
from statistics import median, quantiles
from typing import List, Dict, Any, Optional


# Canonical skill names and common variations
SKILL_KEYWORDS = {
    "Python": ["Python"],
    "Java": ["Java"],
    "JavaScript": ["JavaScript", "JS"],
    "C++": ["C++"],
    "SQL": ["SQL"],
    "React": ["React", "React.js"],
    "Angular": ["Angular"],
    "Node.js": ["Node.js", "Node JS", "NodeJS"],
    "Django": ["Django"],
    "FastAPI": ["FastAPI"],
    "Spring Boot": ["Spring Boot"],
    "Machine Learning": ["Machine Learning", "ML"],
    "Deep Learning": ["Deep Learning"],
    "Generative AI": ["Generative AI", "Gen AI", "GenAI"],
    "LLM": [
        "LLM",
        "LLMs",
        "Large Language Model",
        "Large Language Models"
    ],
    "RAG": ["RAG", "Retrieval-Augmented Generation"],
    "AWS": ["AWS", "Amazon Web Services"],
    "Azure": ["Azure", "Microsoft Azure"],
    "Docker": ["Docker"],
    "Kubernetes": ["Kubernetes", "K8s"],
    "Linux": ["Linux"],
    "Git": ["Git"],
    "Excel": ["Excel", "Microsoft Excel"],
    "Power BI": ["Power BI", "PowerBI"],
    "Tableau": ["Tableau"],
    "Data Analysis": ["Data Analysis", "Data Analytics"],
    "Pandas": ["Pandas"],
    "NumPy": ["NumPy", "Numerical Python"]
}


def contains_keyword(text: str, keyword: str) -> bool:
    """
    Check whether a keyword appears as a separate term.
    Avoid matching partial words accidentally.
    """

    pattern = r"(?<!\w)" + re.escape(keyword) + r"(?!\w)"

    return bool(re.search(pattern, text, re.IGNORECASE))


def extract_skills(
    jobs: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """
    Extract skills from job titles and descriptions
    and calculate their frequency across job postings.
    """

    skill_counts = Counter()

    for job in jobs:

        description = str(job.get("description") or "")
        title = str(job.get("title") or "")

        text = f"{title} {description}"

        for skill, variations in SKILL_KEYWORDS.items():

            # Count each canonical skill only once per posting
            if any(
                contains_keyword(text, variation)
                for variation in variations
            ):
                skill_counts[skill] += 1

    total_jobs = len(jobs)

    top_skills = []

    for skill, count in skill_counts.most_common(10):

        percentage = (
            round((count / total_jobs) * 100, 2)
            if total_jobs else 0
        )

        top_skills.append({
            "skill": skill,
            "job_count": count,
            "percentage": percentage
        })

    return top_skills


def calculate_salary_insights(
    jobs: List[Dict[str, Any]],
    currency: str = "INR"
) -> Dict[str, Any]:
    """
    Calculate salary statistics using only
    employer-disclosed salary records.

    Adzuna-predicted salaries are excluded.
    """

    disclosed_salaries = []

    for job in jobs:

        salary_min = job.get("salary_min")
        salary_max = job.get("salary_max")

        # Exclude predicted salaries
        if job.get("salary_is_predicted") is not False:
            continue

        if salary_min is None or salary_max is None:
            continue

        try:
            minimum = float(salary_min)
            maximum = float(salary_max)

            # Reject invalid salary values
            if not math.isfinite(minimum) or not math.isfinite(maximum):
                continue

            if minimum < 0 or maximum < 0 or minimum > maximum:
                continue

            disclosed_salaries.append((minimum, maximum))

        except (ValueError, TypeError):
            continue

    salary_count = len(disclosed_salaries)
    total_jobs = len(jobs)

    if salary_count > 0:

        lower_values = [
            item[0] for item in disclosed_salaries
        ]

        upper_values = [
            item[1] for item in disclosed_salaries
        ]

        # Midpoint represents the centre of each salary range
        midpoints = [
            (minimum + maximum) / 2
            for minimum, maximum in disclosed_salaries
        ]

        salary_minimum = min(lower_values)
        salary_maximum = max(upper_values)
        salary_median = median(midpoints)

        if salary_count >= 2:

            quartile_values = quantiles(
                midpoints,
                n=4,
                method="inclusive"
            )

            percentile_25 = quartile_values[0]
            percentile_75 = quartile_values[2]

        else:
            percentile_25 = None
            percentile_75 = None

    else:

        salary_minimum = None
        salary_maximum = None
        salary_median = None
        percentile_25 = None
        percentile_75 = None

    disclosure_percentage = (
        round((salary_count / total_jobs) * 100, 2)
        if total_jobs else 0
    )

    return {
        "currency": currency,
        "minimum_salary": round(salary_minimum, 2) if salary_minimum is not None else None,
        "median_salary": round(salary_median, 2) if salary_median is not None else None,
        "maximum_salary": round(salary_maximum, 2) if salary_maximum is not None else None,
        "percentile_25": round(percentile_25, 2) if percentile_25 is not None else None,
        "percentile_75": round(percentile_75, 2) if percentile_75 is not None else None,
        "salary_disclosed_jobs": salary_count,
        "salary_disclosure_percentage": disclosure_percentage
    }


def calculate_top_employers(
    jobs: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """
    Identify employers with the highest number of postings.
    """

    company_counts = Counter()
    company_names = {}

    for job in jobs:

        company = str(
            job.get("company") or "Unknown"
        ).strip()

        if not company or company.casefold() == "unknown":
            continue

        normalized_name = company.casefold()

        company_counts[normalized_name] += 1
        company_names.setdefault(normalized_name, company)

    return [
        {
            "company_name": company_names[company],
            "job_count": count
        }
        for company, count in company_counts.most_common(10)
    ]


def get_demand_level(total_jobs: int) -> str:
    """
    Classify demand based on retrieved sample size.

    These are project-defined thresholds,
    not industry-wide benchmarks.
    """

    if total_jobs < 10:
        return "Low"

    elif total_jobs < 30:
        return "Moderate"

    elif total_jobs < 100:
        return "High"

    else:
        return "Very High"



def analyze_market(
    jobs: List[Dict[str, Any]],
    role: str,
    location: str,
    experience_level: Optional[str] = None,
    work_mode: Optional[str] = None,
    currency: str = "INR"
) -> Dict[str, Any]:
    """
    Generate market statistics from retrieved job postings.
    """

    total_jobs = len(jobs)

    salary_insights = calculate_salary_insights(jobs, currency)
    top_employers = calculate_top_employers(jobs)
    top_skills = extract_skills(jobs)
    demand_level = get_demand_level(total_jobs)

    data_limitations = []

    if total_jobs < 10:
        data_limitations.append(
            "Very few job postings were found. Results may not "
            "represent the wider job market."
        )

    if salary_insights["salary_disclosed_jobs"] == 0:
        data_limitations.append(
            "No employer-disclosed salary information was available."
        )

    if salary_insights["salary_disclosed_jobs"] < total_jobs:
        data_limitations.append(
            "Salary statistics exclude missing and Adzuna-predicted "
            "salary records. Only employer-disclosed salaries are used."
        )

    if total_jobs > 0 and not top_skills:
        data_limitations.append(
            "No matching skills were identified using the configured "
            "skill keyword list."
        )

    data_limitations.append(
        "Experience level and work mode are collected as user inputs "
        "but are not currently used to filter job postings."
    )

    if total_jobs == 0:
        hiring_outlook = (
            "No job postings were returned by the search. "
            "Try broadening the search."
        )
    else:
        hiring_outlook = (
            f"The search returned {total_jobs} job postings for "
            f"{role} in {location}. The observed sample demand is "
            f"{demand_level}. This result is based only on retrieved "
            "postings and should not be treated as a complete measure "
            "of the overall job market."
        )

    return {
        "role": role,
        "location": location,
        "total_relevant_jobs": total_jobs,
        "demand_level": demand_level,
        "salary_insights": salary_insights,
        "top_employers": top_employers,
        "top_skills": top_skills,
        "hiring_outlook": hiring_outlook,
        "data_limitations": data_limitations
    }
