import inspect
import traceback
from diagnostic_menu import select_scenario
from diagnostic_scenarios import (
    get_rule_for_scenario,
    get_questions_for_scenario,
    analyze_scenario_answers,
)
from clarifying_questions import collect_answers

TOP_K_DOCUMENTS = 5
MIN_EVIDENCE_SCORE = 0.35

def validate_diagnostic_result(result):
    """Validate and normalize the diagnostic result structure."""
    if not isinstance(result, dict):
        raise ValueError(
            "The diagnostic analyzer did not return a dictionary."
        )

    normalized = {
        "branch_id": result.get("branch_id", "UNKNOWN"),
        "diagnosis": result.get(
            "diagnosis",
            "No diagnosis information is available."
        ),
        "possible_causes": result.get("possible_causes", []),
        "checks": result.get("checks", []),
        "recommendations": result.get("recommendations", []),
        "follow_up_question": result.get("follow_up_question"),
        "source_urls": result.get(
            "source_urls",
            result.get("sources", [])
        ),
        "status": result.get("status", "COMPLETED"),
    }
    for field in (
        "possible_causes",
        "checks",
        "recommendations",
        "source_urls",
    ):
        value = normalized[field]

        if value is None:
            normalized[field] = []
        elif isinstance(value, str):
            normalized[field] = [value]
        elif not isinstance(value, list):
            normalized[field] = [value]
    return normalized

def create_rule_based_result(scenario, rule):
    """Convert a diagnostic rule into a standard result."""
    if not rule:
        return {
            "branch_id": scenario.get("rule_id", "UNKNOWN"),
            "diagnosis": (
                "No diagnostic rule is registered for this scenario."
            ),
            "possible_causes": [],
            "checks": [],
            "recommendations": [
                "Check the scenario registry and diagnostic_rules.py."
            ],
            "follow_up_question": None,
            "source_urls": [],
            "status": "RULE_NOT_FOUND",
        }
        
    diagnosis = (
        rule.get("diagnosis")
        or rule.get("description")
        or rule.get("title")
        or "A possible issue was identified."
    )

    return validate_diagnostic_result({
        "branch_id": rule.get(
            "rule_id",
            scenario.get("rule_id", scenario.get("id", "UNKNOWN"))
        ),
        "diagnosis": diagnosis,
        "possible_causes": rule.get("possible_causes", []),
        "checks": rule.get("checks", []),
        "recommendations": rule.get("recommendations", []),
        "follow_up_question": rule.get("follow_up_question"),
        "source_urls": rule.get(
            "source_urls",
            rule.get("sources", [])
        ),
        "status": "RULE_BASED_GUIDANCE",
    })


def display_list(title, items):
    """Display a numbered list."""
    if not items:
        return
    print(f"\n{title}")

    for index, item in enumerate(items, start=1):
        if isinstance(item, dict):
            item = (
                item.get("text")
                or item.get("recommendation")
                or item.get("description")
                or str(item)
            )
        print(f"{index}. {item}")


def display_diagnostic_result(result):
    """Display the complete diagnostic result."""
    result = validate_diagnostic_result(result)
    print("DIAGNOSTIC RESULT")
    print("\nDiagnosis:")
    print(result["diagnosis"])
    print("\nDiagnostic branch:")
    print(result["branch_id"])

    display_list(
        "Possible causes:",
        result["possible_causes"]
    )

    display_list(
        "Diagnostic checks:",
        result["checks"]
    )

    display_list(
        "Recommended actions:",
        result["recommendations"]
    )

    if result["follow_up_question"]:
        print("\nSuggested follow-up question:")
        print(result["follow_up_question"])

    if result["source_urls"]:
        print("\nOfficial documentation:")

        for source in result["source_urls"]:
            print(f"- {source}")

    print("\nStatus:")
    print(result["status"])


def build_retrieval_query(
    scenario,
    rule,
    answers=None,
    diagnostic_result=None
):
    """Build a retrieval query using the selected scenario and findings."""
    query_parts = [
        "Arduino Uno R3 troubleshooting",
        scenario.get("name", ""),
        scenario.get("category", ""),
    ]

    if rule:
        query_parts.append(rule.get("title", ""))
        query_parts.extend(rule.get("query_terms", []))

    if answers and isinstance(answers, dict):
        for key, value in answers.items():
            if value is not None:
                query_parts.append(f"{key} {value}")

    if diagnostic_result:
        query_parts.append(
            diagnostic_result.get("diagnosis", "")
        )

        for recommendation in diagnostic_result.get(
            "recommendations", []
        ):
            if isinstance(recommendation, str):
                query_parts.append(recommendation)

    return " ".join(
        str(part).strip()
        for part in query_parts
        if part
    )

