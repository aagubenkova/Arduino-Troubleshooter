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
    if not isinstance(result, dict):
        raise ValueError("the diagnostic analyzer did not return a dictionary.")

    normalized = {
        "branch_id": result.get("branch_id", "UNKNOWN"),
        "diagnosis": result.get("diagnosis", "no diagnosis information is available."),
        "possible_causes": result.get("possible_causes", []),
        "checks": result.get("checks", []),
        "recommendations": result.get("recommendations", []),
        "follow_up_question": result.get("follow_up_question"),
        "source_urls": result.get("source_urls", result.get("sources", [])),
        "status": result.get("status", "COMPLETED"),
    }

    for field in ("possible_causes", "checks", "recommendations", "source_urls"):
        value = normalized[field]
        if value is None:
            normalized[field] = []
        elif isinstance(value, str):
            normalized[field] = [value]
        elif not isinstance(value, list):
            normalized[field] = [value]

    return normalized

def create_rule_based_result(scenario, rule):
    if not rule:
        return {
            "branch_id": scenario.get("rule_id", "UNKNOWN"),
            "diagnosis": "no diagnostic rule is registered for this scenario.",
            "possible_causes": [],
            "checks": [],
            "recommendations": ["check the scenario registry and diagnostic_rules.py."],
            "follow_up_question": None,
            "source_urls": [],
            "status": "RULE_NOT_FOUND",
        }

    diagnosis = (
        rule.get("diagnosis")
        or rule.get("description")
        or rule.get("title")
        or "a possible issue was identified."
    )

    return validate_diagnostic_result({
        "branch_id": rule.get("rule_id", scenario.get("rule_id", scenario.get("id", "UNKNOWN"))),
        "diagnosis": diagnosis,
        "possible_causes": rule.get("possible_causes", []),
        "checks": rule.get("checks", []),
        "recommendations": rule.get("recommendations", []),
        "follow_up_question": rule.get("follow_up_question"),
        "source_urls": rule.get("source_urls", rule.get("sources", [])),
        "status": "RULE_BASED_GUIDANCE",
    })

def display_list(title, items):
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
    result = validate_diagnostic_result(result)
    print("diagnostic result")
    print("\ndiagnosis:")
    print(result["diagnosis"])
    print("\ndiagnostic branch:")
    print(result["branch_id"])
    display_list("possible causes:", result["possible_causes"])
    display_list("diagnostic checks:", result["checks"])
    display_list("recommended actions:", result["recommendations"])
    if result["follow_up_question"]:
        print("\nsuggested follow-up question:")
        print(result["follow_up_question"])
    if result["source_urls"]:
        print("\nofficial documentation:")
        for source in result["source_urls"]:
            print(f"- {source}")
    print("\nstatus:")
    print(result["status"])

def build_retrieval_query(scenario, rule, answers=None, diagnostic_result=None):
    query_parts = [
        "arduino uno r3 troubleshooting",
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
        query_parts.append(diagnostic_result.get("diagnosis", ""))
        for recommendation in diagnostic_result.get("recommendations", []):
            if isinstance(recommendation, str):
                query_parts.append(recommendation)
    return " ".join(str(part).strip() for part in query_parts if part)

def run_document_retrieval(query, scenario_id):
    try:
        from document_retrieval import DocumentRetriever
        retriever = DocumentRetriever()
        search_method = retriever.search
        parameters = inspect.signature(search_method).parameters
        search_kwargs = {"top_k": TOP_K_DOCUMENTS}
        if "scenario_id" in parameters:
            search_kwargs["scenario_id"] = scenario_id
        results = search_method(query, **search_kwargs)
        if results is None:
            return []
        if isinstance(results, dict):
            results = results.get("results", [])
        return results
    except Exception as error:
        print("\ndocument retrieval warning:")
        print(f"documentation search could not be completed: {error}")
        return []

def display_document_results(results):
    print("documentation retrieval")
    if not results:
        print("no documentation results were returned.")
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
        snippet = item.get("evidence_snippet", item.get("snippet", ""))
        if evidence_score < MIN_EVIDENCE_SCORE:
            continue
        if not snippet or snippet == "no strong diagnostic fragment found.":
            continue
        title = item.get("title", item.get("document_title", "untitled document"))
        source_url = item.get("source_url", item.get("url", ""))
        print(f"\n{displayed + 1}. {title}")
        print(f"evidence score: {evidence_score:.2f}")
        print(f"evidence: {snippet}")
        if source_url:
            print(f"source: {source_url}")
        displayed += 1
    if displayed == 0:
        print("no documentation fragments passed the evidence threshold.")
    print("\ndocuments displayed:", displayed)

def run_guided_diagnostic(scenario):
    questions = get_questions_for_scenario(scenario)
    if not questions:
        raise ValueError(f"no clarifying questions are configured for {scenario['id']}.")
    print("guided diagnostic")
    print("\nplease answer the following questions to help identify the problem.")
    answers = collect_answers(questions)
    if not isinstance(answers, dict):
        raise ValueError("the question collector did not return an answer dictionary.")
    result = analyze_scenario_answers(scenario["id"], answers)
    result = validate_diagnostic_result(result)
    return result, answers

def run_rule_based_diagnostic(scenario):
    rule = get_rule_for_scenario(scenario)
    if not rule:
        raise ValueError(f"no diagnostic rule found for {scenario['id']}.")
    result = create_rule_based_result(scenario, rule)
    return result, {}, rule

def run_diagnostic():
    print("arduino troubleshooter")
    print("arduino uno r3 diagnostic assistant")
    try:
        scenario = select_scenario()
        if not scenario:
            print("\nno scenario was selected.")
            return
        print("\nselected diagnostic scenario:")
        print(f"category: {scenario['category']}")
        print(f"scenario: {scenario['name']}")
        print(f"scenario id: {scenario['id']}")
        print(f"diagnostic mode: {scenario['mode']}")
        rule = get_rule_for_scenario(scenario)
        if scenario["mode"] == "guided":
            diagnostic_result, answers = run_guided_diagnostic(scenario)
        elif scenario["mode"] == "rule_based":
            diagnostic_result, answers, rule = run_rule_based_diagnostic(scenario)
        else:
            raise ValueError(f"unsupported diagnostic mode: {scenario['mode']}")
        display_diagnostic_result(diagnostic_result)
        retrieval_query = build_retrieval_query(
            scenario=scenario,
            rule=rule,
            answers=answers,
            diagnostic_result=diagnostic_result,
        )
        print("\nsearching the arduino documentation...")
        documents = run_document_retrieval(
            query=retrieval_query,
            scenario_id=scenario["id"],
        )
        display_document_results(documents)
        print(f"scenario: {scenario['name']}")
        print(f"diagnostic branch: {diagnostic_result['branch_id']}")
        print(f"diagnostic status: {diagnostic_result['status']}")
        print("\nthe recommendations are based on predefined diagnostic rules and arduino documentation.")
    except KeyboardInterrupt:
        print("\n\ndiagnostic session cancelled by the user.")
    except Exception as error:
        print(f"error: {error}")
        print("\ntechnical details:")
        traceback.print_exc()

if __name__ == "__main__":
    run_diagnostic()