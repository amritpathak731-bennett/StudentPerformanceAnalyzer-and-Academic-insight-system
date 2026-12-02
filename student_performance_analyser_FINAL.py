import csv
import os
# Always look for students.csv next to this script, wherever it is run from.

CSV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "students.csv")
MARKS_PER_SUBJECT = 100
SUBJECTS = ["Computational Thinking & Programming", "Digital Design", "Calculus",
            "Electronics and Communication Engineering", "Web Development"]
BATCH, SEMESTER, SECTION = "BATCH - 20", "Semester 1", "10"
# (minimum percentage, grade, remark), checked from the top down.
GRADE_TABLE = [(90, "A+", "Outstanding performance."), (80, "A", "Excellent performance."),
               (70, "B+", "Very good performance."), (60, "B", "Good performance."),
               (50, "C", "Satisfactory performance."), (40, "D", "Needs improvement."),
               (0, "F", "Requires significant academic improvement.")]
def subject_key(subject):
    return subject.lower().replace(" ", "_").replace("&", "and")

FIELDNAMES = ["name", "enrollment", "batch", "section", "semester", "height"]
FIELDNAMES += [subject_key(subject) for subject in SUBJECTS]

# ---------- File handling ----------
def load_students():
    if not os.path.exists(CSV_FILE):
        print(f"\nWARNING: students.csv was not found at {CSV_FILE}\n"
              "Put students.csv in the same folder as this script.")
        return []
    students = []
    try:
        with open(CSV_FILE, "r", newline="", encoding="utf-8") as file:
            for row in csv.DictReader(file):
                if any(str(value).strip() for value in row.values()):
                    row.pop("father_name", None)  # ignore the old column in older files
                    students.append({**{field: "" for field in FIELDNAMES}, **row})
    except (OSError, csv.Error) as error:
        print(f"\nError while reading CSV file: {error}")
    return students
def save_students(students):
    try:
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
            writer.writeheader()
            writer.writerows(students)
        return True
    except OSError as error:
        print(f"\nError while saving data: {error}")
        return False

# ---------- Input and output helpers ----------
def print_title(title):
    print("\n" + "=" * 72 + "\n" + title.center(72) + "\n" + "=" * 72)
def has_records(students):
    if not students:
        print("No student records found.")
    return bool(students)
