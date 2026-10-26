from importlib import import_module
import time
import time
from werkzeug.security import check_password_hash, generate_password_hash
from flask import flash

# Flask
flask = import_module("flask")
Flask = flask.Flask
render_template = flask.render_template
request = flask.request
redirect = flask.redirect
url_for = flask.url_for
session = flask.session

# MySQL
mysql_connector = import_module("mysql.connector")


app = Flask(__name__)
app.secret_key = "b2d6c4305b6b9013c811b5254c145faf75403fa7f14558e8e19faabb09d4d58d"

# ============================================================
# DATABASE CONNECTION
# ============================================================

db = mysql_connector.connect(
    host="localhost",
    user="root",
    password="ARYAn2005",   # <-- PUT YOUR MYSQL PASSWORD HERE
    database="srms"
)


# ============================================================
# HOME / LOGIN PAGE
# ============================================================

@app.route("/")
def home():
    return render_template("login.html")

# ============================================================
# ADMIN LOGIN
# ============================================================


ADMIN_HOME = "admin_dashboard"
_admin_fails = {}

@app.route("/admin")
def admin_login_page():
    return render_template("admin_login.html")


@app.route("/admin/login", methods=["POST"])
def admin_login():
    ip = request.remote_addr
    fails, locked_until = _admin_fails.get(ip, (0, 0))

    if locked_until > time.time():
        return render_template(
            "admin_login.html",
            error="Too many attempts. Wait a minute and try again."
        ), 429

    admin_id = (request.form.get("admin_id") or "").strip()
    password = request.form.get("password") or ""

    cursor = db.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT admin_id, name, password_hash
            FROM admin_accounts
            WHERE admin_id = %s
        """, (admin_id,))
        admin = cursor.fetchone()
    finally:
        cursor.close()

    if not admin or admin["password_hash"] != password:
        fails += 1
        _admin_fails[ip] = (
            (0, time.time() + 60) if fails >= 5 else (fails, 0)
        )
        return render_template(
            "admin_login.html",
            error="Invalid admin ID or password."
        ), 401

    _admin_fails.pop(ip, None)
    session.clear()
    session["admin_id"] = admin["admin_id"]
    session["admin_name"] = admin["name"]

    return redirect(url_for(ADMIN_HOME))


def require_admin():
    return bool(session.get("admin_id"))



@app.route("/admin/dashboard")
def admin_dashboard():
    if not session.get("admin_id"):
        return redirect(url_for("admin_login_page"))

    cursor = db.cursor(dictionary=True)

    try:
        # Fetch students
        cursor.execute("""
            SELECT *
            FROM students
            ORDER BY student_id
        """)
        students = cursor.fetchall()

        # Fetch faculty and their assigned subjects
        cursor.execute("""
            SELECT
                f.*,
                COUNT(DISTINCT fs.subject_id) AS subject_count,
                GROUP_CONCAT(
                    DISTINCT s.subject_name
                    ORDER BY s.subject_name
                    SEPARATOR ', '
                ) AS subject_names
            FROM faculty f
            LEFT JOIN faculty_subjects fs
                ON fs.faculty_id = f.faculty_id
            LEFT JOIN subjects s
                ON s.subject_id = fs.subject_id
            GROUP BY f.faculty_id
            ORDER BY f.name
        """)
        faculty = cursor.fetchall()

        # Count subjects
        cursor.execute("SELECT COUNT(*) AS total FROM subjects")
        subject_count = cursor.fetchone()["total"]
        
        cursor.execute("""
            SELECT subject_id, subject_code, subject_name,
                   subject_type, credits, semester, department
            FROM subjects
            ORDER BY semester, subject_code
        """)
        subjects = cursor.fetchall()
    
    finally:
        cursor.close()

    return render_template(
    "admin_workplace.html",
    students=students,
    faculty=faculty,
    subject_count=subject_count,
    subjects=subjects
)


# Fields the admin is allowed to update
STUDENT_EDIT_FIELDS = {
    "name", "roll_no", "class", "department", "semester",
    "batch", "section", "email", "phone", "date_of_birth",
    "address", "guardian_name", "guardian_phone"
}

FACULTY_EDIT_FIELDS = {
    "name", "designation", "department", "email", "phone",
    "specialization", "joining_date", "office_room", "courses"
}


@app.route("/admin/api/student/<int:student_id>", methods=["POST"])
def admin_update_student(student_id):
    if not session.get("admin_id"):
        return {"error": "Admin login required"}, 401

    data = request.get_json(silent=True) or {}
    updates = {
        key: value
        for key, value in data.items()
        if key in STUDENT_EDIT_FIELDS
    }

    if not updates or not (updates.get("name") or "").strip():
        return {"error": "Student name is required"}, 400

    for key, value in updates.items():
        if isinstance(value, str):
            updates[key] = value.strip() or None

    if "semester" in updates and updates["semester"] is not None:
        try:
            updates["semester"] = int(updates["semester"])
        except (TypeError, ValueError):
            return {"error": "Semester must be a number"}, 400

    for key in ("date_of_birth",):
        if key in updates and updates[key] == "":
            updates[key] = None

    cursor = db.cursor()
    try:
        cursor.execute(
            "SELECT student_id FROM students WHERE student_id = %s",
            (student_id,)
        )
        if not cursor.fetchone():
            return {"error": "Student not found"}, 404

        columns = ", ".join(
            f"`{column}` = %s" for column in updates
        )
        values = list(updates.values()) + [student_id]

        cursor.execute(
            f"UPDATE students SET {columns} WHERE student_id = %s",
            values
        )
        db.commit()
        return {"ok": True, "message": "Student updated successfully"}

    except Exception as e:
        db.rollback()
        return {"error": str(e)}, 500
    finally:
        cursor.close()


@app.route("/admin/api/faculty/<faculty_id>", methods=["POST"])
def admin_update_faculty(faculty_id):
    if not session.get("admin_id"):
        return {"error": "Admin login required"}, 401

    data = request.get_json(silent=True) or {}
    updates = {
        key: value
        for key, value in data.items()
        if key in FACULTY_EDIT_FIELDS
    }

    if not updates or not (updates.get("name") or "").strip():
        return {"error": "Faculty name is required"}, 400

    for key, value in updates.items():
        if isinstance(value, str):
            updates[key] = value.strip() or None

    cursor = db.cursor()
    try:
        cursor.execute(
            "SELECT faculty_id FROM faculty WHERE faculty_id = %s",
            (faculty_id,)
        )
        if not cursor.fetchone():
            return {"error": "Faculty member not found"}, 404

        columns = ", ".join(
            f"`{column}` = %s" for column in updates
        )
        values = list(updates.values()) + [faculty_id]

        cursor.execute(
            f"UPDATE faculty SET {columns} WHERE faculty_id = %s",
            values
        )
        db.commit()
        return {"ok": True, "message": "Faculty updated successfully"}

    except Exception as e:
        db.rollback()
        return {"error": str(e)}, 500
    finally:
        cursor.close()


@app.route(
    "/admin/student/<int:student_id>/delete",
    methods=["POST"]
)
def admin_student_delete(student_id):
    if not session.get("admin_id"):
        return redirect(url_for("admin_login_page"))

    cursor = db.cursor()
    try:
        cursor.execute(
            "DELETE FROM students WHERE student_id = %s",
            (student_id,)
        )
        db.commit()
        flash("Student deleted successfully.", "ok")
    except Exception:
        db.rollback()
        flash("Could not delete student. Check related database records.", "error")
    finally:
        cursor.close()

    return redirect(url_for("admin_dashboard"))


@app.route(
    "/admin/faculty/<faculty_id>/delete",
    methods=["POST"]
)
def admin_faculty_delete(faculty_id):
    if not session.get("admin_id"):
        return redirect(url_for("admin_login_page"))

    cursor = db.cursor()
    try:
        cursor.execute(
            "DELETE FROM faculty WHERE faculty_id = %s",
            (faculty_id,)
        )
        db.commit()
        flash("Faculty member deleted successfully.", "ok")
    except Exception:
        db.rollback()
        flash("Could not delete faculty member. Check related database records.", "error")
    finally:
        cursor.close()

    return redirect(url_for("admin_dashboard"))

    
@app.route("/admin/api/student", methods=["POST"])
def admin_student_create():
    if not session.get("admin_id"):
        return {"error": "Admin login required"}, 401

    data = request.get_json(silent=True) or {}

    name = (data.get("name") or "").strip()
    roll_no = (data.get("roll_no") or "").strip()
    password = data.get("password") or ""

    if not name or not roll_no or len(password) < 6:
        return {
            "error": "Name, roll number, and a password of at least 6 characters are required."
        }, 400

    fields = [
        "name", "roll_no", "class", "department", "semester",
        "batch", "section", "email", "phone", "date_of_birth",
        "address", "guardian_name", "guardian_phone"
    ]

    values = []
    for field in fields:
        value = data.get(field)
        if isinstance(value, str):
            value = value.strip() or None
        values.append(value)

    try:
        if values[4] is not None:
            values[4] = int(values[4])
    except (TypeError, ValueError):
        return {"error": "Semester must be a number."}, 400

    cursor = db.cursor()
    try:
        columns = ", ".join(
            "`class`" if field == "class" else f"`{field}`"
            for field in fields
        )
        placeholders = ", ".join(["%s"] * len(fields))

        cursor.execute(
            f"INSERT INTO students ({columns}) VALUES ({placeholders})",
            values
        )
        student_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO student_accounts (student_id, password)
            VALUES (%s, %s)
        """, (student_id, password))

        db.commit()
        return {"ok": True, "message": "Student added successfully."}, 201

    except Exception as e:
        db.rollback()
        return {
            "error": "Could not add student. Check that the roll number is unique and the database schema matches."
        }, 400
    finally:
        cursor.close()


