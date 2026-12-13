
import pytest
import requests
from unittest.mock import Mock

import tools


def test_clean_text():
    assert tools.clean_text("  Python  ") == "Python"
    assert tools.clean_text(None) == ""
    assert tools.clean_text("", "Unknown") == "Unknown"


def test_remove_duplicates_by_id():
    jobs = [
        {"id": "101", "title": "Developer"},
        {"id": "101", "title": "Developer"}
    ]

    result = tools.remove_duplicates(jobs)

    assert len(result) == 1


def test_remove_duplicates_by_job_details():
    jobs = [
        {
            "id": "",
            "title": "Data Analyst",
            "company": "Google",
            "location": "Bangalore"
        },
        {
            "id": "",
            "title": "Data Analyst",
            "company": "Google",
            "location": "Bangalore"
        }
    ]

    result = tools.remove_duplicates(jobs)

    assert len(result) == 1


def test_search_jobs_missing_credentials(monkeypatch):
    monkeypatch.setattr(tools, "ADZUNA_APP_ID", None)
    monkeypatch.setattr(tools, "ADZUNA_APP_KEY", None)

    with pytest.raises(ValueError, match="credentials are missing"):
        tools.search_jobs("Data Analyst", "Bangalore")


def test_search_jobs_success(monkeypatch):
    monkeypatch.setattr(tools, "ADZUNA_APP_ID", "test_id")
    monkeypatch.setattr(tools, "ADZUNA_APP_KEY", "test_key")

    mock_response = Mock()
    mock_response.json.return_value = {
        "results": [
            {
                "id": "123",
                "title": "Python Developer",
                "company": {"display_name": "Google"},
                "location": {"display_name": "Bangalore"},
                "description": "Python and SQL",
                "salary_min": 300000,
                "salary_max": 500000,
                "salary_is_predicted": False,
                "redirect_url": "https://example.com/job",
                "category": {"label": "IT"}
            }
        ]
    }

    mock_response.raise_for_status.return_value = None

    monkeypatch.setattr(
        tools.requests,
        "get",
        lambda *args, **kwargs: mock_response
    )

    result = tools.search_jobs("Python Developer", "Bangalore")

    assert len(result) == 1
    assert result[0]["title"] == "Python Developer"
    assert result[0]["company"] == "Google"


def test_search_jobs_timeout(monkeypatch):
    monkeypatch.setattr(tools, "ADZUNA_APP_ID", "test_id")
    monkeypatch.setattr(tools, "ADZUNA_APP_KEY", "test_key")

    def raise_timeout(*args, **kwargs):
        raise requests.exceptions.Timeout()

    monkeypatch.setattr(tools.requests, "get", raise_timeout)

    with pytest.raises(RuntimeError, match="timed out"):
        tools.search_jobs("Developer", "Bangalore")
