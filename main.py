
import customtkinter as ctk
from tkinter import ttk, messagebox
import json
import os

# =========================
# APPLICATION SETTINGS
# =========================

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

USERNAME = "SMS"
PASSWORD = "12345"

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "students.json")

students = []

app = None
dashboard = None
tree = None
entries = {}


# =========================
# DATABASE / JSON FUNCTIONS
# =========================

def load_students():
    global students

    if not os.path.exists(DATA_FILE):
        students = []
        return

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        students = data if isinstance(data, list) else []

        for student in students:
            if "courses" not in student:
                student["courses"] = []

    except (json.JSONDecodeError, OSError):
        students = []


def save_students():
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            json.dump(students, file, indent=4)
    except OSError as error:
        messagebox.showerror("File Error", str(error))


def find_student(student_id):
    for student in students:
        if str(student.get("student_id", "")) == str(student_id):
            return student
    return None


# =========================
# RESULT CALCULATIONS
# =========================

def average_for(student):
    courses = student.get("courses", [])

    if not courses:
        return 0

    total = sum(float(course["score"]) for course in courses)
    return total / len(courses)


def grade_for(score):
    if score >= 90:
        return "A"
    elif score >= 80:
        return "B"
    elif score >= 70:
        return "C"
    elif score >= 60:
        return "D"
    elif score >= 50:
        return "E"
    else:
        return "F"


def status_for(score):
    return "Pass" if score >= 50 else "Fail"


# =========================
# LOGIN WINDOW
# =========================

def show_login():
    global app

    app = ctk.CTk()
    app.title("Student Management System - Login")
    app.geometry("450x500")
    app.resizable(False, False)

    app.protocol("WM_DELETE_WINDOW", app.destroy)

    main_frame = ctk.CTkFrame(app, corner_radius=15)
    main_frame.pack(fill="both", expand=True, padx=35, pady=35)

    ctk.CTkLabel(
        main_frame,
        text="STUDENT MANAGEMENT",
        font=("Arial", 23, "bold")
    ).pack(pady=(35, 5))

    ctk.CTkLabel(
        main_frame,
        text="SYSTEM LOGIN",
        font=("Arial", 16)
    ).pack(pady=(0, 25))

    ctk.CTkLabel(
        main_frame,
        text="Username",
        font=("Arial", 14)
    ).pack(anchor="w", padx=35)

    username_entry = ctk.CTkEntry(
        main_frame,
        width=300,
        height=40,
        placeholder_text="Enter username"
    )
    username_entry.pack(pady=(5, 15))

    ctk.CTkLabel(
        main_frame,
        text="Password",
        font=("Arial", 14)
    ).pack(anchor="w", padx=35)

    password_entry = ctk.CTkEntry(
        main_frame,
        width=300,
        height=40,
        placeholder_text="Enter password",
        show="*"
    )
    password_entry.pack(pady=(5, 20))

    def login():
        username = username_entry.get().strip()
        password = password_entry.get()

        if username == USERNAME and password == PASSWORD:
            open_dashboard()
        else:
            messagebox.showerror(
                "Login Failed",
                "Incorrect username or password."
            )

    ctk.CTkButton(
        main_frame,
        text="LOGIN",
        width=300,
        height=40,
        command=login
    ).pack(pady=10)

    ctk.CTkLabel(
        main_frame,
        text="Username: SMS     Password: 12345",
        font=("Arial", 12),
        text_color="gray"
    ).pack(pady=15)

    password_entry.bind("<Return>", lambda event: login())

    app.mainloop()


# =========================
# DASHBOARD
# =========================

