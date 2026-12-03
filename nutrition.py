# Foods and meal records
import csv
import os
from datetime import date

FOODS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          "foods.csv")
NUTRIENTS = ["calories", "protein", "carbs"]


# Read the ready foods from the CSV file
def load_foods(file_name=FOODS_FILE):
    foods = []
    try:
        with open(file_name, "r", encoding="utf-8-sig", newline="") as file:
            for row in csv.DictReader(file):
                try:
                    for key in NUTRIENTS:
                        row[key] = float(row[key])
                    foods.append(row)
                except (ValueError, KeyError, TypeError):
                    print("Skipped a wrong row in foods.csv")
    except (OSError, UnicodeDecodeError):
        print("Could not read foods.csv")
    return foods


# Make Arabic spelling differences match each other
def simplify(text):
    for old, new in [("أ", "ا"), ("إ", "ا"), ("آ", "ا"),
                     ("ة", "ه"), ("ى", "ي")]:
        text = text.replace(old, new)
    return text.strip().lower()


# Foods whose name contains the searched word
def search_foods(foods, word):
    return [f for f in foods if simplify(word) in simplify(f["name"])]


# Create a food typed by the user
def new_food(name, calories, protein, carbs):
    if min(calories, protein, carbs) < 0:
        raise ValueError("Values cannot be negative")
    return {"name": name, "serving": "1 serving", "calories": calories,
            "protein": protein, "carbs": carbs}


# Record an eaten food; servings multiplies its values
def add_meal(meals, food, servings, day=None):
    if servings <= 0:
        raise ValueError("Servings must be positive")
    record = {"date": day or date.today().isoformat(), "name": food["name"]}
    for key in NUTRIENTS:
        record[key] = round(food[key] * servings, 1)
    meals.append(record)
    return record


# All meals of one day
def meals_on(meals, day):
    return [m for m in meals if m["date"] == day]


# Total calories, protein and carbs of one day
def total_eaten(meals, day):
    return {key: round(sum(m[key] for m in meals_on(meals, day)), 1)
            for key in NUTRIENTS}


# Delete a meal by its number in that day's list (starts at 1)
def delete_meal(meals, day, number):
    day_list = meals_on(meals, day)
    if not 1 <= number <= len(day_list):
        raise ValueError("Wrong number")
    record = day_list[number - 1]
    meals.remove(record)
    return record
