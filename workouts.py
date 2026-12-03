# Ready exercises, the ones the user adds, and the workout records
from datetime import date

EXERCISES = {
    "chest": ["Bench Press", "Incline Dumbbell Press", "Push-Up",
              "Dumbbell Fly", "Cable Crossover", "Chest Press Machine"],
    "back": ["Pull-Up", "Lat Pulldown", "Barbell Row",
             "Seated Cable Row", "One-Arm Dumbbell Row", "Back Extension"],
    "arm": ["Barbell Curl", "Dumbbell Curl", "Hammer Curl",
            "Triceps Pushdown", "Overhead Triceps Extension", "Triceps Dips"],
    "leg": ["Squat", "Leg Press", "Lunges",
            "Leg Extension", "Leg Curl", "Calf Raise"],
    "cardio": ["Walking", "Running", "Cycling", "Swimming", "Elliptical"],
}

# Approximate MET values (higher means harder); other exercises use 5.0
MET_VALUES = {"Walking": 3.5, "Running": 8.0, "Cycling": 6.0,
              "Swimming": 7.0, "Elliptical": 5.0}
DEFAULT_MET = 5.0


# Ready exercises and user exercises of one muscle
def get_exercises(muscle, custom):
    if muscle not in EXERCISES:
        raise ValueError("Unknown muscle")
    added = [item["name"] for item in custom if item["muscle"] == muscle]
    return EXERCISES[muscle] + added


# Add a new exercise; returns False if it already exists
def add_exercise(custom, muscle, name):
    names = [item.lower() for item in get_exercises(muscle, custom)]
    if name.lower() in names:
        return False
    custom.append({"muscle": muscle, "name": name})
    return True


# Calories burned = MET x weight x hours
def calories_burned(name, minutes, weight):
    if minutes <= 0 or weight <= 0:
        raise ValueError("Values must be positive")
    return round(MET_VALUES.get(name, DEFAULT_MET) * weight * minutes / 60, 1)


# Record a finished workout and return it
def log_workout(workouts, name, minutes, weight, day=None):
    record = {"date": day or date.today().isoformat(), "name": name,
              "minutes": minutes,
              "calories": calories_burned(name, minutes, weight)}
    workouts.append(record)
    return record


# All workouts of one day
def workouts_on(workouts, day):
    return [w for w in workouts if w["date"] == day]


# Total calories burned in one day
def total_burned(workouts, day):
    return round(sum(w["calories"] for w in workouts_on(workouts, day)), 1)


# Delete a workout by its number in that day's list (starts at 1)
def delete_workout(workouts, day, number):
    day_list = workouts_on(workouts, day)
    if not 1 <= number <= len(day_list):
        raise ValueError("Wrong number")
    record = day_list[number - 1]
    workouts.remove(record)
    return record
