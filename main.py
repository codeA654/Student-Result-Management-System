from importlib import import_module

# Flask
flask = import_module("flask")
Flask = flask.Flask
render_template = flask.render_template
request = flask.request
redirect = flask.redirect
url_for = flask.url_for

# MySQL
mysql_connector = import_module("mysql.connector")


app = Flask(__name__)


# ============================================================
# DATABASE CONNECTION
# ============================================================

db = mysql_connector.connect(
    host="localhost",
    user="root",
    password="Shreya@LOVE1",   # <-- PUT YOUR MYSQL PASSWORD HERE
    database="srms"
)


# ============================================================
# HOME / LOGIN PAGE
# ============================================================

@app.route("/")
def home():
    return render_template("login.html")


# ============================================================
# FACULTY LOGIN
# ============================================================

@app.route("/login", methods=["POST"])
def login():

    teacher_id = (
        request.form.get("teacher_id")
        or request.form.get("teacherId")
        or request.form.get("email")
    )

    password = request.form.get("password")

    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT faculty_id
        FROM faculty_accounts
        WHERE faculty_id = %s
          AND password = %s
    """, (teacher_id, password))

    faculty = cursor.fetchone()
    cursor.close()

    if not faculty:
        return "Invalid Faculty ID or Password", 401

    return redirect(url_for(
        "dashboard",
        faculty_id=faculty["faculty_id"]
    ))

# ============================================================
# FACULTY DASHBOARD
# ============================================================

@app.route("/dashboard")
@app.route("/faculty-profile/<faculty_id>")
def faculty_profile(faculty_id):

    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            faculty_id,
            name,
            designation,
            department,
            email,
            phone,
            specialization,
            joining_date,
            office_room,
            courses
        FROM faculty
        WHERE faculty_id = %s
    """, (faculty_id,))

    faculty = cursor.fetchone()

    cursor.close()

    if not faculty:
        return "Faculty not found", 404

    # Generate initials
    name_parts = faculty["name"].replace("Dr. ", "").split()

    faculty_initials = "".join(
        part[0].upper()
        for part in name_parts[:2]
    )

    # Convert courses string into a list
    courses = [
        course.strip()
        for course in faculty["courses"].split(",")
        if course.strip()
    ]

    return render_template(
        "faculty_profile.html",
        faculty=faculty,
        faculty_initials=faculty_initials,
        courses=courses
    )

