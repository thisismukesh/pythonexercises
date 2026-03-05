def fake_api_get_users():
    """
    Simulates an API response you'd normally get as JSON.
    Returns a list of dicts (records).
    """
    return [
        {"id": 1, "name": "  Alice  ", "email": "ALICE@EXAMPLE.COM", "age": 21, "active": True},
        {"id": 2, "name": "Bob", "email": "bob@example.com", "age": 19, "active": False},
        {"id": 3, "name": "", "email": "charlie@example.com", "age": 25, "active": True},       # bad name
        {"id": 4, "name": "Dana", "email": None, "age": 30, "active": True},                    # bad email
        {"id": 5, "name": "Eve", "email": "eve@example.com", "age": -2, "active": True},        # bad age
        {"id": "6", "name": "Frank", "email": "frank@example.com", "age": 28, "active": True},  # bad id type
    ]

def normalize_user(user):
    """
    Takes ONE user record and returns a normalized copy.
    """
    return {
        "id": user["id"],
        "name": user["name"].strip(),
        "email": user["email"].strip().lower(),
        "age": user["age"],
        "active": user["active"],
    }

def is_valid_user(user):
    """
    Returns (is_valid, error_reason)
    """
    required = ["id", "name", "email", "age", "active"]
    for key in required:
        if key not in user:
            return False, f"missing field: {key}"

    if not isinstance(user["id"], int):
        return False, "id must be int"

    if not isinstance(user["name"], str) or user["name"].strip() == "":
        return False, "name must be non-empty string"

    if not isinstance(user["email"], str) or user["email"].strip() == "":
        return False, "email must be non-empty string"

    if not isinstance(user["age"], int) or user["age"] < 0:
        return False, "age must be int >= 0"

    if not isinstance(user["active"], bool):
        return False, "active must be boolean"

    return True, ""


def process_users(api_data):
    """
    Parameters:
      api_data: list[dict] representing API JSON

    Returns:
      dict with cleaned users + errors + summary
    """
    cleaned = []
    errors = []

    # Edge case: API returns nothing / wrong type
    if not isinstance(api_data, list):
        return {"cleaned": [], "errors": ["api_data must be a list"], "summary": {"active_count": 0, "avg_age": None}}

    for idx, user in enumerate(api_data):
        # Edge case: record is not a dict
        if not isinstance(user, dict):
            errors.append(f"record {idx}: not an object")
            continue

        ok, reason = is_valid_user(user)
        if not ok:
            errors.append(f"record {idx} (id={user.get('id')}): {reason}")
            continue

        normalized = normalize_user(user)

        # Filter: only active users
        if normalized["active"]:
            cleaned.append(normalized)

    # Summary stats
    active_count = len(cleaned)
    if active_count == 0:
        avg_age = None
    else:
        total_age = 0
        for u in cleaned:
            total_age += u["age"]
        avg_age = total_age / active_count

    return {
        "cleaned": cleaned,
        "errors": errors,
        "summary": {"active_count": active_count, "avg_age": avg_age},
    }

def main():
    api_data = fake_api_get_users()
    result = process_users(api_data)

    print("=== CLEANED ACTIVE USERS ===")
    for u in result["cleaned"]:
        print(u)

    print("\n=== ERRORS ===")
    for e in result["errors"]:
        print("-", e)

    print("\n=== SUMMARY ===")
    print(result["summary"])

if __name__ == "__main__":
    main()