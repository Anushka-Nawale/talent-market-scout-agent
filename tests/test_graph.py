
import os
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

# graph.py requires GROQ_API_KEY during import.
# This dummy key is only for unit tests; no API call is made.
os.environ.setdefault("GROQ_API_KEY", "test-key")

import graph


# --------------------------------------------------
# COUNTRY DETECTION TESTS
# --------------------------------------------------

def test_get_country_details_india():
    details, parts = graph.get_country_details(
        "Bangalore, Karnataka, India"
    )

    assert details["code"] == "in"
    assert details["currency"] == "INR"
    assert parts == ["Bangalore", "Karnataka", "India"]


def test_get_country_details_usa():
    details, _ = graph.get_country_details("Texas, USA")

    assert details["code"] == "us"
    assert details["currency"] == "USD"


def test_get_country_details_uk():
    details, _ = graph.get_country_details("London, United Kingdom")

    assert details["code"] == "gb"
    assert details["currency"] == "GBP"


def test_get_country_details_canada():
    details, _ = graph.get_country_details("Toronto, Canada")

    assert details["code"] == "ca"
    assert details["currency"] == "CAD"


def test_get_country_details_australia():
    details, _ = graph.get_country_details("Sydney, Australia")

    assert details["code"] == "au"
    assert details["currency"] == "AUD"


def test_get_country_details_unsupported_country():
    with pytest.raises(ValueError, match="supported country"):
        graph.get_country_details("Berlin, Germany")


def test_get_country_details_empty_location():
    with pytest.raises(ValueError, match="valid location"):
        graph.get_country_details("")


# --------------------------------------------------
# REQUEST CLARITY AND ROUTING TESTS
# --------------------------------------------------

def test_route_after_clarity_true():
    state = {"is_request_clear": True}

    assert graph.route_after_clarity(state) == "search_jobs"


def test_route_after_clarity_false():
    state = {"is_request_clear": False}

    assert graph.route_after_clarity(state) == "clarify_request"


def test_check_request_clear(monkeypatch):
    mock_llm = Mock()

    mock_llm.invoke.return_value = SimpleNamespace(
        is_clear=True,
        clarification_questions=[]
    )

    monkeypatch.setattr(graph, "clarity_llm", mock_llm)

    state = {
        "role": "Data Analyst",
        "location": "Bangalore, India",
        "experience_level": "Fresher",
        "work_mode": "Hybrid"
    }

    result = graph.check_request(state)

    assert result["is_request_clear"] is True
    assert result["clarification_questions"] == []
    mock_llm.invoke.assert_called_once()


def test_check_request_needs_clarification(monkeypatch):
    mock_llm = Mock()

    mock_llm.invoke.return_value = SimpleNamespace(
        is_clear=False,
        clarification_questions=["Please specify work mode."]
    )

    monkeypatch.setattr(graph, "clarity_llm", mock_llm)

    state = {
        "role": "Data Analyst",
        "location": "Bangalore, India",
        "experience_level": "Fresher",
        "work_mode": ""
    }

    result = graph.check_request(state)

    assert result["is_request_clear"] is False
    assert "work mode" in result["clarification_questions"][0].lower()


# --------------------------------------------------
# HUMAN-IN-THE-LOOP TESTS
# --------------------------------------------------

def test_clarify_request_updates_state(monkeypatch):
    answers = {
        "work_mode": "Hybrid",
        "experience_level": "Fresher"
    }

    monkeypatch.setattr(
        graph,
        "interrupt",
        lambda payload: answers
    )

    state = {
        "role": "Data Analyst",
        "location": "Bangalore, India",
        "experience_level": "",
        "work_mode": "",
        "clarification_questions": ["Please specify work mode."],
        "clarification_answers": {}
    }

    result = graph.clarify_request(state)

    assert result["work_mode"] == "Hybrid"
    assert result["experience_level"] == "Fresher"
    assert result["clarification_answers"]["work_mode"] == "Hybrid"


def test_clarify_request_rejects_invalid_answers(monkeypatch):
    monkeypatch.setattr(
        graph,
        "interrupt",
        lambda payload: "Hybrid"
    )

    state = {
        "role": "Data Analyst",
        "location": "Bangalore, India",
        "experience_level": "",
        "work_mode": "",
        "clarification_questions": ["Please specify work mode."],
        "clarification_answers": {}
    }

    with pytest.raises(ValueError, match="dictionary"):
        graph.clarify_request(state)


# --------------------------------------------------
# JOB SEARCH AND RETRY TESTS
# --------------------------------------------------

def test_search_job_postings_success(monkeypatch):
    jobs = [
        {
            "id": str(i),
            "title": "Data Analyst",
            "company": f"Company {i}",
            "location": "Bangalore"
        }
        for i in range(10)
    ]

    mock_search = Mock(return_value=jobs)

    monkeypatch.setattr(graph, "search_jobs", mock_search)

    state = {
        "role": "Data Analyst",
        "location": "Bangalore, Karnataka, India"
    }

    result = graph.search_job_postings(state)

    assert result["total_jobs_found"] == 10
    assert result["retry_count"] == 0
    assert result["search_query"] == (
        "Data Analyst in Bangalore, Karnataka, India"
    )

    mock_search.assert_called_once()


