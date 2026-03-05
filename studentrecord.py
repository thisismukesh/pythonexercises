def add_student(records, name, grade):
    records[name] = grade
    return records

def view_students(records):
    if not records:
        print("No students found.")
    else:
        for name, grade in records.items():
            print(name + ": " +  grade)

def find_student(records, name):
    if name in records:
        return records[name]
    else:
        return None

def main():
    student_records = {}

    while True:
        print("\n1. Add Student")
        print("2. View Students")
        print("3. Find Student")
        print("4. Exit")

        choice = input("Enter choice: ")

        if choice == "1":
            name = input("Enter student name: ")
            grade = input("Enter grade: ")
            student_records = add_student(student_records, name, grade)

        elif choice == "2":
            view_students(student_records)

        elif choice == "3":
            name = input("Enter student name to search: ")
            result = find_student(student_records, name)
            if result is not None:
                print("Grade:", result)
            else:
                print("Student not found.")

        elif choice == "4":
            break

        else:
            print("Invalid choice.")

main()