@app.route("/faculty-dashboard")
def dashboard():

    faculty_id = request.args.get("faculty_id")

    if not faculty_id:
        return "Faculty ID missing", 400

    cursor = db.cursor(dictionary=True)

    # Faculty information
    cursor.execute("""
        SELECT faculty_id, name
        FROM faculty
        WHERE faculty_id = %s
    """, (faculty_id,))

    faculty = cursor.fetchone()

    if not faculty:
        cursor.close()
        return "Faculty not found", 404

    # Student count
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM students
    """)
    total_students = cursor.fetchone()["total"]

    # Results count
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM results
    """)
    total_results = cursor.fetchone()["total"]

    # Class average
    cursor.execute("""
        SELECT
            COALESCE(
                ROUND(
                    SUM(marks) / NULLIF(SUM(max_marks), 0) * 100,
                    1
                ),
                0
            ) AS average
        FROM results
    """)

    class_average = float(
        cursor.fetchone()["average"] or 0
    )

    # Student performance
    cursor.execute("""
        SELECT
            s.student_id,
            s.name,
            s.roll_no,
            s.class,
            COUNT(r.subject) AS result_count,
            COALESCE(
                ROUND(
                    SUM(r.marks) /
                    NULLIF(SUM(r.max_marks), 0) * 100,
                    1
                ),
                0
            ) AS average
        FROM students s
        LEFT JOIN results r
            ON s.student_id = r.student_id
        GROUP BY
            s.student_id,
            s.name,
            s.roll_no,
            s.class
        ORDER BY s.student_id
    """)

    students = cursor.fetchall()

    # Convert averages to float
    for student in students:
        student["average"] = float(
            student["average"] or 0
        )

    strong_students = sum(
        1 for s in students if s["average"] >= 75
    )

    attention_students = sum(
        1 for s in students if s["average"] < 50
    )

    cursor.close()

    # Faculty initials
    faculty_initials = ""

    if faculty:
        name_parts = faculty["name"].replace("Dr. ", "").split()

        faculty_initials = "".join(
            part[0].upper()
            for part in name_parts[:2]
        )

    return render_template(
        "faculty_dashboard.html",
        faculty=faculty,
        faculty_initials=faculty_initials,
        students=students,
        total_students=total_students,
        total_results=total_results,
        class_average=class_average,
        strong_students=strong_students,
        attention_students=attention_students
    )


    # -----------------------------
    # Total students
    # -----------------------------

    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM students
    """)

    total_students = cursor.fetchone()["total"]


    # -----------------------------
    # Total result entries
    # -----------------------------

    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM results
    """)

    total_results = cursor.fetchone()["total"]


    # -----------------------------
    # Overall class average
    # -----------------------------

    cursor.execute("""
        SELECT
            COALESCE(
                ROUND(
                    SUM(marks) / NULLIF(SUM(max_marks), 0) * 100,
                    1
                ),
                0
            ) AS average
        FROM results
    """)

    class_average = cursor.fetchone()["average"]


    # -----------------------------
    # Student performance
    # -----------------------------

    cursor.execute("""
        SELECT
            s.student_id,
            s.name,
            s.roll_no,
            s.class,

            COUNT(r.result_id) AS result_count,

            COALESCE(
                ROUND(
                    SUM(r.marks) /
                    NULLIF(SUM(r.max_marks), 0) * 100,
                    1
                ),
                0
            ) AS average

        FROM students s

        LEFT JOIN results r
            ON s.student_id = r.student_id

        GROUP BY
            s.student_id,
            s.name,
            s.roll_no,
            s.class

        ORDER BY s.student_id
    """)

    students = cursor.fetchall()

    cursor.close()


    # -----------------------------
    # Faculty initials
    # -----------------------------

    name_parts = faculty["name"].replace("Dr. ", "").split()

    faculty_initials = "".join(
        part[0].upper()
        for part in name_parts[:2]
    )


    # -----------------------------
    # Courses
    # -----------------------------

    courses = [
        course.strip()
        for course in faculty["courses"].split(",")
        if course.strip()
    ]


    return render_template(
        "faculty_dashboard.html",
        faculty=faculty,
        faculty_initials=faculty_initials,
        courses=courses,
        students=students,
        total_students=total_students,
        total_results=total_results,
        class_average=class_average
    )

# ============================================================
# STUDENT LOGIN
# ============================================================

@app.route("/student_login", methods=["POST"])
def student_login():

    roll_no = request.form.get("rollNumber")
    password = request.form.get("password")

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT
            students.student_id,
            students.roll_no,
            students.name,
            students.class
        FROM students
        JOIN student_accounts
            ON students.student_id = student_accounts.student_id
        WHERE students.roll_no = %s
          AND student_accounts.password = %s
    """

    cursor.execute(query, (roll_no, password))
    student = cursor.fetchone()

    cursor.close()

    if not student:
        return "Invalid Roll Number or Password", 401

    # Login successful → open student's result page
    return redirect(
        url_for(
            "student_result",
            student_id=student["student_id"]
        )
    )


# ============================================================
# STUDENT RESULT PAGE
# ============================================================

@app.route("/student/<int:student_id>")
def student_result(student_id):

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT
            students.student_id,
            students.name,
            students.roll_no,
            students.class,
            results.subject,
            results.marks,
            results.max_marks
        FROM students
        LEFT JOIN results
            ON students.student_id = results.student_id
        WHERE students.student_id = %s
    """

    cursor.execute(query, (student_id,))
    results = cursor.fetchall()

    cursor.close()

    if not results:
        return "Student not found", 404

    # Student information
    student = {
        "id": results[0]["student_id"],
        "name": results[0]["name"],
        "roll_no": results[0]["roll_no"],
        "roll_number": results[0]["roll_no"],
        "class": results[0]["class"]
    }

    # Create initials
    name_parts = student["name"].split()

    student["initials"] = "".join(
        part[0].upper()
        for part in name_parts[:2]
    )

    # Only keep actual result rows
    valid_results = [
        r for r in results
        if r["subject"] is not None
    ]

    # Marks calculation
    total_marks = sum(
        r["marks"] for r in valid_results
    )

    max_marks = sum(
        r["max_marks"] for r in valid_results
    )

    percentage = (
        round((total_marks / max_marks) * 100, 1)
        if max_marks > 0
        else 0
    )

    return render_template(
        "student_result.html",
        student=student,
        results=valid_results,
        total_marks=total_marks,
        max_marks=max_marks,
        percentage=percentage,
        student_id=student_id
    )