def test_search_job_postings_retries(monkeypatch):
    # First search returns 2 unique jobs.
    first_batch = [
        {
            "id": str(i),
            "title": "Data Analyst",
            "company": f"Company {i}",
            "location": "Bangalore"
        }
        for i in range(2)
    ]

    # First retry returns 3 additional unique jobs.
    second_batch = [
        {
            "id": str(i),
            "title": "Data Analyst",
            "company": f"Company {i}",
            "location": "Bangalore"
        }
        for i in range(2, 5)
    ]

    # Second retry returns 5 additional unique jobs.
    third_batch = [
        {
            "id": str(i),
            "title": "Data Analyst",
            "company": f"Company {i}",
            "location": "Bangalore"
        }
        for i in range(5, 10)
    ]

    mock_search = Mock(
        side_effect=[
            first_batch,
            second_batch,
            third_batch
        ]
    )

    monkeypatch.setattr(graph, "search_jobs", mock_search)

    state = {
        "role": "Data Analyst",
        "location": "Bangalore, Karnataka, India"
    }

    result = graph.search_job_postings(state)

    assert result["total_jobs_found"] == 10
    assert result["retry_count"] == 2
    assert len(result["job_postings"]) == 10
    assert mock_search.call_count == 3


def test_search_job_postings_no_duplicate_jobs(monkeypatch):
    first_batch = [
        {"id": "1", "title": "Data Analyst"}
    ]

    second_batch = [
        {"id": "1", "title": "Data Analyst"},
        {"id": "2", "title": "Python Developer"}
    ]

    mock_search = Mock(
        side_effect=[
            first_batch,
            second_batch,
            []
        ]
    )

    monkeypatch.setattr(graph, "search_jobs", mock_search)

    state = {
        "role": "Data Analyst",
        "location": "Bangalore, Karnataka, India"
    }

    result = graph.search_job_postings(state)

    job_ids = [
        job["id"] for job in result["job_postings"]
    ]

    assert len(job_ids) == len(set(job_ids))
    assert result["total_jobs_found"] == 2


def test_search_job_postings_unsupported_country(monkeypatch):
    mock_search = Mock()

    monkeypatch.setattr(graph, "search_jobs", mock_search)

    state = {
        "role": "Data Analyst",
        "location": "Berlin, Germany"
    }

    with pytest.raises(ValueError, match="supported country"):
        graph.search_job_postings(state)

    mock_search.assert_not_called()


# --------------------------------------------------
# MARKET ANALYSIS NODE TEST
# --------------------------------------------------

def test_analyse_market(monkeypatch):
    expected_analysis = {
        "role": "Data Analyst",
        "location": "Bangalore, India",
        "total_relevant_jobs": 10
    }

    mock_analyze = Mock(return_value=expected_analysis)

    monkeypatch.setattr(
        graph,
        "analyze_market",
        mock_analyze
    )

    state = {
        "role": "Data Analyst",
        "location": "Bangalore, India",
        "experience_level": "Fresher",
        "work_mode": "Hybrid",
        "job_postings": [{"id": "1"}]
    }

    result = graph.analyse_market(state)

    assert result["market_analysis"] == expected_analysis

    mock_analyze.assert_called_once_with(
        jobs=state["job_postings"],
        role="Data Analyst",
        location="Bangalore, India",
        experience_level="Fresher",
        work_mode="Hybrid",
        currency="INR"
    )


# --------------------------------------------------
# REPORT GENERATION TEST
# --------------------------------------------------

def test_generate_report():
    state = {
        "role": "Data Analyst",
        "location": "Bangalore, India",
        "retry_count": 0,
        "market_analysis": {
            "role": "Data Analyst",
            "location": "Bangalore, India",
            "total_relevant_jobs": 10,
            "demand_level": "Moderate",
            "salary_insights": {
                "currency": "INR",
                "minimum_salary": None,
                "median_salary": None,
                "maximum_salary": None,
                "percentile_25": None,
                "percentile_75": None,
                "salary_disclosed_jobs": 0,
                "salary_disclosure_percentage": 0
            },
            "top_employers": [],
            "top_skills": [],
            "hiring_outlook": "",
            "data_limitations": []
        }
    }

    result = graph.generate_report(state)

    assert "final_json" in result
    assert "final_markdown" in result

    assert result["final_json"]["report_title"] == (
        "Data Analyst Market Report - Bangalore, India"
    )

    assert "Job Market Overview" in result["final_markdown"]
    assert "Hiring Outlook" in result["final_markdown"]
    assert "Not disclosed" in result["final_markdown"]


# --------------------------------------------------
# GRAPH COMPILATION TEST
# --------------------------------------------------

def test_build_graph():
    app = graph.build_graph()

    assert app is not None
    assert callable(app.invoke)
    assert callable(app.stream)
