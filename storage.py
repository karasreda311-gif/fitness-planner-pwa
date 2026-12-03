# Saving and loading data in a JSON file
import json
import os
import sys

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


# In the browser (stlite) the page keeps a copy of the data in localStorage,
# so it is still there the next time the app is opened
def send_to_browser(data):
    if sys.platform != "emscripten":
        return
    try:
        import js
        js.postMessage("FITNESS_SAVE:" + json.dumps(data, ensure_ascii=False))
    except Exception:
        print("Could not send the data to the browser")


# Write the data to the file
def save_data(data, file_name=FILE_NAME):
    try:
        with open(file_name, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)
        send_to_browser(data)
        return True
    except OSError:
        print("Could not save the data")
        return False
