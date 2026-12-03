# Daily Fitness & Calorie Planner - main menu
import webbrowser
from datetime import date

from energy import (calculate_bmr, calculate_daily_energy, calculate_target,
                    calculate_protein, calculate_carbs)
from nutrition import (load_foods, search_foods, new_food, add_meal,
                       meals_on, delete_meal)
from profile_user import create_profile, show_profile
from reports import (daily_report, weekly_report, report_to_text,
                     week_to_text, whatsapp_link)
from storage import load_data, save_data
from validation import ask_number, ask_choice, ask_text, ask_phone
from workouts import (EXERCISES, get_exercises, add_exercise, log_workout,
                      workouts_on, delete_workout)


# Calculate all energy values for the user
def get_energy(user):
    bmr = calculate_bmr(user["weight"], user["height"],
                        user["age"], user["gender"])
    daily = calculate_daily_energy(bmr, user["activity"])
    target = calculate_target(daily, user["goal"])
    protein = calculate_protein(user["weight"])
    return {"bmr": bmr, "daily": daily, "calories": target,
            "protein": protein, "carbs": calculate_carbs(target, protein)}


# Ask for a whole number between 0 and high
def ask_index(message, high):
    while True:
        number = ask_number(message, 0, high)
        if number.is_integer():
            return int(number)
        print("Enter a whole number")


# Option 1
def show_energy(user):
    show_profile(user)
    values = get_energy(user)
    print("-" * 30)
    print(f"BMR: {values['bmr']} cal")
    print(f"Daily energy: {values['daily']} cal")
    print(f"Protein: {values['protein']} g")
    print(f"Carbs: {values['carbs']} g")
    print(f"Final target: {values['calories']} cal")
    print("Note: these values are estimates, not medical advice.")


# Option 3
def show_workouts(data):
    muscle = ask_choice("Muscle", list(EXERCISES))
    exercises = get_exercises(muscle, data["exercises"])
    for number, name in enumerate(exercises, 1):
        print(f"{number}. {name}")
    number = ask_index("Exercise number you did (0 to go back): ",
                       len(exercises))
    if number == 0:
        return
    minutes = ask_number("Minutes: ", 1, 600)
    record = log_workout(data["workouts"], exercises[number - 1], minutes,
                         data["user"]["weight"])
    save_data(data)
    print(f"Saved. Burned about {record['calories']} cal")


# Option 4
def new_workout(data):
    muscle = ask_choice("Muscle", list(EXERCISES))
    name = ask_text("Enter the name of workout: ")
    if add_exercise(data["exercises"], muscle, name):
        save_data(data)
        print("Workout added")
    else:
        print("This workout already exists")


# Search the foods by name, or show all of them
def find_foods(foods):
    while True:
        word = ask_text("Search food name (all = show all, 0 = back): ")
        if word == "0":
            return []
        if word.lower() == "all":
            return foods
        found = search_foods(foods, word)
        if found:
            return found
        print("No food found")


# Option 5: search or show foods and record what was eaten
def show_foods(data):
    foods = find_foods(load_foods() + data["foods"])
    if not foods:
        return
    for number, food in enumerate(foods, 1):
        print(f"{number}. {food['name']} ({food['serving']}) | "
              f"Cal: {food['calories']} | Protein: {food['protein']} | "
              f"Carbs: {food['carbs']}")
    number = ask_index("Food number you ate (0 to go back): ", len(foods))
    if number == 0:
        return
    food = foods[number - 1]
    print("Selected:", food["name"])
    if food["serving"].startswith("100 "):
        amount = ask_number("Amount in grams or ml: ", 1, 3000) / 100
    else:
        print("One serving =", food["serving"])
        amount = ask_number("How many servings: ", 0.25, 30)
    record = add_meal(data["meals"], food, amount)
    save_data(data)
    print(f"Added: {record['calories']} cal | {record['protein']} g protein"
          f" | {record['carbs']} g carbs")