def run_document_retrieval(query, scenario_id):
    """Search the documentation dataset without interrupting diagnosis."""
    try:
        from document_retrieval import DocumentRetriever

        retriever = DocumentRetriever()
        search_method = retriever.search
        parameters = inspect.signature(search_method).parameters
        search_kwargs = {
            "top_k": TOP_K_DOCUMENTS
        }

        if "scenario_id" in parameters:
            search_kwargs["scenario_id"] = scenario_id
        results = search_method(query, **search_kwargs)

        if results is None:
            return []
        if isinstance(results, dict):
            results = results.get("results", [])
        return results

    except Exception as error:
        print("\nDocument retrieval warning:")
        print(f"Documentation search could not be completed: {error}")
        return []


def display_document_results(results):
    """Display relevant documentation search results."""
    print("DOCUMENTATION RETRIEVAL")

    if not results:
        print("No documentation results were returned.")
        return

    displayed = 0

    for item in results:
        if not isinstance(item, dict):
            continue
        evidence_score = item.get("evidence_score", 0)

        try:
            evidence_score = float(evidence_score)
        except (TypeError, ValueError):
            evidence_score = 0

        snippet = item.get(
            "evidence_snippet",
            item.get("snippet", "")
        )

        if evidence_score < MIN_EVIDENCE_SCORE:
            continue

        if not snippet or snippet == "No strong diagnostic fragment found.":
            continue

        title = item.get(
            "title",
            item.get("document_title", "Untitled document")
        )

        source_url = item.get(
            "source_url",
            item.get("url", "")
        )

        print(f"\n{displayed + 1}. {title}")
        print(f"Evidence score: {evidence_score:.2f}")
        print(f"Evidence: {snippet}")

        if source_url:
            print(f"Source: {source_url}")

        displayed += 1

    if displayed == 0:
        print(
            "No documentation fragments passed the evidence threshold."
        )

    print("\nDocuments displayed:", displayed)

def run_guided_diagnostic(scenario):
    """Collect answers and execute the guided diagnostic analyzer."""
    questions = get_questions_for_scenario(scenario)

    if not questions:
        raise ValueError(
            f"No clarifying questions are configured for "
            f"{scenario['id']}."
        )

    print("GUIDED DIAGNOSTIC")


    print(
        "\nPlease answer the following questions "
        "to help identify the problem."
    )

    answers = collect_answers(questions)

    if not isinstance(answers, dict):
        raise ValueError(
            "The question collector did not return an answer dictionary."
        )
    result = analyze_scenario_answers(
        scenario["id"],
        answers
    )

    result = validate_diagnostic_result(result)
    return result, answers


def run_rule_based_diagnostic(scenario):
    """Execute a rule-based diagnostic scenario."""
    rule = get_rule_for_scenario(scenario)

    if not rule:
        raise ValueError(
            f"No diagnostic rule found for {scenario['id']}."
        )

    result = create_rule_based_result(scenario, rule)
    return result, {}, rule

def run_diagnostic():
    """Run the Arduino Troubleshooter application."""

    print("ARDUINO TROUBLESHOOTER")
    print("Arduino Uno R3 Diagnostic Assistant")

    try:
        scenario = select_scenario()
        if not scenario:
            print("\nNo scenario was selected.")
            return

        print("\nSelected diagnostic scenario:")
        print(f"Category: {scenario['category']}")
        print(f"Scenario: {scenario['name']}")
        print(f"Scenario ID: {scenario['id']}")
        print(f"Diagnostic mode: {scenario['mode']}")

        rule = get_rule_for_scenario(scenario)
        if scenario["mode"] == "guided":

            diagnostic_result, answers = run_guided_diagnostic(
                scenario
            )

        elif scenario["mode"] == "rule_based":

            diagnostic_result, answers, rule = (
                run_rule_based_diagnostic(scenario)
            )

        else:
            raise ValueError(
                f"Unsupported diagnostic mode: {scenario['mode']}"
            )
        display_diagnostic_result(diagnostic_result)
        retrieval_query = build_retrieval_query(
            scenario=scenario,
            rule=rule,
            answers=answers,
            diagnostic_result=diagnostic_result,
        )
        print("\nSearching the Arduino documentation...")

        documents = run_document_retrieval(
            query=retrieval_query,
            scenario_id=scenario["id"],
        )

        display_document_results(documents)
        print("DIAGNOSTIC SESSION COMPLETED")
        print(f"Scenario: {scenario['name']}")
        print(f"Diagnostic branch: {diagnostic_result['branch_id']}")
        print(f"Diagnostic status: {diagnostic_result['status']}")
        print(
            "\nThe recommendations are based on predefined "
            "diagnostic rules and Arduino documentation."
        )

    except KeyboardInterrupt:
        print("\n\nDiagnostic session cancelled by the user.")

    except Exception as error:
        print("DIAGNOSTIC WORKFLOW ERROR")
        print(f"Error: {error}")
        print("\nTechnical details:")
        traceback.print_exc()

if __name__ == "__main__":
    run_diagnostic()