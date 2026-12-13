
import os
import requests

from dotenv import load_dotenv
from typing import List, Dict, Any


# Load environment variables from project .env
load_dotenv(override=True)

ADZUNA_APP_ID = os.getenv("ADZUNA_APP_ID")
ADZUNA_APP_KEY = os.getenv("ADZUNA_APP_KEY")

BASE_URL = "https://api.adzuna.com/v1/api"


def clean_text(value, default=""):
    """Convert values into clean strings safely."""
    if value is None:
        return default

    return str(value).strip() or default


def search_jobs(
    role: str,
    location: str,
    country: str = "in",
    page: int = 1,
    results_per_page: int = 50
) -> List[Dict[str, Any]]:
    """
    Fetch and normalize job postings from the Adzuna API.
    """

    if not ADZUNA_APP_ID or not ADZUNA_APP_KEY:
        raise ValueError(
            "Adzuna API credentials are missing. "
            "Configure ADZUNA_APP_ID and ADZUNA_APP_KEY in .env."
        )

    url = f"{BASE_URL}/jobs/{country}/search/{page}"

    params = {
        "app_id": ADZUNA_APP_ID,
        "app_key": ADZUNA_APP_KEY,
        "what": role,
        "where": location,
        "results_per_page": results_per_page,
        "content-type": "application/json"
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=20
        )

        response.raise_for_status()

        data = response.json()

    except requests.exceptions.Timeout as error:
        raise RuntimeError(
            "Adzuna API request timed out."
        ) from error

    except requests.exceptions.HTTPError as error:

        status_code = response.status_code

        if status_code in (401, 403):
            raise RuntimeError(
                "Adzuna authentication failed. Check your API credentials."
            ) from error

        if status_code == 429:
            raise RuntimeError(
                "Adzuna API rate limit exceeded."
            ) from error

        raise RuntimeError(
            f"Adzuna API returned HTTP {status_code}."
        ) from error

    except requests.exceptions.RequestException as error:
        raise RuntimeError(
            "Unable to connect to Adzuna API."
        ) from error

    except ValueError as error:
        raise RuntimeError(
            "Adzuna returned an invalid JSON response."
        ) from error

    # Validate API response structure
    if not isinstance(data, dict):
        raise RuntimeError("Unexpected Adzuna API response format.")

    results = data.get("results", [])

    if not isinstance(results, list):
        raise RuntimeError("Invalid job results returned by Adzuna.")

    jobs = []

    for job in results:

        if not isinstance(job, dict):
            continue

        company = job.get("company") or {}
        job_location = job.get("location") or {}
        category = job.get("category") or {}

        normalized_job = {
            "id": clean_text(job.get("id")),
            "title": clean_text(job.get("title")),
            "company": clean_text(
                company.get("display_name"),
                "Unknown"
            ),
            "location": clean_text(
                job_location.get("display_name"),
                location
            ),
            "description": clean_text(job.get("description")),
            "salary_min": job.get("salary_min"),
            "salary_max": job.get("salary_max"),
            "salary_is_predicted": job.get("salary_is_predicted"),
            "created": job.get("created"),
            "url": job.get("redirect_url"),
            "category": clean_text(category.get("label")),
            "contract_type": job.get("contract_type"),
            "contract_time": job.get("contract_time")
        }

        jobs.append(normalized_job)

    return remove_duplicates(jobs)


def remove_duplicates(
    jobs: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """
    Remove duplicate postings using job IDs and fallback details.
    """

    unique_jobs = []
    seen_ids = set()
    seen_fallback_keys = set()

    for job in jobs:

        job_id = clean_text(job.get("id"))

        fallback_key = (
            clean_text(job.get("title")).lower(),
            clean_text(job.get("company")).lower(),
            clean_text(job.get("location")).lower()
        )

        if job_id and job_id in seen_ids:
            continue

        if fallback_key != ("", "", "") and fallback_key in seen_fallback_keys:
            continue

        if job_id:
            seen_ids.add(job_id)

        if fallback_key != ("", "", ""):
            seen_fallback_keys.add(fallback_key)

        unique_jobs.append(job)

    return unique_jobs