# Option 6
def add_new_food(data):
    name = ask_text("Food name: ")
    calories = ask_number("Total calories: ", 0, 5000)
    protein = ask_number("Total protein (g): ", 0, 500)
    carbs = ask_number("Total carbs (g): ", 0, 1000)
    data["foods"].append(new_food(name, calories, protein, carbs))
    save_data(data)
    print("Food added. Choose it from option 5 when you eat it.")


# Print today's meals with numbers
def show_meals(meals):
    today = meals_on(meals, date.today().isoformat())
    if not today:
        print("No meals today")
    for number, m in enumerate(today, 1):
        print(f"{number}. {m['name']} | {m['calories']} cal | "
              f"{m['protein']} g protein | {m['carbs']} g carbs")
    return len(today)


# Print today's workouts with numbers
def show_done(workouts):
    today = workouts_on(workouts, date.today().isoformat())
    if not today:
        print("No workouts today")
    for number, w in enumerate(today, 1):
        print(f"{number}. {w['name']} | {w['minutes']} min | "
              f"{w['calories']} cal")
    return len(today)


# Offer to send a text on WhatsApp (opens WhatsApp with the text ready)
def offer_whatsapp(text):
    if ask_choice("Send this report on WhatsApp?", ["yes", "no"]) == "no":
        return
    link = whatsapp_link(ask_phone("Phone number with country code: "), text)
    try:
        webbrowser.open(link)
    except webbrowser.Error:
        print("Could not open the browser")
    print("If WhatsApp did not open, copy this link into your browser:")
    print(link)


# Option 7
def show_report(data):
    report = daily_report(data, get_energy(data["user"]))
    print("\nDate:", report["date"])
    print("Meals:")
    show_meals(data["meals"])
    print("Workouts:")
    show_done(data["workouts"])
    for title, key in [("Eaten", "eaten"), ("Remaining", "remaining")]:
        values = report[key]
        print(f"{title}: {values['calories']} cal | "
              f"{values['protein']} g protein | {values['carbs']} g carbs")
    print(f"Burned in workouts: {report['burned']} cal")
    if min(report["remaining"].values()) < 0:
        print("A negative number means you passed the target")
    offer_whatsapp(report_to_text(report))


# Option 8
def remove_record(data):
    kind = ask_choice("Delete", ["meal", "workout"])
    if kind == "meal":
        records, show, delete = data["meals"], show_meals, delete_meal
    else:
        records, show, delete = data["workouts"], show_done, delete_workout
    count = show(records)
    if count == 0:
        return
    number = ask_index("Number to delete (0 to cancel): ", count)
    if number:
        delete(records, date.today().isoformat(), number)
        save_data(data)
        print("Deleted")


# Option 9
def show_week(data):
    reports = weekly_report(data, get_energy(data["user"]))
    for report in reports:
        eaten = report["eaten"]
        print(f"{report['date']} | eaten: {eaten['calories']} cal | "
              f"protein: {eaten['protein']} g | carbs: {eaten['carbs']} g | "
              f"burned: {report['burned']} cal")
    offer_whatsapp(week_to_text(reports))


# Create or replace the profile
def edit_profile(data):
    data["user"] = create_profile()
    save_data(data)


def main():
    data = load_data()
    if data["user"] is None:
        print("Welcome! Create your profile first.")
        edit_profile(data)

    while True:
        print("\n=== Fitness Planner ===")
        print("1. Show profile and energy")
        print("2. Edit profile")
        print("3. Show workouts")
        print("4. Add workout")
        print("5. Show food calories")
        print("6. Add new food")
        print("7. Today's report")
        print("8. Delete a record")
        print("9. Weekly report")
        print("0. Exit")
        choice = ask_choice("Choose", [str(n) for n in range(10)])

        if choice == "1":
            show_energy(data["user"])
        elif choice == "2":
            edit_profile(data)
        elif choice == "3":
            show_workouts(data)
        elif choice == "4":
            new_workout(data)
        elif choice == "5":
            show_foods(data)
        elif choice == "6":
            add_new_food(data)
        elif choice == "7":
            show_report(data)
        elif choice == "8":
            remove_record(data)
        elif choice == "9":
            show_week(data)
        else:
            print("Goodbye!")
            break


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram closed")
    except KeyError:
        print("The data file is missing information. Delete data.json and try again.")
