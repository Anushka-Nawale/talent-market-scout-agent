
from typing import TypedDict, Optional, List, Dict, Any


class TalentMarketState(TypedDict):

    # 1. User's hiring requirements
    role: str
    location: str
    experience_level: Optional[str]
    work_mode: Optional[str]

    # 2. Clarification information
    is_request_clear: bool
    clarification_questions: List[str]
    clarification_answers: Dict[str, str]

    # 3. Job search information
    search_query: str
    job_postings: List[Dict[str, Any]]
    total_jobs_found: int
    retry_count: int

    # 4. Market analysis
    market_analysis: Dict[str, Any]

    # 5. Final report
    final_json: Dict[str, Any]
    final_markdown: str

    # 6. Workflow status
    error_message: Optional[str]