# ============================================================
# STUDENT RESULT PAGE - COMPATIBILITY ENDPOINT
# ============================================================
# Your student_profile.html currently uses:
# url_for('student_result_page')
#
# This keeps that link working.

@app.route("/student-result/<int:student_id>")
def student_result_page(student_id):

    return redirect(
        url_for(
            "student_result",
            student_id=student_id
        )
    )


# ============================================================
# STUDENT PROFILE PAGE
# ============================================================

@app.route("/student_profile/<int:student_id>")
def student_profile(student_id):

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT
            student_id,
            roll_no,
            name,
            class
        FROM students
        WHERE student_id = %s
    """

    cursor.execute(query, (student_id,))
    student = cursor.fetchone()

    cursor.close()

    if not student:
        return "Student not found", 404

    # --------------------------------------------------------
    # Prepare student data for student_profile.html
    # --------------------------------------------------------

    student["id"] = student["student_id"]

    student["roll_number"] = student["roll_no"]

    name_parts = student["name"].split()

    student["initials"] = "".join(
        part[0].upper()
        for part in name_parts[:2]
    )

    student["program"] = (
        "B.Tech Computer Science & Engineering"
    )

    student["batch"] = "2024–28"

    student["status"] = "Active"

    student["enrolled_since"] = "August 2024"


    # --------------------------------------------------------
    # Academic details
    # --------------------------------------------------------

    academic_fields = [

        {
            "label": "Roll Number",
            "value": student["roll_no"],
            "muted": False
        },

        {
            "label": "Class",
            "value": student["class"],
            "muted": False
        },

        {
            "label": "Program",
            "value": student["program"],
            "muted": False
        },

        {
            "label": "Batch",
            "value": student["batch"],
            "muted": False
        }

    ]


    # --------------------------------------------------------
    # Personal details
    # --------------------------------------------------------

    personal_fields = [

        {
            "label": "Email",
            "value": "Not provided",
            "muted": True
        },

        {
            "label": "Phone",
            "value": "Not provided",
            "muted": True
        }

    ]


    # --------------------------------------------------------
    # Guardian details
    # --------------------------------------------------------

    guardian_fields = [

        {
            "label": "Guardian Name",
            "value": "Not provided",
            "muted": True
        },

        {
            "label": "Relation",
            "value": "Not provided",
            "muted": True
        },

        {
            "label": "Contact Number",
            "value": "Not provided",
            "muted": True
        }

    ]


    return render_template(
        "student_profile.html",
        student=student,
        academic_fields=academic_fields,
        personal_fields=personal_fields,
        guardian_fields=guardian_fields
    )


# ============================================================
# GUARDIAN UPDATE REQUEST
# ============================================================

@app.route("/api/guardian-update-request", methods=["POST"])
def guardian_update_request():

    data = request.get_json()

    if not data:
        return {
            "error": "Invalid request"
        }, 400

    student_id = data.get("student_id")
    field_name = data.get("field_name")
    requested_value = data.get("requested_value")
    note = data.get("note", "")

    if not student_id or not field_name or not requested_value:
        return {
            "error": "Required fields are missing"
        }, 400

    cursor = db.cursor()

    query = """
        INSERT INTO guardian_update_requests
        (
            student_id,
            field_name,
            requested_value,
            note
        )
        VALUES (%s, %s, %s, %s)
    """

    try:

        cursor.execute(
            query,
            (
                student_id,
                field_name,
                requested_value,
                note
            )
        )

        db.commit()

        cursor.close()

        return {
            "message": "Request submitted successfully"
        }, 200

    except Exception as e:

        db.rollback()

        cursor.close()

        return {
            "error": str(e)
        }, 500


# ============================================================
# RUN SERVER
# ============================================================

if __name__ == "__main__":
    app.run(debug=True)