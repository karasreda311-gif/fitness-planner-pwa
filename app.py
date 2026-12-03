from pathlib import Path
import streamlit as st

icon = Path(__file__).parent / "icon-512.png"

st.set_page_config(page_title="My Fitness App", page_icon=str(icon))
# Web interface (Streamlit). Run with: streamlit run app.py
from datetime import date

import streamlit as st

from main import get_energy
from nutrition import (load_foods, search_foods, new_food, add_meal,
                       meals_on, delete_meal)
from reports import (daily_report, weekly_report, report_to_text,
                     week_to_text, whatsapp_link)
from storage import load_data, save_data
from workouts import (EXERCISES, get_exercises, add_exercise, log_workout,
                      workouts_on, delete_workout)


# Save the data and show a message
def save_and_tell(data, message):
    if save_data(data):
        st.success(message)
    else:
        st.error("Could not save the data")


# Create or edit the profile
def profile_form(data):
    user = data["user"] or {"name": "", "age": 20, "gender": "male",
                            "weight": 70.0, "height": 170.0,
                            "activity": "medium", "goal": "maintain"}
    genders = ["male", "female"]
    activities = ["low", "medium", "high"]
    goals = ["lose", "maintain", "gain"]
    with st.form("profile"):
        name = st.text_input("Name", user["name"])
        age = st.number_input("Age", 15, 90, int(user["age"]))
        gender = st.selectbox("Gender", genders, genders.index(user["gender"]))
        weight = st.number_input("Weight (kg)", 30.0, 250.0,
                                 float(user["weight"]))
        height = st.number_input("Height (cm)", 120.0, 230.0,
                                 float(user["height"]))
        activity = st.selectbox("Activity", activities,
                                activities.index(user["activity"]))
        goal = st.selectbox("Goal", goals, goals.index(user["goal"]))
        if st.form_submit_button("Save"):
            if not name.strip():
                st.error("Name cannot be empty")
                return
            data["user"] = {"name": name.strip(), "age": int(age),
                            "gender": gender, "weight": weight,
                            "height": height, "activity": activity,
                            "goal": goal}
            save_and_tell(data, "Profile saved")


# Profile page: targets and the edit form
def profile_page(data):
    values = get_energy(data["user"])
    first = st.columns(3)
    first[0].metric("BMR", values["bmr"])
    first[1].metric("Daily energy", values["daily"])
    first[2].metric("Target calories", values["calories"])
    second = st.columns(2)
    second[0].metric("Protein (g)", values["protein"])
    second[1].metric("Carbs (g)", values["carbs"])
    st.caption("These values are estimates, not medical advice.")
    st.subheader("Edit profile")
    profile_form(data)


# Workouts page: log an exercise or add a new one
def workouts_page(data):
    muscle = st.selectbox("Muscle", list(EXERCISES))
    exercises = get_exercises(muscle, data["exercises"])
    with st.form("log"):
        name = st.selectbox("Exercise", exercises)
        minutes = st.number_input("Minutes", 1, 600, 30)
        if st.form_submit_button("I did it"):
            record = log_workout(data["workouts"], name, minutes,
                                 data["user"]["weight"])
            save_and_tell(data, f"Burned about {record['calories']} cal")
    with st.form("new_exercise", clear_on_submit=True):
        new_name = st.text_input("New workout name")
        if st.form_submit_button("Add workout"):
            if not new_name.strip():
                st.error("Name cannot be empty")
            elif add_exercise(data["exercises"], muscle, new_name.strip()):
                save_data(data)
                st.rerun()
            else:
                st.error("This workout already exists")


