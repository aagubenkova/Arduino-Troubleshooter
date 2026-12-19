from diagnostic_rules import RULES
from clarifying_questions import get_clarifying_questions
from analyze_answers import analyze_usb_answers

CATEGORIES = {
    1: "USB Connection Issues",
    2: "Sketch Upload Errors",
    3: "Library and Driver Issues",
    4: "Power Supply Issues",
    5: "Compilation Errors",
    6: "Digital and Analog Pin Issues",
    7: "Sensor and Module Issues",
    8: "Serial Communication Issues",
}

SCENARIOS = [
    {
        "id": "USB_NO_PORT",
        "scenario_id": "USB_NO_PORT",
        "code": "1.1",
        "name": "Arduino Uno R3 is not detected",
        "category_id": 1,
        "category": CATEGORIES[1],
        "mode": "guided",
        "status": "AVAILABLE",
        "rule_id": "USB_NO_PORT",
        "question_set": "USB_NO_PORT",
        "analysis_function": "analyze_usb_answers",
    },
    {
        "id": "WRONG_BOARD_SELECTION",
        "scenario_id": "WRONG_BOARD_SELECTION",
        "code": "2.1",
        "name": "Wrong board selected",
        "category_id": 2,
        "category": CATEGORIES[2],
        "mode": "rule_based",
        "status": "AVAILABLE",
        "rule_id": "WRONG_BOARD_SELECTION",
        "question_set": None,
        "analysis_function": None,
    },
    {
        "id": "UPLOAD_FAILURE",
        "scenario_id": "UPLOAD_FAILURE",
        "code": "2.2",
        "name": "Sketch upload failure",
        "category_id": 2,
        "category": CATEGORIES[2],
        "mode": "rule_based",
        "status": "AVAILABLE",
        "rule_id": "UPLOAD_FAILURE",
        "question_set": None,
        "analysis_function": None,
    },
    {
        "id": "LINUX_PERMISSION",
        "scenario_id": "LINUX_PERMISSION",
        "code": "3.1",
        "name": "Linux serial port permission issue",
        "category_id": 3,
        "category": CATEGORIES[3],
        "mode": "rule_based",
        "status": "AVAILABLE",
        "rule_id": "LINUX_PERMISSION",
        "question_set": None,
        "analysis_function": None,
    },
    {
        "id": "POWER_SUPPLY",
        "scenario_id": "POWER_SUPPLY",
        "code": "4.1",
        "name": "Arduino Uno R3 power problem",
        "category_id": 4,
        "category": CATEGORIES[4],
        "mode": "rule_based",
        "status": "AVAILABLE",
        "rule_id": "POWER_SUPPLY",
        "question_set": None,
        "analysis_function": None,
    },
    {
        "id": "COMPILATION_ERROR",
        "scenario_id": "COMPILATION_ERROR",
        "code": "5.1",
        "name": "Sketch compilation error",
        "category_id": 5,
        "category": CATEGORIES[5],
        "mode": "rule_based",
        "status": "AVAILABLE",
        "rule_id": "COMPILATION_ERROR",
        "question_set": None,
        "analysis_function": None,
    },
    {
        "id": "PIN_ISSUE",
        "scenario_id": "PIN_ISSUE",
        "code": "6.1",
        "name": "Digital or analog pin problem",
        "category_id": 6,
        "category": CATEGORIES[6],
        "mode": "rule_based",
        "status": "AVAILABLE",
        "rule_id": "PIN_ISSUE",
        "question_set": None,
        "analysis_function": None,
    },
    {
        "id": "SENSOR_MODULE_ISSUE",
        "scenario_id": "SENSOR_MODULE_ISSUE",
        "code": "7.1",
        "name": "Sensor or module does not work",
        "category_id": 7,
        "category": CATEGORIES[7],
        "mode": "rule_based",
        "status": "AVAILABLE",
        "rule_id": "SENSOR_MODULE_ISSUE",
        "question_set": None,
        "analysis_function": None,
    },
    {
        "id": "SERIAL_COMMUNICATION_ISSUE",
        "scenario_id": "SERIAL_COMMUNICATION_ISSUE",
        "code": "8.1",
        "name": "Serial communication problem",
        "category_id": 8,
        "category": CATEGORIES[8],
        "mode": "rule_based",
        "status": "AVAILABLE",
        "rule_id": "SERIAL_COMMUNICATION_ISSUE",
        "question_set": None,
        "analysis_function": None,
    },
]

def get_scenario(scenario_id):
    if isinstance(scenario_id, dict):
        return scenario_id
    if scenario_id is None:
        return None
    scenario_id = str(scenario_id).strip()
    for scenario in SCENARIOS:
        if scenario_id in (
            scenario["id"],
            scenario["scenario_id"],
            scenario["code"],
        ):
            return scenario
    return None

