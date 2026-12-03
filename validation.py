# Safe input functions (try/except lives here)


# Ask until the user types a number between low and high
def ask_number(message, low, high):
    while True:
        try:
            value = float(input(message))
            if low <= value <= high:
                return value
            print("Enter a number between", low, "and", high)
        except ValueError:
            print("Please enter a number")


# Ask until the user types one of the allowed choices
def ask_choice(message, choices):
    while True:
        value = input(message + " (" + "/".join(choices) + "): ").strip().lower()
        if value in choices:
            return value
        print("Invalid choice")


# Ask until the user types something that is not empty
def ask_text(message):
    while True:
        value = input(message).strip()
        if value:
            return value
        print("This field cannot be empty")


# Ask until the user types a phone number with the country code
def ask_phone(message):
    while True:
        text = input(message).strip()
        phone = text.replace(" ", "").replace("-", "").lstrip("+")
        if phone.isdigit() and 8 <= len(phone) <= 15 and phone[0] != "0":
            return phone
        print("Enter digits only, with the country code (example: 201012345678)")
