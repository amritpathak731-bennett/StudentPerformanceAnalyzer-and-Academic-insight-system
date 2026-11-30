import csv
import os
# Always look for students.csv next to this script, wherever it is run from.
CSV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "students.csv")
MARKS_PER_SUBJECT = 100
SUBJECTS = [
    "Computational Thinking & Programming",
    "Digital Design",
    "Calculus",
    "Electronics and Communication Engineering",
    "Web Development",
]
BATCH = "BATCH - 20"
SEMESTER = "Semester 1"
SECTION = "10"
FIELDNAMES = [
    "name",
    "enrollment",
    "batch",
    "section",
    "semester",
    "height",
] + [subject.lower().replace(" ", "_").replace("&", "and") for subject in SUBJECTS]
def subject_key(subject):
    return subject.lower().replace(" ", "_").replace("&", "and")
def load_students():
    if not os.path.exists(CSV_FILE):
        print(f"\nWARNING: students.csv was not found at {CSV_FILE}")
        print("Put students.csv in the same folder as this script.")
        return []
    students = []
    try:
        with open(CSV_FILE, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                if not any(str(value).strip() for value in row.values()):
                    continue
                # Ignore the old father's name column in older CSV files.
                row.pop("father_name", None)
                for field in FIELDNAMES:
                    row.setdefault(field, "")
                students.append(row)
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
def pause():
    input("\nPress Enter to continue...")
def print_title(title):
    print("\n" + "=" * 72)
    print(title.center(72))
    print("=" * 72)
def get_non_empty(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Input cannot be empty. Please try again.")
def get_integer(prompt, minimum=None, maximum=None):
    while True:
        value = input(prompt).strip()
        try:
            number = int(value)
            if minimum is not None and number < minimum:
                print(f"Value must be at least {minimum}.")
                continue
            if maximum is not None and number > maximum:
                print(f"Value must not exceed {maximum}.")
                continue
            return number
        except ValueError:
            print("Please enter a valid whole number.")
def get_float(prompt, minimum=None, maximum=None):
    while True:
        value = input(prompt).strip()
        try:
            number = float(value)
            if minimum is not None and number < minimum:
                print(f"Value must be at least {minimum}.")
                continue
            if maximum is not None and number > maximum:
                print(f"Value must not exceed {maximum}.")
                continue
            return number
        except ValueError:
            print("Please enter a valid number.")
def enrollment_exists(students, enrollment, exclude_index=None):
    for index, student in enumerate(students):
        if index != exclude_index:
            if student["enrollment"].strip().lower() == enrollment.lower():
                return True
    return False
def get_marks(student):
    marks = {}
    for subject in SUBJECTS:
        key = subject_key(subject)
        try:
            marks[subject] = float(student.get(key, 0))
        except (TypeError, ValueError):
            marks[subject] = 0.0
    return marks
def calculate_total(student):
    return sum(get_marks(student).values())
def calculate_average(student):
    return calculate_total(student) / len(SUBJECTS)
def calculate_percentage(student):
    # All five subjects carry 100 marks each.
    return (calculate_total(student) / (len(SUBJECTS) * MARKS_PER_SUBJECT)) * 100
def generate_grade(percentage):
    if percentage >= 90:
        return "A+"
    if percentage >= 80:
        return "A"
    if percentage >= 70:
        return "B+"
    if percentage >= 60:
        return "B"
    if percentage >= 50:
        return "C"
    if percentage >= 40:
        return "D"
    return "F"
def performance_remark(percentage):
    if percentage >= 90:
        return "Outstanding performance."
    if percentage >= 80:
        return "Excellent performance."
    if percentage >= 70:
        return "Very good performance."
    if percentage >= 60:
        return "Good performance."
    if percentage >= 50:
        return "Satisfactory performance."
    if percentage >= 40:
        return "Needs improvement."
    return "Requires significant academic improvement."
def calculate_ranking(students):
    ranked = sorted(
        enumerate(students),
        key=lambda item: calculate_percentage(item[1]),
        reverse=True,
    )
    return [
        (rank, original_index, student)
        for rank, (original_index, student) in enumerate(ranked, start=1)
    ]
def collect_student_details(students):
    print_title("ADD NEW STUDENT")
    name = get_non_empty("Student Name: ")
    while True:
        enrollment = get_non_empty("Enrollment Number: ")
        if enrollment_exists(students, enrollment):
            print("This enrollment number already exists.")
        else:
            break
    height = get_float("Height (cm): ", 50, 250)
    print(f"Batch: {BATCH}")
    print(f"Section: {SECTION}")
    print(f"Semester: {SEMESTER}")
    student = {
        "name": name,
        "enrollment": enrollment,
        "batch": BATCH,
        "section": SECTION,
        "semester": SEMESTER,
        "height": f"{height:.1f}",
    }
    print("\nEnter marks (0-100):")
    for subject in SUBJECTS:
        marks = get_float(f"{subject}: ", 0, 100)
        student[subject_key(subject)] = f"{marks:.2f}"
    return student
def add_student(students):
    student = collect_student_details(students)
    students.append(student)
    if save_students(students):
        print("\nStudent added and saved successfully.")
def display_student_basic(student, rank=None):
    percentage = calculate_percentage(student)
    grade = generate_grade(percentage)
    if rank is not None:
        print(
            f"{rank:<6}{student['name']:<24}"
            f"{student['enrollment']:<16}{percentage:>8.2f}%   {grade}"
        )
    else:
        print(
            f"{student['name']} | {student['enrollment']} | "
            f"{percentage:.2f}% | Grade {grade}"
        )
def view_all_students(students):
    print_title("ALL STUDENTS")
    if not students:
        print("No student records found.")
        return
    print(f"{'No.':<6}{'Name':<24}{'Enrollment':<16}{'%':>9}   Grade")
    print("-" * 72)
    for number, student in enumerate(students, start=1):
        display_student_basic(student)
def search_student(students):
    print_title("SEARCH STUDENT")
    if not students:
        print("No student records found.")
        return None
    query = input("Enter name or enrollment number: ").strip().lower()
    matches = [
        (index, student)
        for index, student in enumerate(students)
        if query in student["name"].lower()
        or query in student["enrollment"].lower()
    ]
    if not matches:
        print("No matching student found.")
        return None
    print("\nMatching students:")
    for number, (_, student) in enumerate(matches, start=1):
        print(f"{number}. {student['name']} ({student['enrollment']})")
    if len(matches) == 1:
        return matches[0]
    choice = get_integer("Select student number: ", 1, len(matches))
    return matches[choice - 1]
def update_student(students):
    result = search_student(students)
    if result is None:
        return
    index, student = result
    print("\nLeave a field blank to keep the existing value.")
    value = input(f"Student Name [{student['name']}]: ").strip()
    if value:
        student["name"] = value
    value = input(f"Height in cm [{student['height']}]: ").strip()
    if value:
        try:
            height = float(value)
            if 50 <= height <= 250:
                student["height"] = f"{height:.1f}"
            else:
                print("Invalid height. Existing value retained.")
        except ValueError:
            print("Invalid height. Existing value retained.")
    print("\nUpdate marks. Enter -1 to keep the existing mark.")
    for subject in SUBJECTS:
        key = subject_key(subject)
        while True:
            value = input(f"{subject} [{student[key]}]: ").strip()
            if value == "" or value == "-1":
                break
            try:
                marks = float(value)
                if 0 <= marks <= 100:
                    student[key] = f"{marks:.2f}"
                    break
                print("Marks must be between 0 and 100.")
            except ValueError:
                print("Please enter a valid number.")
    student["batch"] = BATCH
    student["section"] = SECTION
    student["semester"] = SEMESTER
    if save_students(students):
        print("\nStudent record updated successfully.")
def delete_student(students):
    result = search_student(students)
    if result is None:
        return
    index, student = result
    print(f"\nSelected student: {student['name']} ({student['enrollment']})")
    confirm = input("Delete this record? (y/n): ").strip().lower()
    if confirm == "y":
        students.pop(index)
        if save_students(students):
            print("Student record deleted successfully.")
    else:
        print("Deletion cancelled.")
def show_performance(students):
    result = search_student(students)
    if result is None:
        return
    _, student = result
    percentage = calculate_percentage(student)
    print_title("PERFORMANCE ANALYSIS")
    print(f"Student      : {student['name']}")
    print(f"Enrollment   : {student['enrollment']}")
    print(f"Total Marks  : {calculate_total(student):.2f}/{len(SUBJECTS) * MARKS_PER_SUBJECT}")
    print(f"Average      : {calculate_average(student):.2f}")
    print(f"Percentage   : {percentage:.2f}%")
    print(f"Grade        : {generate_grade(percentage)}")
    print(f"Remark       : {performance_remark(percentage)}")
def show_ranking(students):
    print_title("CLASS RANKING")
    if not students:
        print("No student records found.")
        return
    ranking = calculate_ranking(students)
    print(f"{'Rank':<6}{'Name':<24}{'Enrollment':<16}{'Percentage':>11}   Grade")
    print("-" * 72)
    for rank, _, student in ranking:
        display_student_basic(student, rank)
    print("\nTop Performer:")
    display_student_basic(ranking[0][2])
    print("\nLowest Performer:")
    display_student_basic(ranking[-1][2])
def subject_analysis(students):
    print_title("SUBJECT ANALYSIS")
    if not students:
        print("No student records found.")
        return
    averages = {}
    for subject in SUBJECTS:
        values = [get_marks(student)[subject] for student in students]
        averages[subject] = sum(values) / len(values)
    print(f"{'Subject':<40}{'Class Average':>15}")
    print("-" * 58)
    for subject, average in averages.items():
        print(f"{subject:<40}{average:>14.2f}")
    strongest = max(averages, key=averages.get)
    weakest = min(averages, key=averages.get)
    print(f"\nStrongest Subject : {strongest} ({averages[strongest]:.2f})")
    print(f"Weakest Subject   : {weakest} ({averages[weakest]:.2f})")
def ask_analyser(students):
    print_title("ASK THE ANALYSER")
    if not students:
        print("No student records found.")
        return
    questions = [
        "Who is the best performer?",
        "Who is the lowest performer?",
        "What is the average percentage of the class?",
        "Which subject has the highest class average?",
        "Which subject has the lowest class average?",
        "Who scored highest in a subject?",
        "How many students got a particular grade?",
        "How many students scored above a percentage?",
        "What is a student's class rank?",
        "Show complete class ranking.",
    ]
    for number, question in enumerate(questions, start=1):
        print(f"{number}. {question}")
    choice = get_integer("Select a question: ", 1, len(questions))
    if choice == 1:
        ranking = calculate_ranking(students)
        student = ranking[0][2]
        print(
            f"\nBest Performer: {student['name']} - "
            f"{calculate_percentage(student):.2f}%"
        )
    elif choice == 2:
        ranking = calculate_ranking(students)
        student = ranking[-1][2]
        print(
            f"\nLowest Performer: {student['name']} - "
            f"{calculate_percentage(student):.2f}%"
        )
    elif choice == 3:
        average = sum(calculate_percentage(s) for s in students) / len(students)
        print(f"\nClass Average: {average:.2f}%")
    elif choice in (4, 5):
        averages = {}
        for subject in SUBJECTS:
            averages[subject] = sum(
                get_marks(s)[subject] for s in students
            ) / len(students)
        if choice == 4:
            selected = max(averages, key=averages.get)
            label = "Highest"
        else:
            selected = min(averages, key=averages.get)
            label = "Lowest"
        print(f"\n{label} Class Average: {selected} ({averages[selected]:.2f})")
    elif choice == 6:
        print("\nSelect a subject:")
        for number, subject in enumerate(SUBJECTS, start=1):
            print(f"{number}. {subject}")
        subject_choice = get_integer("Subject: ", 1, len(SUBJECTS))
        subject = SUBJECTS[subject_choice - 1]
        student = max(students, key=lambda s: get_marks(s)[subject])
        print(
            f"\nTopper in {subject}: {student['name']} - "
            f"{get_marks(student)[subject]:.2f}"
        )
    elif choice == 7:
        grade = input(
            "Enter grade (A+, A, B+, B, C, D, F): "
        ).strip().upper()
        if grade not in {"A+", "A", "B+", "B", "C", "D", "F"}:
            print("Invalid grade.")
            return
        count = sum(
            generate_grade(calculate_percentage(s)) == grade
            for s in students
        )
        print(f"\nStudents with Grade {grade}: {count}")
    elif choice == 8:
        threshold = get_float("Enter percentage threshold: ", 0, 100)
        matches = [
            s for s in students
            if calculate_percentage(s) > threshold
        ]
        print(f"\nStudents scoring above {threshold:.2f}%: {len(matches)}")
        for student in matches:
            print(
                f"- {student['name']}: "
                f"{calculate_percentage(student):.2f}%"
            )
    elif choice == 9:
        result = search_student(students)
        if result is None:
            return
        _, selected_student = result
        ranking = calculate_ranking(students)
        for rank, _, student in ranking:
            if student["enrollment"] == selected_student["enrollment"]:
                print(
                    f"\n{student['name']} is ranked #{rank} "
                    f"with {calculate_percentage(student):.2f}%."
                )
                break
    elif choice == 10:
        show_ranking(students)
def report_card(students):
    result = search_student(students)
    if result is None:
        return
    _, student = result
    ranking = calculate_ranking(students)
    rank = next(
        rank
        for rank, _, ranked_student in ranking
        if ranked_student["enrollment"] == student["enrollment"]
    )
    percentage = calculate_percentage(student)
    grade = generate_grade(percentage)
    print_title("STUDENT REPORT CARD")
    print("BENNETT UNIVERSITY")
    print("School of Computer Science Engineering and Technology")
    print("-" * 72)
    print("\nSTUDENT PROFILE")
    print(f"Student Name       : {student['name']}")
    print(f"Enrollment Number  : {student['enrollment']}")
    print(f"Batch              : {student['batch']}")
    print(f"Section            : {student['section']}")
    print(f"Semester           : {student['semester']}")
    print(f"Height             : {student['height']} cm")
    print("\nACADEMIC PERFORMANCE")
    print(f"{'Subject':<42}{'Marks':>12}")
    print("-" * 56)
    marks = get_marks(student)
    for subject in SUBJECTS:
        print(f"{subject:<42}{marks[subject]:>12.2f}")
    print("-" * 56)
    print(f"{'Total':<42}{calculate_total(student):>12.2f}")
    print(f"{'Average':<42}{calculate_average(student):>12.2f}")
    print(f"{'Percentage':<42}{percentage:>11.2f}%")
    print(f"{'Grade':<42}{grade:>12}")
    print(f"{'Class Rank':<42}{rank:>12}")
    print(f"\nPerformance Remark: {performance_remark(percentage)}")
def display_search_result(students):
    result = search_student(students)
    if result:
        _, student = result
        print("\nStudent found:")
        display_student_basic(student)


def main():
    students = load_students()
    actions = {
        1: add_student, 2: view_all_students, 3: display_search_result,
        4: update_student, 5: delete_student, 6: show_performance,
        7: show_ranking, 8: subject_analysis, 9: ask_analyser,
        10: report_card
    }

    while True:
        print_title("STUDENT PERFORMANCE ANALYSER & ACADEMIC INSIGHTS SYSTEM")
        print(f"Records loaded: {len(students)}")
        print(f"Data file: {CSV_FILE}")
        print("\n1. Add Student\n2. View All Students\n3. Search Student")
        print("4. Update Student\n5. Delete Student\n6. Performance Analysis")
        print("7. Class Ranking\n8. Subject Analysis\n9. Ask the Analyser")
        print("10. Student Report Card\n11. Exit")
        choice = get_integer("Enter your choice: ", 1, 11)

        if choice == 11:
            save_students(students)
            print("\nThank you for using the Student Performance Analyser.")
            print("Program closed.")
            break

        actions[choice](students)
        pause()


if __name__ == "__main__":
    main()
