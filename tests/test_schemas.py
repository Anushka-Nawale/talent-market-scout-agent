
import pytest
from pydantic import ValidationError

from schemas import (
    RequestClarity,
    SkillDemand,
    SalaryInsights
)


def test_request_clarity_valid():
    result = RequestClarity(
        is_clear=True,
        clarification_questions=[]
    )

    assert result.is_clear is True


def test_request_clarity_invalid():
    with pytest.raises(ValidationError):
        RequestClarity(is_clear="invalid")


def test_skill_demand_valid():
    result = SkillDemand(
        skill="Python",
        job_count=10,
        percentage=50
    )

    assert result.skill == "Python"
    assert result.job_count == 10


def test_skill_demand_invalid_percentage():
    with pytest.raises(ValidationError):
        SkillDemand(
            skill="Python",
            job_count=10,
            percentage=150
        )


def test_salary_insights_valid():
    result = SalaryInsights(
        currency="INR",
        minimum_salary=300000,
        median_salary=400000,
        maximum_salary=500000,
        percentile_25=350000,
        percentile_75=450000,
        salary_disclosed_jobs=5,
        salary_disclosure_percentage=50
    )

    assert result.currency == "INR"
    assert result.salary_disclosed_jobs == 5


def test_salary_insights_negative_salary():
    with pytest.raises(ValidationError):
        SalaryInsights(
            currency="INR",
            minimum_salary=-100,
            salary_disclosed_jobs=1,
            salary_disclosure_percentage=50
        )
