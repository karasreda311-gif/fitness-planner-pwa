# Saving and loading data in a JSON file
import json
import os
import sys

# In the browser (stlite) only /mnt is saved between visits (IndexedDB)
if sys.platform == "emscripten" and os.path.isdir("/mnt"):
    FOLDER = "/mnt"
else:
    FOLDER = os.path.dirname(os.path.abspath(__file__))
FILE_NAME = os.path.join(FOLDER, "data.json")


# Empty data used the first time the program runs
def empty_data():
    return {"user": None, "meals": [], "workouts": [],
            "foods": [], "exercises": []}


# Read the data from the file
def load_data(file_name=FILE_NAME):
    try:
        with open(file_name, "r", encoding="utf-8") as file:
            data = empty_data()
            data.update(json.load(file))
            return data
    except FileNotFoundError:
        return empty_data()
    except (ValueError, TypeError):
        print("The data file is damaged. Starting with empty data.")
        return empty_data()


# Write the data to the file
def save_data(data, file_name=FILE_NAME):
    try:
        with open(file_name, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)
        return True
    except OSError:
        print("Could not save the data")
        return False
