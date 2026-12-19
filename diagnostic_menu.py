from diagnostic_scenarios import (
    CATEGORIES,
    get_scenario,
    get_scenarios_by_category
)
def display_menu():
    print("ARDUINO TROUBLESHOOTER")
    print("Arduino Uno R3 Diagnostic Assistant")

    print("\nSelect a diagnostic category:\n")

    for category_id, category_name in CATEGORIES.items():
        scenarios = get_scenarios_by_category(category_id)

        print(f"{category_id}. {category_name}")
        print(f"   Available scenarios: {len(scenarios)}")

    print("\nYou can also enter a scenario code directly, for example: 2.1")



def select_scenario():
    while True:
        display_menu()

        choice = input(
            "\nSelect a category (1-8) or scenario code: "
        ).strip()

        direct_scenario = get_scenario(choice)
        if direct_scenario:
            return direct_scenario
        try:
            category_id = int(choice)
        except ValueError:
            print("Invalid input. Enter a category number from 1 to 8.")
            continue

        if category_id not in CATEGORIES:
            print("Invalid category. Please select a number from 1 to 8.")
            continue
        scenarios = get_scenarios_by_category(category_id)
        if not scenarios:
            print("No scenarios are registered in this category.")
            continue
        if len(scenarios) == 1:
            return scenarios[0]
        print(f"\n{CATEGORIES[category_id]}")
  

        for index, scenario in enumerate(scenarios, start=1):
            print(
                f"{index}. [{scenario['code']}] "
                f"{scenario['name']}"
            )

        scenario_choice = input(
            "\nSelect a scenario number or enter its code: "
        ).strip()
        selected = get_scenario(scenario_choice)
        if selected and selected["category_id"] == category_id:
            return selected

        try:
            selected_index = int(scenario_choice) - 1
            if 0 <= selected_index < len(scenarios):
                return scenarios[selected_index]
        except ValueError:
            pass
        print("Invalid scenario selection. Please try again.")


if __name__ == "__main__":
    selected = select_scenario()
    print("\nSelected scenario:")
    print(selected["name"])
    print("Mode:", selected["mode"])