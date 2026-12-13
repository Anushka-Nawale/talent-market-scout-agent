
from typing import List, Optional, Literal
from pydantic import BaseModel, Field, ConfigDict


class RequestClarity(BaseModel):
    """Structure for checking whether a user request is clear."""

    model_config = ConfigDict(extra="forbid")

    is_clear: bool
    clarification_questions: List[str] = Field(default_factory=list)


class SkillDemand(BaseModel):
    skill: str
    job_count: int = Field(ge=0)
    percentage: float = Field(ge=0, le=100)


class EmployerDemand(BaseModel):
    company_name: str
    job_count: int = Field(ge=0)


class SalaryInsights(BaseModel):
    currency: str

    minimum_salary: Optional[float] = Field(default=None, ge=0)
    median_salary: Optional[float] = Field(default=None, ge=0)
    maximum_salary: Optional[float] = Field(default=None, ge=0)

    percentile_25: Optional[float] = Field(default=None, ge=0)
    percentile_75: Optional[float] = Field(default=None, ge=0)

    salary_disclosed_jobs: int = Field(ge=0)
    salary_disclosure_percentage: float = Field(ge=0, le=100)


class MarketAnalysis(BaseModel):
    model_config = ConfigDict(extra="forbid")

    role: str
    location: str
    total_relevant_jobs: int = Field(ge=0)

    demand_level: Literal[
        "Low",
        "Moderate",
        "High",
        "Very High"
    ]

    salary_insights: SalaryInsights

    top_employers: List[EmployerDemand] = Field(
        default_factory=list
    )

    top_skills: List[SkillDemand] = Field(
        default_factory=list
    )

    hiring_outlook: str

    data_limitations: List[str] = Field(
        default_factory=list
    )


class MarketReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    report_title: str
    analysis: MarketAnalysis
