# Creating and showing the user profile
# (named profile_user because Python already has a module called "profile")
from validation import ask_number, ask_choice, ask_text


# Ask the user for their details and return them as a dictionary
def create_profile():
    return {
        "name": ask_text("Name: "),
        "age": int(ask_number("Age: ", 15, 90)),
        "gender": ask_choice("Gender", ["male", "female"]),
        "weight": ask_number("Weight (kg): ", 30, 250),
        "height": ask_number("Height (cm): ", 120, 230),
        "activity": ask_choice("Activity", ["low", "medium", "high"]),
        "goal": ask_choice("Goal", ["lose", "maintain", "gain"]),
    }


# Print the profile
def show_profile(user):
    for key, value in user.items():
        print(f"{key.title()}: {value}")
