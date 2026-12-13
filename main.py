
import json
from pathlib import Path

from langgraph.types import Command

from graph import build_graph


def get_user_input():
    """Collect job-market search details from the user."""

    print("\n===== TALENT MARKET SCOUT AGENT =====\n")

    role = input("Enter job role: ").strip()
    location = input("Enter location: ").strip()
    experience_level = input(
        "Enter experience level (e.g. Fresher, 2-4 years): "
    ).strip()
    work_mode = input(
        "Enter work mode (Remote/Hybrid/On-site): "
    ).strip()

    return {
        "role": role,
        "location": location,
        "experience_level": experience_level or None,
        "work_mode": work_mode or None
    }


def get_clarification_answers(interrupt_data, current_state):
    """Ask the user for missing or ambiguous information."""

    print("\n===== CLARIFICATION REQUIRED =====")

    for question in interrupt_data.get("questions", []):
        print(f"- {question}")

    print("\nPlease provide or correct the following details.")
    print("Press Enter to keep an existing value.\n")

    answers = {}

    fields = [
        ("role", "Job role"),
        ("location", "Location"),
        ("experience_level", "Experience level"),
        ("work_mode", "Work mode")
    ]

    for field, label in fields:
        current_value = current_state.get(field) or ""

        while True:
            prompt = f"{label}"

            if current_value:
                prompt += f" [{current_value}]"

            prompt += ": "

            value = input(prompt).strip()

            if not value:
                value = current_value

            if value:
                answers[field] = value
                break

            print(f"{label} is required. Please enter a value.")

    return answers


def main():

    # Build the LangGraph application
    app = build_graph()

    # Collect initial user request
    user_input = get_user_input()

    if not user_input["role"] or not user_input["location"]:
        print("\nJob role and location are required.")
        return

    # Initialize all fields in the graph state
    initial_state = {
        **user_input,
        "is_request_clear": False,
        "clarification_questions": [],
        "clarification_answers": {},
        "search_query": "",
        "job_postings": [],
        "total_jobs_found": 0,
        "retry_count": 0,
        "market_analysis": {},
        "final_json": {},
        "final_markdown": "",
        "error_message": None
    }

    # A thread ID is required to resume the same graph execution
    config = {
        "configurable": {
            "thread_id": "talent-market-scout-001"
        }
    }

    try:
        # Start the graph
        result = app.invoke(initial_state, config=config)

        # Handle Human-in-the-Loop interruptions
        while "__interrupt__" in result:

            interrupt_data = result["__interrupt__"][0].value

            answers = get_clarification_answers(
                interrupt_data,
                initial_state
            )

            # Resume the graph using the same thread ID
            result = app.invoke(
                Command(resume=answers),
                config=config
            )

            # Update local state for any further clarification
            initial_state.update(answers)

        # Get final outputs
        final_json = result.get("final_json", {})
        final_markdown = result.get("final_markdown", "")

        if not final_json or not final_markdown:
            raise ValueError("The agent did not generate a final report.")

        # Save reports in the samples folder
        samples_dir = Path(__file__).parent / "samples"
        samples_dir.mkdir(exist_ok=True)

        json_path = samples_dir / "latest_report.json"
        markdown_path = samples_dir / "latest_report.md"

        with open(json_path, "w", encoding="utf-8") as file:
            json.dump(final_json, file, indent=4, ensure_ascii=False)

        with open(markdown_path, "w", encoding="utf-8") as file:
            file.write(final_markdown)

        print("\n===== MARKET REPORT GENERATED =====\n")

        print(final_markdown)

        print("\nReport files saved successfully:")
        print(f"JSON: {json_path}")
        print(f"Markdown: {markdown_path}")

    except Exception as error:
        print(f"\nAn error occurred: {error}")


if __name__ == "__main__":
    main()