def open_dashboard():
    global dashboard, tree, entries

    app.withdraw()

    dashboard = ctk.CTkToplevel(app)
    dashboard.title("Student Management System")
    dashboard.geometry("1350x800")
    dashboard.minsize(1050, 650)

    dashboard.protocol("WM_DELETE_WINDOW", app.destroy)

    # MAIN LAYOUT

    sidebar = ctk.CTkFrame(
        dashboard,
        width=220,
        corner_radius=0
    )
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    content = ctk.CTkFrame(
        dashboard,
        corner_radius=0,
        fg_color="#F3F6FA"
    )
    content.pack(side="right", fill="both", expand=True)

    # SIDEBAR

    ctk.CTkLabel(
        sidebar,
        text="STUDENT\nMANAGEMENT",
        font=("Arial", 22, "bold")
    ).pack(pady=(35, 40))

    ctk.CTkButton(
        sidebar,
        text="Student Records",
        height=45,
        command=lambda: show_records()
    ).pack(fill="x", padx=15, pady=8)

    ctk.CTkButton(
        sidebar,
        text="Manage Courses",
        height=45,
        command=lambda: manage_scores()
    ).pack(fill="x", padx=15, pady=8)

    ctk.CTkButton(
        sidebar,
        text="Logout",
        height=45,
        fg_color="#C0392B",
        hover_color="#922B21",
        command=lambda: logout()
    ).pack(side="bottom", fill="x", padx=15, pady=25)

    # DASHBOARD TITLE

    ctk.CTkLabel(
        content,
        text="Student Management Dashboard",
        font=("Arial", 27, "bold"),
        text_color="#243447"
    ).pack(anchor="w", padx=25, pady=(20, 10))

    # STATISTICS

    stats_frame = ctk.CTkFrame(content, fg_color="transparent")
    stats_frame.pack(fill="x", padx=20, pady=10)

    total_students_label = ctk.CTkLabel(
        stats_frame,
        text="Total Students: 0",
        font=("Arial", 17, "bold"),
        fg_color="#DCEBFA",
        corner_radius=10,
        height=70
    )
    total_students_label.pack(side="left", fill="x", expand=True, padx=5)

    total_departments_label = ctk.CTkLabel(
        stats_frame,
        text="Total Departments: 0",
        font=("Arial", 17, "bold"),
        fg_color="#DCEBFA",
        corner_radius=10,
        height=70
    )
    total_departments_label.pack(side="left", fill="x", expand=True, padx=5)

    # MAIN BODY

    body = ctk.CTkFrame(content, fg_color="transparent")
    body.pack(fill="both", expand=True, padx=20, pady=10)

    # STUDENT FORM

    form_frame = ctk.CTkFrame(body, width=300)
    form_frame.pack(side="left", fill="y", padx=(0, 10))
    form_frame.pack_propagate(False)

    ctk.CTkLabel(
        form_frame,
        text="Student Information",
        font=("Arial", 20, "bold")
    ).pack(pady=15)

    field_names = [
        "Student ID",
        "Name",
        "Age",
        "Phone",
        "Email",
        "Department",
        "Year"
    ]

    entries = {}

    for field in field_names:
        ctk.CTkLabel(
            form_frame,
            text=field,
            font=("Arial", 13)
        ).pack(anchor="w", padx=15, pady=(5, 0))

        entry = ctk.CTkEntry(
            form_frame,
            height=32,
            placeholder_text="Enter " + field
        )
        entry.pack(fill="x", padx=15, pady=3)

        entries[field] = entry

    # FORM BUTTONS

    button_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
    button_frame.pack(fill="x", padx=10, pady=15)

    ctk.CTkButton(
        button_frame,
        text="Add",
        width=115,
        command=lambda: add_student()
    ).grid(row=0, column=0, padx=5, pady=5)

    ctk.CTkButton(
        button_frame,
        text="Update",
        width=115,
        command=lambda: update_student()
    ).grid(row=0, column=1, padx=5, pady=5)

    ctk.CTkButton(
        button_frame,
        text="Delete",
        width=115,
        fg_color="#C0392B",
        hover_color="#922B21",
        command=lambda: delete_student()
    ).grid(row=1, column=0, padx=5, pady=5)

    ctk.CTkButton(
        button_frame,
        text="Clear",
        width=115,
        fg_color="gray",
        command=lambda: clear_form()
    ).grid(row=1, column=1, padx=5, pady=5)

    # TABLE AREA

    table_frame = ctk.CTkFrame(body)
    table_frame.pack(side="right", fill="both", expand=True)

    ctk.CTkLabel(
        table_frame,
        text="Student Records",
        font=("Arial", 20, "bold")
    ).pack(pady=12)

    # SEARCH

    search_frame = ctk.CTkFrame(
        table_frame,
        fg_color="transparent"
    )
    search_frame.pack(fill="x", padx=10, pady=5)

    search_entry = ctk.CTkEntry(
        search_frame,
        placeholder_text="Search by ID, name or department",
        height=35
    )
    search_entry.pack(side="left", fill="x", expand=True, padx=5)

    # TABLE

    columns = (
        "ID", "Name", "Age", "Phone", "Email",
        "Department", "Year", "Average", "Grade", "Status"
    )

    style = ttk.Style()
    style.configure(
        "Treeview",
        rowheight=28,
        font=("Arial", 10)
    )
    style.configure(
        "Treeview.Heading",
        font=("Arial", 10, "bold")
    )

    table_container = ctk.CTkFrame(table_frame)
    table_container.pack(fill="both", expand=True, padx=10, pady=10)

    tree = ttk.Treeview(
        table_container,
        columns=columns,
        show="headings"
    )

    for column in columns:
        tree.heading(column, text=column)
        tree.column(column, width=100, minwidth=70)

    tree.column("ID", width=70)
    tree.column("Name", width=120)
    tree.column("Email", width=150)

    vertical_scroll = ttk.Scrollbar(
        table_container,
        orient="vertical",
        command=tree.yview
    )

    horizontal_scroll = ttk.Scrollbar(
        table_container,
        orient="horizontal",
        command=tree.xview
    )

    tree.configure(
        yscrollcommand=vertical_scroll.set,
        xscrollcommand=horizontal_scroll.set
    )

    tree.pack(side="top", fill="both", expand=True)
    vertical_scroll.pack(side="right", fill="y")
    horizontal_scroll.pack(side="bottom", fill="x")

    tree.bind(
        "<<TreeviewSelect>>",
        lambda event: select_student()
    )

    ctk.CTkButton(
        search_frame,
        text="Search",
        width=90,
        command=lambda: search_students()
    ).pack(side="left", padx=5)

    ctk.CTkButton(
        search_frame,
        text="Show All",
        width=90,
        command=lambda: refresh_table()
    ).pack(side="left", padx=5)

    # =========================
    # DASHBOARD FUNCTIONS
    # =========================

    def update_statistics():
        total_students_label.configure(
            text=f"Total Students: {len(students)}"
        )

        departments = {
            student.get("department", "").strip()
            for student in students
            if student.get("department", "").strip()
        }

        total_departments_label.configure(
            text=f"Total Departments: {len(departments)}"
        )

    def refresh_table(data=None):
        for item in tree.get_children():
            tree.delete(item)

        records = students if data is None else data

        for student in records:
            average = average_for(student)

            tree.insert(
                "",
                "end",
                values=(
                    student.get("student_id", ""),
                    student.get("name", ""),
                    student.get("age", ""),
                    student.get("phone", ""),
                    student.get("email", ""),
                    student.get("department", ""),
                    student.get("year", ""),
                    f"{average:.2f}",
                    grade_for(average),
                    status_for(average)
                )
            )

        update_statistics()

    def get_form_data():
        return {
            "student_id": entries["Student ID"].get().strip(),
            "name": entries["Name"].get().strip(),
            "age": entries["Age"].get().strip(),
            "phone": entries["Phone"].get().strip(),
            "email": entries["Email"].get().strip(),
            "department": entries["Department"].get().strip(),
            "year": entries["Year"].get().strip()
        }

    def validate_student(data):
        required = [
            "student_id", "name", "age",
            "phone", "email", "department", "year"
        ]

        for field in required:
            if not data[field]:
                messagebox.showwarning(
                    "Missing Information",
                    "Please fill in all student fields."
                )
                return False

        try:
            age = int(data["age"])
            year = int(data["year"])

            if age <= 0 or year <= 0:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "Invalid Input",
                "Age and Year must be positive whole numbers."
            )
            return False

        data["age"] = age
        data["year"] = year

        return True

    def clear_form():
        for entry in entries.values():
            entry.delete(0, "end")

        for item in tree.selection():
            tree.selection_remove(item)

    def add_student():
        data = get_form_data()

        if not validate_student(data):
            return

        if find_student(data["student_id"]):
            messagebox.showerror(
                "Duplicate ID",
                "This student ID already exists."
            )
            return

        data["courses"] = []

        students.append(data)
        save_students()
        refresh_table()
        clear_form()

        messagebox.showinfo(
            "Success",
            "Student added successfully."
        )

    def select_student():
        selected = tree.selection()

        if not selected:
            return

        values = tree.item(selected[0], "values")

        if not values:
            return

        student = find_student(values[0])

        if not student:
            return

        clear_entries_only()

        entries["Student ID"].insert(0, student.get("student_id", ""))
        entries["Name"].insert(0, student.get("name", ""))
        entries["Age"].insert(0, str(student.get("age", "")))
        entries["Phone"].insert(0, student.get("phone", ""))
        entries["Email"].insert(0, student.get("email", ""))
        entries["Department"].insert(0, student.get("department", ""))
        entries["Year"].insert(0, str(student.get("year", "")))

    def clear_entries_only():
        for entry in entries.values():
            entry.delete(0, "end")

    def update_student():
        data = get_form_data()

        if not validate_student(data):
            return

        student = find_student(data["student_id"])

        if not student:
            messagebox.showerror(
                "Not Found",
                "Student ID not found."
            )
            return

        student["name"] = data["name"]
        student["age"] = data["age"]
        student["phone"] = data["phone"]
        student["email"] = data["email"]
        student["department"] = data["department"]
        student["year"] = data["year"]

        save_students()
        refresh_table()
        clear_form()

        messagebox.showinfo(
            "Success",
            "Student updated successfully."
        )

    def delete_student():
        student_id = entries["Student ID"].get().strip()

        if not student_id:
            messagebox.showwarning(
                "Select Student",
                "Please select a student first."
            )
            return

        student = find_student(student_id)

        if not student:
            messagebox.showerror(
                "Not Found",
                "Student not found."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Delete student {student['name']} and their courses?"
        )

        if confirm:
            students.remove(student)
            save_students()
            refresh_table()
            clear_form()

            messagebox.showinfo(
                "Success",
                "Student deleted successfully."
            )

    def search_students():
        keyword = search_entry.get().strip().lower()

        if not keyword:
            refresh_table()
            return

        results = []

        for student in students:
            if (
                keyword in str(student.get("student_id", "")).lower()
                or keyword in str(student.get("name", "")).lower()
                or keyword in str(student.get("department", "")).lower()
            ):
                results.append(student)

        refresh_table(results)

    # =========================
    # COURSE MANAGEMENT
    # =========================

    def manage_scores():
        student_id = entries["Student ID"].get().strip()

        if not student_id:
            messagebox.showwarning(
                "Select Student",
                "Please select a student from the table first."
            )
            return

        student = find_student(student_id)

        if not student:
            messagebox.showerror(
                "Not Found",
                "Student not found."
            )
            return

        window = ctk.CTkToplevel(dashboard)
        window.title("Manage Student Courses")
        window.geometry("750x600")
        window.transient(dashboard)

        window.grab_set()

        ctk.CTkLabel(
            window,
            text=f"Course Management - {student['name']}",
            font=("Arial", 22, "bold")
        ).pack(pady=15)

        # COURSE FORM

        course_frame = ctk.CTkFrame(window)
        course_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(
            course_frame,
            text="Course Name"
        ).grid(row=0, column=0, padx=10, pady=10)

        course_entry = ctk.CTkEntry(
            course_frame,
            width=200,
            placeholder_text="Enter course name"
        )
        course_entry.grid(row=0, column=1, padx=10, pady=10)

        ctk.CTkLabel(
            course_frame,
            text="Score"
        ).grid(row=1, column=0, padx=10, pady=10)

        score_entry = ctk.CTkEntry(
            course_frame,
            width=200,
            placeholder_text="Enter score (0-100)"
        )
        score_entry.grid(row=1, column=1, padx=10, pady=10)

        # COURSE TABLE

        course_table_frame = ctk.CTkFrame(window)
        course_table_frame.pack(fill="both", expand=True, padx=20, pady=10)

        course_columns = ("Course", "Score", "Grade", "Status")

        course_tree = ttk.Treeview(
            course_table_frame,
            columns=course_columns,
            show="headings",
            height=8
        )

        for column in course_columns:
            course_tree.heading(column, text=column)
            course_tree.column(column, width=130, anchor="center")

        course_tree.pack(fill="both", expand=True, padx=10, pady=10)

        # STUDENT RESULT SUMMARY

        summary_label = ctk.CTkLabel(
            window,
            text="",
            font=("Arial", 15, "bold")
        )
        summary_label.pack(pady=10)

        def refresh_courses():
            for item in course_tree.get_children():
                course_tree.delete(item)

            for course in student.get("courses", []):
                score = float(course["score"])

                course_tree.insert(
                    "",
                    "end",
                    values=(
                        course["course_name"],
                        score,
                        grade_for(score),
                        status_for(score)
                    )
                )

            average = average_for(student)

            summary_label.configure(
                text=(
                    f"Average: {average:.2f}   "
                    f"Grade: {grade_for(average)}   "
                    f"Status: {status_for(average)}"
                )
            )

            save_students()
            refresh_table()

        def select_course():
            selected = course_tree.selection()

            if not selected:
                return

            values = course_tree.item(selected[0], "values")

            course_entry.delete(0, "end")
            score_entry.delete(0, "end")

            course_entry.insert(0, values[0])
            score_entry.insert(0, str(values[1]))

        course_tree.bind(
            "<<TreeviewSelect>>",
            lambda event: select_course()
        )

        def get_course_data():
            course_name = course_entry.get().strip()
            score_text = score_entry.get().strip()

            if not course_name or not score_text:
                messagebox.showwarning(
                    "Missing Information",
                    "Enter both course name and score.",
                    parent=window
                )
                return None

            try:
                score = float(score_text)

                if not 0 <= score <= 100:
                    raise ValueError

            except ValueError:
                messagebox.showerror(
                    "Invalid Score",
                    "Score must be a number between 0 and 100.",
                    parent=window
                )
                return None

            return course_name, score

        def add_course():
            result = get_course_data()

            if result is None:
                return

            course_name, score = result

            for course in student["courses"]:
                if course["course_name"].lower() == course_name.lower():
                    messagebox.showerror(
                        "Duplicate Course",
                        "This course already exists. Use Update instead.",
                        parent=window
                    )
                    return

            student["courses"].append({
                "course_name": course_name,
                "score": score
            })

            refresh_courses()

            course_entry.delete(0, "end")
            score_entry.delete(0, "end")

            messagebox.showinfo(
                "Success",
                "Course added successfully.",
                parent=window
            )

        def update_course():
            selected = course_tree.selection()

            if not selected:
                messagebox.showwarning(
                    "Select Course",
                    "Select a course first.",
                    parent=window
                )
                return

            result = get_course_data()

            if result is None:
                return

            course_name, score = result

            old_values = course_tree.item(selected[0], "values")
            old_name = old_values[0]

            for course in student["courses"]:
                if (
                    course["course_name"].lower() == course_name.lower()
                    and course["course_name"].lower() != old_name.lower()
                ):
                    messagebox.showerror(
                        "Duplicate Course",
                        "Another course already has this name.",
                        parent=window
                    )
                    return

            for course in student["courses"]:
                if course["course_name"] == old_name:
                    course["course_name"] = course_name
                    course["score"] = score
                    break

            refresh_courses()

            messagebox.showinfo(
                "Success",
                "Course updated successfully.",
                parent=window
            )

        def delete_course():
            selected = course_tree.selection()

            if not selected:
                messagebox.showwarning(
                    "Select Course",
                    "Select a course first.",
                    parent=window
                )
                return

            values = course_tree.item(selected[0], "values")
            course_name = values[0]

            confirm = messagebox.askyesno(
                "Confirm Delete",
                f"Delete course {course_name}?",
                parent=window
            )

            if confirm:
                student["courses"] = [
                    course
                    for course in student["courses"]
                    if course["course_name"] != course_name
                ]

                refresh_courses()

                course_entry.delete(0, "end")
                score_entry.delete(0, "end")

        # COURSE BUTTONS

        buttons = ctk.CTkFrame(window, fg_color="transparent")
        buttons.pack(pady=10)

        ctk.CTkButton(
            buttons,
            text="Add Course",
            command=add_course
        ).grid(row=0, column=0, padx=5)

        ctk.CTkButton(
            buttons,
            text="Update Course",
            command=update_course
        ).grid(row=0, column=1, padx=5)

        ctk.CTkButton(
            buttons,
            text="Delete Course",
            fg_color="#C0392B",
            hover_color="#922B21",
            command=delete_course
        ).grid(row=0, column=2, padx=5)

        ctk.CTkButton(
            buttons,
            text="Clear",
            fg_color="gray",
            command=lambda: (
                course_entry.delete(0, "end"),
                score_entry.delete(0, "end")
            )
        ).grid(row=0, column=3, padx=5)

        refresh_courses()

    # =========================
    # NAVIGATION FUNCTIONS
    # =========================

    def show_records():
        refresh_table()

    def logout():
        confirm = messagebox.askyesno(
            "Logout",
            "Are you sure you want to logout?",
            parent=dashboard
        )

        if confirm:
            dashboard.destroy()
            app.deiconify()

    # LOAD DATA INTO TABLE

    refresh_table()


# =========================
# START APPLICATION
# =========================

load_students()
show_login()