def get_non_empty(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Input cannot be empty. Please try again.")
def get_number(prompt, minimum=None, maximum=None, kind=float):
    # Works for both whole numbers (kind=int) and decimals (kind=float).
    while True:
        try:
            number = kind(input(prompt).strip())
        except ValueError:
            print("Please enter a valid whole number." if kind is int else "Please enter a valid number.")
            continue
        if minimum is not None and number < minimum:
            print(f"Value must be at least {minimum}.")
        elif maximum is not None and number > maximum:
            print(f"Value must not exceed {maximum}.")
        else:
            return number
def choose_from(items, prompt):
    for number, item in enumerate(items, start=1):
        print(f"{number}. {item}")
    return get_number(prompt, 1, len(items), int)
def display_student_basic(student, rank=None):
    percentage = calculate_percentage(student)
    grade = grade_info(percentage)[0]
    if rank is not None:
        print(f"{rank:<6}{student['name']:<24}{student['enrollment']:<16}{percentage:>8.2f}%   {grade}")
    else:
        print(f"{student['name']} | {student['enrollment']} | {percentage:.2f}% | Grade {grade}")

# ---------- Calculations ----------
def get_marks(student):
    marks = {}
    for subject in SUBJECTS:
        try:
            marks[subject] = float(student.get(subject_key(subject), 0))
        except (TypeError, ValueError):
            marks[subject] = 0.0
    return marks
def calculate_total(student):
    return sum(get_marks(student).values())
def calculate_percentage(student):
    # All five subjects carry 100 marks each.
    return calculate_total(student) / (len(SUBJECTS) * MARKS_PER_SUBJECT) * 100
def grade_info(percentage):
    # Returns (grade, remark) for a percentage.
    for minimum, grade, remark in GRADE_TABLE:
        if percentage >= minimum:
            return grade, remark
def calculate_ranking(students):
    # List of (rank, student), highest percentage first.
    return list(enumerate(sorted(students, key=calculate_percentage, reverse=True), start=1))
def rank_of(students, student):
    return next(r for r, s in calculate_ranking(students) if s["enrollment"] == student["enrollment"])
def subject_averages(students):
    return {sub: sum(get_marks(s)[sub] for s in students) / len(students) for sub in SUBJECTS}

# ---------- Menu actions ----------
def add_student(students):
    print_title("ADD NEW STUDENT")
    name = get_non_empty("Student Name: ")
    enrollment = get_non_empty("Enrollment Number: ")
    while any(s["enrollment"].strip().lower() == enrollment.lower() for s in students):
        print("This enrollment number already exists.")
        enrollment = get_non_empty("Enrollment Number: ")
    height = get_number("Height (cm): ", 50, 250)
    print(f"Batch: {BATCH}\nSection: {SECTION}\nSemester: {SEMESTER}")
    student = {"name": name, "enrollment": enrollment, "batch": BATCH,
               "section": SECTION, "semester": SEMESTER, "height": f"{height:.1f}"}
    print("\nEnter marks (0-100):")
    for subject in SUBJECTS:
        student[subject_key(subject)] = f"{get_number(f'{subject}: ', 0, 100):.2f}"
    students.append(student)
    if save_students(students):
        print("\nStudent added and saved successfully.")
def view_all_students(students):
    print_title("ALL STUDENTS")
    if has_records(students):
        print(f"{'No.':<6}{'Name':<24}{'Enrollment':<16}{'%':>9}   Grade\n" + "-" * 72)
        for student in students:
            display_student_basic(student)
def search_student(students):
    # Returns the chosen student, or None if nothing was found.
    print_title("SEARCH STUDENT")
    if not has_records(students):
        return None
    query = input("Enter name or enrollment number: ").strip().lower()
    matches = [(i, s) for i, s in enumerate(students)
               if query in s["name"].lower() or query in s["enrollment"].lower()]
    if not matches:
        print("No matching student found.")
        return None
    print("\nMatching students:")
    for number, (_, s) in enumerate(matches, start=1):
        print(f"{number}. {s['name']} ({s['enrollment']})")
    if len(matches) == 1:
        return matches[0][1]
    return matches[get_number("Select student number: ", 1, len(matches), int) - 1][1]
def display_search_result(students):
    student = search_student(students)
    if student:
        print("\nStudent found:")
        display_student_basic(student)
def update_student(students):
    student = search_student(students)
    if student is None:
        return
    print("\nLeave a field blank to keep the existing value.")
    student["name"] = input(f"Student Name [{student['name']}]: ").strip() or student["name"]
    value = input(f"Height in cm [{student['height']}]: ").strip()
    try:
        if value and 50 <= float(value) <= 250:
            student["height"] = f"{float(value):.1f}"
        elif value:
            print("Invalid height. Existing value retained.")
    except ValueError:
        print("Invalid height. Existing value retained.")
    print("\nUpdate marks. Enter -1 to keep the existing mark.")
    for subject in SUBJECTS:
        key = subject_key(subject)
        while True:
            value = input(f"{subject} [{student[key]}]: ").strip()
            if value in ("", "-1"):
                break
            try:
                if 0 <= float(value) <= 100:
                    student[key] = f"{float(value):.2f}"
                    break
                print("Marks must be between 0 and 100.")
            except ValueError:
                print("Please enter a valid number.")
    student.update(batch=BATCH, section=SECTION, semester=SEMESTER)
    if save_students(students):
        print("\nStudent record updated successfully.")
def delete_student(students):
    student = search_student(students)
    if student is None:
        return
    print(f"\nSelected student: {student['name']} ({student['enrollment']})")
    if input("Delete this record? (y/n): ").strip().lower() != "y":
        print("Deletion cancelled.")
        return
    students.remove(student)
    if save_students(students):
        print("Student record deleted successfully.")
def show_performance(students):
    student = search_student(students)
    if student is None:
        return
    percentage = calculate_percentage(student)
    grade, remark = grade_info(percentage)
    print_title("PERFORMANCE ANALYSIS")
    print(f"Student      : {student['name']}\nEnrollment   : {student['enrollment']}")
    total = calculate_total(student)
    print(f"Total Marks  : {total:.2f}/{len(SUBJECTS) * MARKS_PER_SUBJECT}")
    print(f"Average      : {total / len(SUBJECTS):.2f}")
    print(f"Percentage   : {percentage:.2f}%\nGrade        : {grade}\nRemark       : {remark}")
def show_ranking(students):
    print_title("CLASS RANKING")
    if not has_records(students):
        return
    ranking = calculate_ranking(students)
    print(f"{'Rank':<6}{'Name':<24}{'Enrollment':<16}{'Percentage':>11}   Grade\n" + "-" * 72)
    for rank, student in ranking:
        display_student_basic(student, rank)
    for label, (_, student) in (("Top", ranking[0]), ("Lowest", ranking[-1])):
        print(f"\n{label} Performer:")
        display_student_basic(student)
def subject_analysis(students):
    print_title("SUBJECT ANALYSIS")
    if not has_records(students):
        return
    averages = subject_averages(students)
    print(f"{'Subject':<40}{'Class Average':>15}\n" + "-" * 58)
    for subject, average in averages.items():
        print(f"{subject:<40}{average:>14.2f}")
    strongest, weakest = max(averages, key=averages.get), min(averages, key=averages.get)
    print(f"\nStrongest Subject : {strongest} ({averages[strongest]:.2f})\n"
          f"Weakest Subject   : {weakest} ({averages[weakest]:.2f})")

QUESTIONS = [
    "Who is the best performer?", "Who is the lowest performer?",
    "What is the average percentage of the class?",
    "Which subject has the highest class average?", "Which subject has the lowest class average?",
    "Who scored highest in a subject?", "How many students got a particular grade?",
    "How many students scored above a percentage?", "What is a student's class rank?",
    "Show complete class ranking.",
]
def ask_analyser(students):
    print_title("ASK THE ANALYZER")
    if not has_records(students):
        return
    choice = choose_from(QUESTIONS, "Select a question: ")
    if choice in (1, 2):
        student = calculate_ranking(students)[0 if choice == 1 else -1][1]
        label = "Best" if choice == 1 else "Lowest"
        print(f"\n{label} Performer: {student['name']} - {calculate_percentage(student):.2f}%")
    elif choice == 3:
        average = sum(calculate_percentage(s) for s in students) / len(students)
        print(f"\nClass Average: {average:.2f}%")
    elif choice in (4, 5):
        averages = subject_averages(students)
        pick, label = (max, "Highest") if choice == 4 else (min, "Lowest")
        selected = pick(averages, key=averages.get)
        print(f"\n{label} Class Average: {selected} ({averages[selected]:.2f})")
    elif choice == 6:
        print("\nSelect a subject:")
        subject = SUBJECTS[choose_from(SUBJECTS, "Subject: ") - 1]
        student = max(students, key=lambda s: get_marks(s)[subject])
        print(f"\nTopper in {subject}: {student['name']} - {get_marks(student)[subject]:.2f}")
    elif choice == 7:
        grade = input("Enter grade (A+, A, B+, B, C, D, F): ").strip().upper()
        if grade not in [g for _, g, _ in GRADE_TABLE]:
            print("Invalid grade.")
            return
        count = sum(grade_info(calculate_percentage(s))[0] == grade for s in students)
        print(f"\nStudents with Grade {grade}: {count}")
    elif choice == 8:
        threshold = get_number("Enter percentage threshold: ", 0, 100)
        matches = [s for s in students if calculate_percentage(s) > threshold]
        print(f"\nStudents scoring above {threshold:.2f}%: {len(matches)}")
        for student in matches:
            print(f"- {student['name']}: {calculate_percentage(student):.2f}%")
    elif choice == 9:
        student = search_student(students)
        if student:
            print(f"\n{student['name']} is ranked #{rank_of(students, student)} "
                  f"with {calculate_percentage(student):.2f}%.")
    else:
        show_ranking(students)
def report_card(students):
    student = search_student(students)
    if student is None:
        return
    percentage, total = calculate_percentage(student), calculate_total(student)
    grade, remark = grade_info(percentage)
    print_title("STUDENT REPORT CARD")
    print("BENNETT UNIVERSITY\nSchool of Computer Science Engineering and Technology\n" + "-" * 72)
    print("\nSTUDENT PROFILE")
    for label, field in [("Student Name", "name"), ("Enrollment Number", "enrollment"),
                         ("Batch", "batch"), ("Section", "section"), ("Semester", "semester")]:
        print(f"{label:<19}: {student[field]}")
    print(f"{'Height':<19}: {student['height']} cm")
    print("\nACADEMIC PERFORMANCE")
    print(f"{'Subject':<42}{'Marks':>12}\n" + "-" * 56)
    for subject, marks in get_marks(student).items():
        print(f"{subject:<42}{marks:>12.2f}")
    print("-" * 56)
    print(f"{'Total':<42}{total:>12.2f}\n{'Average':<42}{total / len(SUBJECTS):>12.2f}")
    print(f"{'Percentage':<42}{percentage:>11.2f}%\n{'Grade':<42}{grade:>12}")
    print(f"{'Class Rank':<42}{rank_of(students, student):>12}")
    print(f"\nPerformance Remark: {remark}")

# ---------- Main menu ----------
MENU = [("Add Student", add_student), ("View All Students", view_all_students),
        ("Search Student", display_search_result), ("Update Student", update_student),
        ("Delete Student", delete_student), ("Performance Analysis", show_performance),
        ("Class Ranking", show_ranking), ("Subject Analysis", subject_analysis),
        ("Ask the Analyzer", ask_analyser), ("Student Report Card", report_card)]
def main():
    students = load_students()
    while True:
        print_title("STUDENT PERFORMANCE ANALYZER AND ACADEMIC INSIGHTS")
        print(f"Records loaded: {len(students)}\nData file: {CSV_FILE}\n")
        choice = choose_from([label for label, _ in MENU] + ["Exit"], "Enter your choice: ")
        if choice == len(MENU) + 1:
            save_students(students)
            print("\nThank you for using the Student Performance Analyzer and Academic Insights.\nProgram closed.")
            break
        MENU[choice - 1][1](students)
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()