def get_supported_scenarios():
    return [
        scenario
        for scenario in SCENARIOS
        if scenario["status"] == "AVAILABLE"
    ]

def get_guided_scenarios():
    return [
        scenario
        for scenario in get_supported_scenarios()
        if scenario["mode"] == "guided"
    ]

def get_rule_based_scenarios():
    return [
        scenario
        for scenario in get_supported_scenarios()
        if scenario["mode"] == "rule_based"
    ]

def get_planned_scenarios():
    return [
        scenario
        for scenario in SCENARIOS
        if scenario["status"] == "PLANNED"
    ]

def get_scenarios_by_category(category):
    result = []
    for scenario in get_supported_scenarios():
        if isinstance(category, int):
            matches = scenario["category_id"] == category
        else:
            category_value = str(category).strip().lower()
            matches = (
                str(scenario["category_id"]) == category_value
                or scenario["category"].lower() == category_value
            )
        if matches:
            result.append(scenario)
    return result

def get_scenario_by_rule(rule_id):
    for scenario in SCENARIOS:
        if scenario["rule_id"] == rule_id:
            return scenario
    return None

def get_rule_for_scenario(scenario):
    scenario = get_scenario(scenario)
    if not scenario:
        return None
    return RULES.get(scenario["rule_id"])

def get_questions_for_scenario(scenario):
    scenario = get_scenario(scenario)
    if not scenario:
        return []
    question_set = scenario.get("question_set")
    if not question_set:
        return []
    return get_clarifying_questions(question_set)

def analyze_scenario_answers(scenario_id, answers):
    scenario = get_scenario(scenario_id)
    if not scenario:
        return None
    if scenario["id"] == "USB_NO_PORT" and scenario["mode"] == "guided":
        return analyze_usb_answers(answers)
    return None

def validate_scenario_rules():
    errors = []
    for scenario in SCENARIOS:
        rule_id = scenario["rule_id"]
        if rule_id not in RULES:
            errors.append(
                f"missing rule '{rule_id}' "
                f"for scenario '{scenario['id']}'."
            )
    return errors

def validate_scenario_categories():
    errors = []
    for scenario in SCENARIOS:
        category_id = scenario["category_id"]
        if category_id not in CATEGORIES:
            errors.append(
                f"invalid category id {category_id} "
                f"for scenario '{scenario['id']}'."
            )
        elif scenario["category"] != CATEGORIES[category_id]:
            errors.append(
                f"category name mismatch for '{scenario['id']}'."
            )
    return errors

def validate_scenario_registry():
    errors = []
    scenario_ids = [scenario["id"] for scenario in SCENARIOS]
    scenario_codes = [scenario["code"] for scenario in SCENARIOS]
    if len(scenario_ids) != len(set(scenario_ids)):
        errors.append("duplicate scenario ids found.")
    if len(scenario_codes) != len(set(scenario_codes)):
        errors.append("duplicate scenario codes found.")
    errors.extend(validate_scenario_rules())
    errors.extend(validate_scenario_categories())
    for scenario in SCENARIOS:
        if scenario["mode"] not in ("guided", "rule_based"):
            errors.append(
                f"invalid mode for '{scenario['id']}': "
                f"{scenario['mode']}"
            )
        if scenario["status"] != "AVAILABLE":
            errors.append(
                f"scenario '{scenario['id']}' is not available."
            )
    return errors

def run_registry_tests():
    errors = validate_scenario_registry()
    if len(CATEGORIES) != 8:
        errors.append("expected exactly 8 diagnostic categories.")
    if len(get_supported_scenarios()) != 9:
        errors.append("expected exactly 9 available scenarios.")
    if len(get_guided_scenarios()) != 1:
        errors.append("expected exactly 1 guided scenario.")
    if len(get_rule_based_scenarios()) != 8:
        errors.append("expected exactly 8 rule-based scenarios.")
    if get_planned_scenarios():
        errors.append("some scenarios are still marked as planned.")
    if errors:
        print("registry tests: failed")
        for error in errors:
            print(f"- {error}")
        return False
    print("diagnostic scenario registry tests: passed")
    print(f"categories: {len(CATEGORIES)}")
    print(f"available scenarios: {len(get_supported_scenarios())}")
    print(f"guided scenarios: {len(get_guided_scenarios())}")
    print(f"rule-based scenarios: {len(get_rule_based_scenarios())}")
    print(f"planned scenarios: {len(get_planned_scenarios())}")
    print("registered categories:")
    for category_id, category_name in CATEGORIES.items():
        scenarios = get_scenarios_by_category(category_id)
        print(f"{category_id}. {category_name}")
        for scenario in scenarios:
            print(
                f"   [{scenario['code']}] "
                f"{scenario['name']} "
                f"({scenario['mode']})"
            )
    return True

if __name__ == "__main__":
    run_registry_tests()