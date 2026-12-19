from diagnostic_scenarios import (
    CATEGORIES,
    get_scenario,
    get_scenarios_by_category,
)

def display_menu():
    print("arduino troubleshooter")
    print("arduino uno r3 diagnostic assistant")
    print("\nselect a diagnostic category:\n")
    for category_id, category_name in CATEGORIES.items():
        scenarios = get_scenarios_by_category(category_id)
        print(f"{category_id}. {category_name}")
        print(f"   available scenarios: {len(scenarios)}")
    print("\nyou can also enter a scenario code directly, for example: 2.1")

def select_scenario():
    while True:
        display_menu()
        choice = input("\nselect a category (1-8) or scenario code: ").strip()
        direct_scenario = get_scenario(choice)
        if direct_scenario:
            return direct_scenario
        try:
            category_id = int(choice)
        except ValueError:
            print("invalid input. enter a category number from 1 to 8.")
            continue
        if category_id not in CATEGORIES:
            print("invalid category. please select a number from 1 to 8.")
            continue
        scenarios = get_scenarios_by_category(category_id)
        if not scenarios:
            print("no scenarios are registered in this category.")
            continue
        if len(scenarios) == 1:
            return scenarios[0]
        print(f"\n{CATEGORIES[category_id]}")
        for index, scenario in enumerate(scenarios, start=1):
            print(f"{index}. [{scenario['code']}] {scenario['name']}")
        scenario_choice = input("\nselect a scenario number or enter its code: ").strip()
        selected = get_scenario(scenario_choice)
        if selected and selected["category_id"] == category_id:
            return selected
        try:
            selected_index = int(scenario_choice) - 1
            if 0 <= selected_index < len(scenarios):
                return scenarios[selected_index]
        except ValueError:
            pass
        print("invalid scenario selection. please try again.")

if __name__ == "__main__":
    selected = select_scenario()
    print("\nselected scenario:")
    print(selected["name"])
    print("mode:", selected["mode"])