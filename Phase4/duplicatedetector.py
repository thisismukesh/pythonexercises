def find_duplicates(items):
    counts = {}

    for item in items:
        counts[item] = counts.get(item, 0) + 1

    duplicates = {}
    for item, count in counts.items():
        if count > 1:
            duplicates[item] = count

    return duplicates

def main():
    raw = input("Enter items separated by commas (e.g., a,b,a,c): ").strip()

    if raw == "":
        print("No items entered, so no duplicates.")
        return

    items = [chunk.strip() for chunk in raw.split(",") if chunk.strip() != ""]

    if len(items) == 0:
        print("No valid items found, so no duplicates.")
        return

    duplicates = find_duplicates(items)

    if len(duplicates) == 0:
        print("No duplicates found.")
    else:
        print("Duplicates detected (item -> count):")
        for item, count in duplicates.items():
            print(f"  {item} -> {count}")

if __name__ == "__main__":
    main()