@app.route("/admin/subjects/create", methods=["POST"])
def admin_subject_create():
    if not session.get("admin_id"):
        return redirect(url_for("admin_login_page"))

    subject_code = (request.form.get("subject_code") or "").strip()
    subject_name = (request.form.get("subject_name") or "").strip()
    subject_type = (request.form.get("subject_type") or "").strip()
    department = (request.form.get("department") or "").strip()

    try:
        credits = int(request.form.get("credits", "3"))
        semester = int(request.form.get("semester", "1"))

        if (
            not subject_code or not subject_name or not department
            or subject_type not in ("Theory", "Practical")
            or not 0 <= credits <= 20
            or not 1 <= semester <= 12
        ):
            raise ValueError()

        cursor = db.cursor()
        try:
            cursor.execute("""
                INSERT INTO subjects
                    (subject_code, subject_name, subject_type,
                     credits, semester, department)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                subject_code, subject_name, subject_type,
                credits, semester, department
            ))
            db.commit()
            flash("Subject added successfully.", "ok")

        finally:
            cursor.close()

    except ValueError:
        flash("Check the subject fields and enter valid values.", "error")
    except Exception:
        db.rollback()
        flash("Could not add subject. Check the subject code and database schema.", "error")

    return redirect(url_for("admin_dashboard") + "#subjects")

@app.route("/admin/faculty/create", methods=["POST"])
def admin_faculty_create():
    if not session.get("admin_id"):
        return redirect(url_for("admin_login_page"))

    faculty_id = (request.form.get("faculty_id") or "").strip()
    name = (request.form.get("name") or "").strip()
    password = request.form.get("password") or ""
    department = (request.form.get("department") or "").strip()

    if not faculty_id or not name or not department or len(password) < 6:
        flash("Enter the required faculty details. Password must be at least 6 characters.", "error")
        return redirect(url_for("admin_dashboard") + "#faculty")

    fields = ["designation", "email", "phone", "specialization",
              "joining_date", "office_room", "courses"]
    values = [(request.form.get(field) or "").strip() or None for field in fields]

    cursor = db.cursor()
    try:
        cursor.execute("""
            INSERT INTO faculty
                (faculty_id, name, designation, department, email, phone,
                 specialization, joining_date, office_room, courses)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (faculty_id, name, values[0], department, values[1], values[2],
              values[3], values[4], values[5], values[6]))

        cursor.execute("""
            INSERT INTO faculty_accounts (faculty_id, password)
            VALUES (%s, %s)
        """, (faculty_id, password))

        db.commit()
        flash("Faculty member added successfully.", "ok")

    except Exception:
        db.rollback()
        flash("Could not add faculty. Check the faculty ID and database schema.", "error")
    finally:
        cursor.close()

    return redirect(url_for("admin_dashboard") + "#faculty")


