
import pytest

from analysis import (
    contains_keyword,
    extract_skills,
    calculate_salary_insights,
    calculate_top_employers,
    get_demand_level,
    analyze_market
)


def test_contains_keyword():
    assert contains_keyword("Python and SQL required", "Python")
    assert not contains_keyword("Python developer", "Java")


def test_extract_skills():
    jobs = [
        {
            "title": "Python Developer",
            "description": "Experience with Python and SQL"
        },
        {
            "title": "Data Analyst",
            "description": "SQL and Excel required"
        }
    ]

    skills = extract_skills(jobs)
    skill_names = [item["skill"] for item in skills]

    assert "Python" in skill_names
    assert "SQL" in skill_names
    assert "Excel" in skill_names


def test_extract_skills_empty_jobs():
    assert extract_skills([]) == []


def test_calculate_salary_insights():
    jobs = [
        {
            "salary_min": 300000,
            "salary_max": 500000,
            "salary_is_predicted": False
        },
        {
            "salary_min": 400000,
            "salary_max": 600000,
            "salary_is_predicted": False
        }
    ]

    result = calculate_salary_insights(jobs)

    assert result["minimum_salary"] == 300000
    assert result["maximum_salary"] == 600000
    assert result["salary_disclosed_jobs"] == 2


def test_predicted_salary_is_excluded():
    jobs = [
        {
            "salary_min": 300000,
            "salary_max": 500000,
            "salary_is_predicted": True
        }
    ]

    result = calculate_salary_insights(jobs)

    assert result["salary_disclosed_jobs"] == 0
    assert result["minimum_salary"] is None


def test_invalid_salary_is_excluded():
    jobs = [
        {
            "salary_min": -100,
            "salary_max": 500000,
            "salary_is_predicted": False
        }
    ]

    result = calculate_salary_insights(jobs)

    assert result["salary_disclosed_jobs"] == 0


def test_calculate_top_employers():
    jobs = [
        {"company": "Google"},
        {"company": "Google"},
        {"company": "Microsoft"},
        {"company": "Unknown"}
    ]

    result = calculate_top_employers(jobs)

    assert result[0]["company_name"] == "Google"
    assert result[0]["job_count"] == 2


@pytest.mark.parametrize(
    "count, expected",
    [
        (0, "Low"),
        (9, "Low"),
        (10, "Moderate"),
        (29, "Moderate"),
        (30, "High"),
        (99, "High"),
        (100, "Very High")
    ]
)
def test_get_demand_level(count, expected):
    assert get_demand_level(count) == expected


def test_analyze_market_empty_jobs():
    result = analyze_market(
        [],
        "Data Analyst",
        "Bangalore, India"
    )

    assert result["total_relevant_jobs"] == 0
    assert result["demand_level"] == "Low"
    assert result["salary_insights"]["salary_disclosed_jobs"] == 0
