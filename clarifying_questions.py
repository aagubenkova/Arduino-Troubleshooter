CLARIFYING_QUESTIONS = {
    "USB_NO_PORT": [
        {
            "id": "operating_system",
            "question": "Which operating system are you using?",
            "options": ["Windows", "macOS", "Linux"]
        },
        {
            "id": "power_led",
            "question": (
                "Is the ON power LED on the Arduino Uno R3 "
                "illuminated when the board is connected via USB?"
            ),
            "options": ["Yes", "No", "I don't know"]
        },
        {
            "id": "port_visibility",
            "question": (
                "Does your computer detect the Arduino Uno R3 "
                "or display an unknown USB device?"
            ),
            "options": [
                "Yes",
                "Unknown USB device",
                "No",
                "I don't know"
            ],
            "instruction_key": "operating_system",
            "instructions_by_answer": {
                "Windows": (
                    "Open Device Manager. Check 'Ports (COM & LPT)' "
                    "and 'Other devices'. Look for Arduino Uno or "
                    "an unknown USB device."
                ),
                "macOS": (
                    "Open System Information and select "
                    "Hardware > USB. Look for Arduino Uno or "
                    "a newly connected USB device."
                ),
                "Linux": (
                    "Check the USB device list using a system "
                    "device manager. You can also inspect available "
                    "serial devices."
                )
            }
        },
        {
            "id": "ide_port",
            "question": (
                "Does Arduino IDE display an available port "
                "for your Arduino Uno R3?"
            ),
            "options": ["Yes", "No", "I don't know"],
            "instructions": (
                "In Arduino IDE 2, open the board selector or "
                "Tools > Port. Check whether a port corresponding "
                "to your Arduino Uno R3 is listed."
            ),
            "condition": {
                "key": "port_visibility",
                "one_of": [
                    "Yes",
                    "Unknown USB device",
                    "I don't know"
                ]
            }
        },
        {
            "id": "port_selected",
            "question": (
                "Have you selected Arduino Uno and its "
                "corresponding port in Arduino IDE?"
            ),
            "options": ["Yes", "No", "I don't know"],
            "instructions": (
                "Check the selected board and port in Arduino IDE. "
                "Make sure the selected port belongs to the "
                "connected Arduino Uno R3."
            ),
            "condition": {
                "all": [
                    {
                        "key": "port_visibility",
                        "equals": "Yes"
                    },
                    {
                        "key": "ide_port",
                        "equals": "Yes"
                    }
                ]
            }
        }
    ]
}



def get_clarifying_questions(rule_id):
    return CLARIFYING_QUESTIONS.get(rule_id, [])


def matches_condition(rule, answers):
    key = rule["key"]
    answer = answers.get(key)

    if "equals" in rule:
        return answer == rule["equals"]

    if "one_of" in rule:
        return answer in rule["one_of"]

    return False


def should_ask_question(question, answers):
    condition = question.get("condition")
    if condition is None:
        return True
    if "all" in condition:
        return all(
            matches_condition(rule, answers)
            for rule in condition["all"]
        )

    if "any" in condition:
        return any(
            matches_condition(rule, answers)
            for rule in condition["any"]
        )

    return matches_condition(condition, answers)


def display_question_instructions(question, answers):
    instructions = question.get("instructions")
    if instructions:
        print("\nInstruction:")
        print(instructions)

    instruction_key = question.get("instruction_key")
    if instruction_key:
        selected_value = answers.get(instruction_key)
        instructions_by_answer = question.get(
            "instructions_by_answer",
            {}
        )

        operating_system_instructions = (
            instructions_by_answer.get(selected_value)
        )

        if operating_system_instructions:
            print("\nWhere to check:")
            print(operating_system_instructions)


def collect_answers(questions):
    answers = {}
    question_number = 0

    for question in questions:
        if not should_ask_question(question, answers):
            continue
        question_number += 1
        print(f"Question {question_number}:")
        print(question["question"])

        display_question_instructions(
            question,
            answers
        )

        options = question["options"]
        for index, option in enumerate(options, start=1):
            print(f"{index}. {option}")
        while True:
            choice = input(
                "Your answer (enter number): "
            ).strip()
            if choice.isdigit():
                choice_number = int(choice)
                if 1 <= choice_number <= len(options):
                    answers[question["id"]] = (
                        options[choice_number - 1]
                    )
                    break

            print(
                "Invalid choice. Please select a valid number."
            )

    return answers


def validate_question_configuration():
    questions = CLARIFYING_QUESTIONS["USB_NO_PORT"]
    available_ids = set()
    errors = []
    for question in questions:
        question_id = question["id"]
        if question_id in available_ids:
            errors.append(
                f"Duplicate question ID: {question_id}"
            )

        condition = question.get("condition", {})
        rules = []
        if "all" in condition:
            rules.extend(condition["all"])
        if "any" in condition:
            rules.extend(condition["any"])
        if "key" in condition:
            rules.append(condition)
        for rule in rules:
            referenced_id = rule["key"]
            if referenced_id not in available_ids:
                errors.append(
                    f"{question_id} references "
                    f"an unavailable earlier answer: {referenced_id}"
                )

        available_ids.add(question_id)
    if errors:
        print("\nQUESTION CONFIGURATION ERRORS")
        for error in errors:
            print("-", error)
        return False

    print("\nQuestion configuration: PASSED")
    print(f"Configured questions: {len(questions)}")
    return True


def run_condition_tests():
    questions = CLARIFYING_QUESTIONS["USB_NO_PORT"]
    lookup = {
        question["id"]: question
        for question in questions
    }

    test_cases = [
        {
            "name": "Computer does not detect the board",
            "answers": {
                "port_visibility": "No"
            },
            "ide_port": False,
            "port_selected": False
        },
        {
            "name": "Computer detects board, IDE has no port",
            "answers": {
                "port_visibility": "Yes",
                "ide_port": "No"
            },
            "ide_port": True,
            "port_selected": False
        },
        {
            "name": "Computer and IDE detect the board",
            "answers": {
                "port_visibility": "Yes",
                "ide_port": "Yes"
            },
            "ide_port": True,
            "port_selected": True
        },
        {
            "name": "Unknown USB device",
            "answers": {
                "port_visibility": "Unknown USB device",
                "ide_port": "Yes"
            },
            "ide_port": True,
            "port_selected": False
        },
        {
            "name": "Computer detection is unknown",
            "answers": {
                "port_visibility": "I don't know",
                "ide_port": "Yes"
            },
            "ide_port": True,
            "port_selected": False
        }
    ]

    all_passed = True
    for test in test_cases:

        ide_result = should_ask_question(
            lookup["ide_port"],
            test["answers"]
        )
        selection_result = should_ask_question(
            lookup["port_selected"],
            test["answers"]
        )

        passed = (
            ide_result == test["ide_port"]
            and selection_result == test["port_selected"]
        )

        print(f"\n{test['name']}")
        print(
            "IDE port question:",
            "ASK" if ide_result else "SKIP"
        )
        print(
            "Port selection question:",
            "ASK" if selection_result else "SKIP"
        )
        print("Result:", "PASSED" if passed else "FAILED")

        if not passed:
            all_passed = False

    return all_passed


if __name__ == "__main__":
    configuration_ok = validate_question_configuration()
    conditions_ok = run_condition_tests()

    print("\nOVERALL RESULT:")

    if configuration_ok and conditions_ok:
        print("ALL TESTS PASSED")
    else:
        print("SOME TESTS FAILED")