@app.route("/admin/faculty-subjects/assign", methods=["POST"])
def admin_faculty_subject_assign():
    if not session.get("admin_id"):
        return redirect(url_for("admin_login_page"))

    faculty_id = (request.form.get("faculty_id") or "").strip()
    subject_id = request.form.get("subject_id")
    academic_session = (request.form.get("academic_session") or "").strip()

    try:
        subject_id = int(subject_id)
        if not faculty_id or not academic_session:
            raise ValueError()

        cursor = db.cursor()
        try:
            cursor.execute("""
                INSERT INTO faculty_subjects
                    (faculty_id, subject_id, academic_session)
                VALUES (%s, %s, %s)
            """, (faculty_id, subject_id, academic_session))
            db.commit()
            flash("Subject assigned successfully.", "ok")
        finally:
            cursor.close()

    except ValueError:
        flash("Select a faculty member and subject, and enter the academic session.", "error")
    except Exception:
        db.rollback()
        flash("Assignment failed. Check the selected IDs and existing assignment.", "error")

    return redirect(url_for("admin_dashboard") + "#subjects")


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin_id", None)
    session.pop("admin_name", None)
    return redirect(url_for("admin_login_page"))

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

    cursor.execute("""
        SELECT student_id, roll_no, name, class
        FROM students
        WHERE student_id = %s
    """, (student_id,))
    student_row = cursor.fetchone()

    if not student_row:
        cursor.close()
        return "Student not found", 404

    student = {
        "id": student_row["student_id"],
        "name": student_row["name"],
        "roll_no": student_row["roll_no"],
        "roll_number": student_row["roll_no"],
        "class": student_row["class"]
    }
    name_parts = student["name"].split()
    student["initials"] = "".join(p[0].upper() for p in name_parts[:2])

    assessments, assessment_max = load_assessments(cursor)

    cursor.execute("""
        SELECT s.subject_id, s.subject_code, s.subject_name, s.subject_type,
               am.assessment_code, am.marks
        FROM subjects s
        JOIN assessment_marks am
            ON am.subject_id = s.subject_id AND am.student_id = %s
        ORDER BY s.subject_code
    """, (student_id,))

    subject_map = {}
    for r in cursor.fetchall():
        entry = subject_map.setdefault(r["subject_id"], {
            "subject_id": r["subject_id"],
            "code": r["subject_code"],
            "name": r["subject_name"],
            "kind": r["subject_type"],
            "marks": {}
        })
        entry["marks"][r["assessment_code"]] = float(r["marks"])

    results = []
    total_marks = 0.0
    total_max = 0.0

    for entry in subject_map.values():
        subject_total = sum(entry["marks"].values())
        subject_max = sum(assessment_max[code] for code in entry["marks"])
        entry["total"] = subject_total
        entry["max_total"] = subject_max
        entry["percentage"] = round((subject_total / subject_max) * 100, 1) if subject_max else 0
        total_marks += subject_total
        total_max += subject_max
        results.append(entry)

    results.sort(key=lambda r: r["code"])

    percentage = round((total_marks / total_max) * 100, 1) if total_max else 0

        # trend across the assessment cycle, for the performance chart
    trend = []
    for a in assessments:
        code = a["code"]
        test_total = sum(r["marks"][code] for r in results if code in r["marks"])
        test_max = sum(assessment_max[code] for r in results if code in r["marks"])
        trend.append({
            "code": code,
            "label": a["label"],
            "percentage": round((test_total / test_max) * 100, 1) if test_max else None
        })
        
    cursor.close()

    return render_template(
        "student_result.html",
        student=student,
        assessments=assessments,
        results=results,
        total_marks=total_marks,
        max_marks=total_max,
        percentage=percentage,
        trend=trend,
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
# ASSESSMENT SCHEME — read from the real assessment_types table
# ============================================================

def load_assessments(cursor):
    cursor.execute("""
        SELECT assessment_code AS code, assessment_name AS label, max_marks
        FROM assessment_types
        ORDER BY FIELD(assessment_code, 'UT1','MID1','UT2','MID2','PUT')
    """)
    assessments = [
        {"code": r["code"], "label": r["label"], "max_marks": float(r["max_marks"])}
        for r in cursor.fetchall()
    ]
    return assessments, {a["code"]: a["max_marks"] for a in assessments}


# ============================================================
# STUDENT MARKS ENTRY PAGE — opened when a teacher clicks a student
# ============================================================

@app.route("/faculty/<faculty_id>/student/<int:student_id>/marks")
def student_marks_entry(faculty_id, student_id):

    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT faculty_id, name, department
        FROM faculty
        WHERE faculty_id = %s
    """, (faculty_id,))
    faculty = cursor.fetchone()

    if not faculty:
        cursor.close()
        return "Faculty not found", 404

    name_parts = faculty["name"].replace("Dr. ", "").split()
    faculty_initials = "".join(p[0].upper() for p in name_parts[:2])

    cursor.execute("""
        SELECT student_id, roll_no, name, class
        FROM students
        WHERE student_id = %s
    """, (student_id,))
    student = cursor.fetchone()

    if not student:
        cursor.close()
        return "Student not found", 404

    student["id"] = student["student_id"]
    name_parts = student["name"].split()
    student["initials"] = "".join(p[0].upper() for p in name_parts[:2])

    cursor.execute("""
        SELECT s.subject_id, s.subject_code, s.subject_name, s.subject_type
        FROM subjects s
        JOIN faculty_subjects fs ON fs.subject_id = s.subject_id
        WHERE fs.faculty_id = %s
        ORDER BY s.subject_code
    """, (faculty_id,))
    subjects = [
        {
            "id": r["subject_id"],
            "code": r["subject_code"],
            "name": r["subject_name"],
            "kind": r["subject_type"].lower()
        }
        for r in cursor.fetchall()
    ]

    assessments, _ = load_assessments(cursor)

    cursor.execute("""
        SELECT subject_id, assessment_code, marks
        FROM assessment_marks
        WHERE student_id = %s
    """, (student_id,))

    stored = {}
    for r in cursor.fetchall():
        stored.setdefault(r["subject_id"], {})[r["assessment_code"]] = float(r["marks"])

    cursor.close()

    return render_template(
        "student_marks.html",
        faculty=faculty,
        faculty_initials=faculty_initials,
        student=student,
        assessments=assessments,
        subjects=subjects,
        stored=stored
    )


# ============================================================
# SAVE MARKS FOR ONE STUDENT, ONE TEST, ANY NUMBER OF SUBJECTS
# ============================================================

@app.route("/api/students/<int:student_id>/marks", methods=["PUT"])
def save_student_marks(student_id):

    data = request.get_json(silent=True) or {}
    assessment_code = data.get("assessment_code")
    entries = data.get("entries")

    if not isinstance(entries, list) or not entries:
        return {"error": "No marks were sent"}, 400

    cursor = db.cursor(dictionary=True)
    _, assessment_max = load_assessments(cursor)

    if assessment_code not in assessment_max:
        cursor.close()
        return {"error": "Unknown test"}, 400

    max_marks = assessment_max[assessment_code]
    cleaned = []
    for entry in entries:
        subject_id = entry.get("subject_id")
        marks = entry.get("marks")
        if not isinstance(subject_id, int):
            cursor.close()
            return {"error": "Missing or invalid subject"}, 400
        try:
            marks = int(marks)
        except (TypeError, ValueError):
            cursor.close()
            return {"error": f"Subject {subject_id}: marks must be a whole number"}, 422
        if not 0 <= marks <= max_marks:
            cursor.close()
            return {"error": f"Subject {subject_id}: marks must be 0-{int(max_marks)}"}, 422
        cleaned.append((subject_id, marks))

    try:
        for subject_id, marks in cleaned:
            cursor.execute("""
                INSERT INTO assessment_marks (student_id, subject_id, assessment_code, marks)
                VALUES (%s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE marks = VALUES(marks)
            """, (student_id, subject_id, assessment_code, marks))

        for subject_id, _ in cleaned:
            cursor.execute("SELECT subject_name FROM subjects WHERE subject_id = %s", (subject_id,))
            subject_row = cursor.fetchone()
            if not subject_row:
                continue
            subject_name = subject_row["subject_name"]

            cursor.execute("""
                SELECT assessment_code, marks FROM assessment_marks
                WHERE student_id = %s AND subject_id = %s
            """, (student_id, subject_id))
            rows = cursor.fetchall()
            total = sum(float(r["marks"]) for r in rows)
            total_max = sum(assessment_max[r["assessment_code"]] for r in rows)

            cursor.execute("""
                INSERT INTO results (student_id, subject, marks, max_marks)
                VALUES (%s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE marks = VALUES(marks), max_marks = VALUES(max_marks)
            """, (student_id, subject_name, total, total_max))

        db.commit()
    except Exception as e:
        db.rollback()
        cursor.close()
        return {"error": str(e)}, 500

    cursor.close()
    saved = [{"subject_id": subject_id, "marks": marks} for subject_id, marks in cleaned]
    return {"ok": True, "saved": saved}, 200

# ============================================================
# RUN SERVER
# ============================================================

if __name__ == "__main__":
    app.run(debug=True)