# Foods page: search, record a meal, or add a new food
def foods_page(data):
    foods = load_foods() + data["foods"]
    if not foods:
        st.error("No foods found. Check foods.csv")
    word = st.text_input("Search food name (empty = show all)")
    found = search_foods(foods, word)
    if found:
        st.dataframe(found, hide_index=True)
        index = st.selectbox(
            "Food you ate", range(len(found)),
            format_func=lambda i: f"{found[i]['name']} ({found[i]['serving']})")
        food = found[index]
        grams = food["serving"].startswith("100 ")
        with st.form("eat"):
            if grams:
                amount = st.number_input("Amount in grams or ml",
                                         1.0, 3000.0, 100.0)
            else:
                amount = st.number_input("Servings", 0.25, 30.0, 1.0)
            if st.form_submit_button("Add meal"):
                servings = amount / 100 if grams else amount
                record = add_meal(data["meals"], food, servings)
                save_and_tell(data, f"Added {record['calories']} cal")
    elif foods:
        st.warning("No food found")
    st.subheader("Add new food")
    with st.form("new_food", clear_on_submit=True):
        name = st.text_input("Food name")
        calories = st.number_input("Total calories", 0.0, 5000.0)
        protein = st.number_input("Total protein (g)", 0.0, 500.0)
        carbs = st.number_input("Total carbs (g)", 0.0, 1000.0)
        if st.form_submit_button("Add food"):
            if not name.strip():
                st.error("Name cannot be empty")
            else:
                data["foods"].append(
                    new_food(name.strip(), calories, protein, carbs))
                save_data(data)
                st.rerun()


# Show today's records of one kind with a delete button
def records_section(data, title, key, find, delete):
    st.subheader(title)
    day = date.today().isoformat()
    today = find(data[key], day)
    if not today:
        st.info("Nothing today")
        return
    st.dataframe(today, hide_index=True)
    index = st.selectbox(
        "Record to delete", range(len(today)), key=key + "_pick",
        format_func=lambda i: f"{i + 1}. {today[i]['name']}")
    if st.button("Delete", key=key + "_delete"):
        delete(data[key], day, index + 1)
        save_data(data)
        st.rerun()


# Show a WhatsApp button that opens a chat with the text ready
def whatsapp_button(text, key):
    phone = st.text_input("WhatsApp number with country code (example: 201012345678)",
                          key=key)
    phone = phone.replace(" ", "").replace("-", "").lstrip("+")
    if phone.isdigit() and 8 <= len(phone) <= 15 and phone[0] != "0":
        st.link_button("Send on WhatsApp", whatsapp_link(phone, text))
    elif phone:
        st.warning("Enter digits only, with the country code")


# Today's report page
def today_page(data):
    report = daily_report(data, get_energy(data["user"]))
    for title, key in [("Eaten", "eaten"), ("Remaining", "remaining")]:
        st.subheader(title)
        columns = st.columns(3)
        columns[0].metric("Calories", report[key]["calories"])
        columns[1].metric("Protein (g)", report[key]["protein"])
        columns[2].metric("Carbs (g)", report[key]["carbs"])
    st.metric("Burned in workouts", report["burned"])
    whatsapp_button(report_to_text(report), "wa_day")
    records_section(data, "Meals", "meals", meals_on, delete_meal)
    records_section(data, "Workouts", "workouts", workouts_on, delete_workout)


# Weekly report page
def week_page(data):
    reports = weekly_report(data, get_energy(data["user"]))
    rows = [{"date": r["date"], **r["eaten"], "burned": r["burned"]}
            for r in reports]
    st.dataframe(rows, hide_index=True)
    st.bar_chart(rows, x="date", y="calories")
    whatsapp_button(week_to_text(reports), "wa_week")


def main():
    st.title("Fitness Planner")
    pages = {"Profile": profile_page, "Workouts": workouts_page,
             "Foods": foods_page, "Today's report": today_page,
             "Weekly report": week_page}
    try:
        data = load_data()
        if data["user"] is None:
            st.info("Welcome! Create your profile first.")
            profile_form(data)
            if data["user"] is not None:
                st.button("Continue")
            return
        choice = st.sidebar.radio("Menu", list(pages))
        pages[choice](data)
    except (KeyError, ValueError, TypeError):
        st.error("The data file has wrong information. Delete data.json.")


main()
