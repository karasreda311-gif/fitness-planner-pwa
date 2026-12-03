# Energy calculations only (no input or print inside the functions)


# Resting energy (Mifflin-St Jeor equation)
def calculate_bmr(weight, height, age, gender):
    base = 10 * weight + 6.25 * height - 5 * age
    if gender == "male":
        return round(base + 5, 2)
    if gender == "female":
        return round(base - 161, 2)
    raise ValueError("Unknown gender")


# Daily energy depends on how active the person is
def calculate_daily_energy(bmr, activity):
    factors = {"low": 1.2, "medium": 1.55, "high": 1.725}
    if activity not in factors:
        raise ValueError("Unknown activity")
    return round(bmr * factors[activity], 2)


# Daily calorie target depends on the goal
def calculate_target(daily_energy, goal):
    changes = {"lose": -300, "maintain": 0, "gain": 300}
    if goal not in changes:
        raise ValueError("Unknown goal")
    return round(daily_energy + changes[goal], 2)


# Daily protein: 1.8 grams for each kilogram of body weight
def calculate_protein(weight):
    return round(1.8 * weight, 1)


# Daily carbs: calories left after protein and fat (fat is 25%)
def calculate_carbs(target, protein):
    calories_left = target - protein * 4 - target * 0.25
    return round(max(calories_left, 0) / 4, 1)


if __name__ == "__main__":
    bmr = calculate_bmr(70, 175, 20, "male")
    print(bmr)  # 1698.75
    daily = calculate_daily_energy(bmr, "medium")
    print(daily)  # 2633.06
    target = calculate_target(daily, "maintain")
    protein = calculate_protein(70)
    print(protein, calculate_carbs(target, protein))  # 126.0 367.7
