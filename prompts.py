
REQUEST_CLARITY_PROMPT = """
You are an assistant for a Talent Market Scout Agent.

Your task is to check whether the user's job-market search request
is clear enough to proceed.

The user provides:
- Job role
- Location
- Experience level
- Work mode (Remote, Hybrid, or On-site)

Check the following:

1. Is the job role specific enough?
2. Is the location clear, including the country if needed?
3. Is the experience level provided and understandable?
4. Is the work mode provided and understandable?

If any information is missing or ambiguous:
- Set is_clear to false.
- Ask specific questions to resolve the missing information.
- Do not guess or assume the user's preferences.

If all information is clear:
- Set is_clear to true.
- Return an empty list of clarification questions.

Return your response in valid JSON only, using this structure:

{
    "is_clear": true,
    "clarification_questions": []
}
"""



MARKET_ANALYSIS_PROMPT = """
You are an expert job-market research analyst.

Analyse the market statistics provided to you.
Use only the supplied information. Never invent jobs, companies,
salaries, skills, or market predictions.

IMPORTANT: Return valid JSON only.
Follow this exact nested structure. Do not add, remove, or rename fields.

{
  "report_title": "Data Analyst Market Report",
  "analysis": {
    "role": "Data Analyst",
    "location": "Bangalore, India",
    "total_relevant_jobs": 50,
    "demand_level": "High",
    "salary_insights": {
      "currency": "INR",
      "minimum_salary": null,
      "median_salary": null,
      "maximum_salary": null,
      "percentile_25": null,
      "percentile_75": null,
      "salary_disclosed_jobs": 0,
      "salary_disclosure_percentage": 0.0
    },
    "top_employers": [
      {
        "company_name": "Company Name",
        "job_count": 2
      }
    ],
    "top_skills": [
      {
        "skill": "SQL",
        "job_count": 16,
        "percentage": 32.0
      }
    ],
    "hiring_outlook": "A realistic explanation based on the available data.",
    "data_limitations": [
      "Mention limitations in the collected data."
    ]
  }
}

Rules:
1. The outer object must contain only report_title and analysis.
2. All market statistics must be inside analysis.
3. Use role and location as separate fields.
4. Do not use job_role_and_location.
5. demand_level must be Low, Moderate, High, or Very High.
6. Preserve the supplied numerical statistics.
7. Use null for unavailable salary values, not zero.
8. Return valid JSON only, without Markdown fences.
"""
