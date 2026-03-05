import hashlib
import os
import json
from datetime import datetime

DB_FILE = "users.json"
HASH_ALGORITHM = "sha256"
MIN_PASSWORD_LENGTH = 8

def load_users():
    if not os.path.exists(DB_FILE):
        return {}
    with open(DB_FILE, "r") as f:
        return json.load(f)

def save_users(users):
    with open(DB_FILE, "w") as f:
        json.dump(users, f, indent=4)

def hash_password(password, salt=None):
    if salt is None:
        salt = os.urandom(32).hex()
    salted = salt + password
    hashed = hashlib.new(HASH_ALGORITHM, salted.encode()).hexdigest()
    return hashed, salt

def verify_password(password, stored_hash, salt):
    hashed, _ = hash_password(password, salt)
    return hashed == stored_hash

def validate_password(password):
    if len(password) < MIN_PASSWORD_LENGTH:
        return False, f"Password must be at least {MIN_PASSWORD_LENGTH} characters."
    if not any(c.isupper() for c in password):
        return False, "Password must contain at least one uppercase letter."
    if not any(c.isdigit() for c in password):
        return False, "Password must contain at least one number."
    return True, "Password is valid."

def register(username, password):
    users = load_users()

    if username in users:
        return False, "Username already exists."

    is_valid, message = validate_password(password)
    if not is_valid:
        return False, message

    hashed, salt = hash_password(password)

    users[username] = {
        "password_hash": hashed,
        "salt": salt,
        "created_at": datetime.now().isoformat(),
        "last_login": None
    }

    save_users(users)
    return True, "Registration successful."

def login(username, password):
    users = load_users()

    if username not in users:
        return False, "Username not found."

    user = users[username]
    if not verify_password(password, user["password_hash"], user["salt"]):
        return False, "Incorrect password."

    users[username]["last_login"] = datetime.now().isoformat()
    save_users(users)
    return True, "Login successful."

def get_user_profile(username):
    users = load_users()

    if username not in users:
        return None, "User not found."

    user = users[username].copy()
    del user["password_hash"]
    del user["salt"]
    return user, "Profile retrieved."

def list_users():
    users = load_users()

    if not users:
        return [], "No users registered."

    safe_users = []
    for username, data in users.items():
        safe_users.append({
            "username": username,
            "created_at": data["created_at"],
            "last_login": data["last_login"]
        })
    return safe_users, "Users retrieved."

def main():
    print("=== User Auth System ===\n")

    while True:
        print("\nWhat would you like to do?")
        print("1. Register")
        print("2. Login")
        print("3. View Profile")
        print("4. List Users")
        print("5. Exit")

        choice = input("\nEnter choice (1-5): ").strip()

        if choice == "1":
            username = input("Enter username: ").strip()
            password = input("Enter password: ").strip()
            success, message = register(username, password)
            print(f"\n{'SUCCESS' if success else 'FAILED'}: {message}")

        elif choice == "2":
            username = input("Enter username: ").strip()
            password = input("Enter password: ").strip()
            success, message = login(username, password)
            print(f"\n{'SUCCESS' if success else 'FAILED'}: {message}")

        elif choice == "3":
            username = input("Enter username: ").strip()
            profile, message = get_user_profile(username)
            if profile:
                print(f"\nProfile for '{username}':")
                for key, value in profile.items():
                    print(f"  {key}: {value}")
            else:
                print(f"\nFAILED: {message}")

        elif choice == "4":
            users, message = list_users()
            if users:
                print(f"\nRegistered users:")
                for user in users:
                    print(f"\n  Username: {user['username']}")
                    print(f"  Created:  {user['created_at']}")
                    print(f"  Last Login: {user['last_login']}")
            else:
                print(f"\n{message}")

        elif choice == "5":
            print("\nGoodbye.")
            break

        else:
            print("\nInvalid choice. Please enter a number between 1 and 5.")

if __name__ == "__main__":
    main()