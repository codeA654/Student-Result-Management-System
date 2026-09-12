from importlib import import_module

flask = import_module("flask")
Flask = flask.Flask
render_template = flask.render_template
request = flask.request
redirect = flask.redirect
url_for = flask.url_for
mysql_connector = import_module("mysql.connector")

app = Flask(__name__)


# ==============================
# MYSQL DATABASE CONNECTION
# ==============================

db = mysql_connector.connect(
    host="localhost",
    user="root",
    password="ARYAn2005",
    database="srms"
)


# ==============================
# LOGIN PAGE
# ==============================

@app.route("/")
def home():
    return render_template("login.html")


# ==============================
# LOGIN
# ==============================

@app.route("/login", methods=["POST"])
def login():

    # Supports either naming style in your HTML
    teacher_id = (
        request.form.get("teacher_id")
        or request.form.get("teacherId")
        or request.form.get("email")
    )

    password = request.form.get("password")

    # Temporary credentials for prototype
    if teacher_id == "FAC-1001" and password == "admin123":
        return redirect(url_for("dashboard"))

    return "Invalid Teacher ID or Password", 401

# ==============================
# FACULTY DASHBOARD
# ==============================

@app.route("/dashboard")
@app.route("/faculty-dashboard")
def dashboard():

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT
            student_id,
            roll_no,
            name,
            class
        FROM students
    """

    cursor.execute(query)

    students = cursor.fetchall()

    cursor.close()

    return render_template("faculty_dashboard.html")

# ==============================
# STUDENT LOGIN
# ==============================

@app.route("/student_login", methods=["POST"])
def student_login():

    roll_no = request.form.get("rollNumber")
    password = request.form.get("password")

    # Temporary student credentials
    if roll_no == "22CSE0147" and password == "student123":
        return render_template("student_result.html")

    return "Invalid Roll Number or Password", 401

@app.route("/student_result")
def student_result_page():
    return render_template("student_result.html")


@app.route("/student_profile")
def student_profile():
    return render_template("student_profile.html")

# ==============================
# STUDENT RESULT
# ==============================

@app.route("/student/<int:student_id>")
def student_result(student_id):

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT
            students.name,
            students.roll_no,
            students.class,
            results.subject,
            results.marks,
            results.max_marks
        FROM students
        JOIN results
            ON students.student_id = results.student_id
        WHERE students.student_id = %s
    """

    cursor.execute(query, (student_id,))

    results = cursor.fetchall()

    cursor.close()

    # If student doesn't exist or has no results
    if not results:
        return "Student or result not found", 404

    # ==============================
    # CALCULATE TOTAL
    # ==============================

    total_marks = sum(
        result["marks"] for result in results
    )

    max_marks = sum(
        result["max_marks"] for result in results
    )

    # ==============================
    # CALCULATE PERCENTAGE
    # ==============================

    if max_marks > 0:
        percentage = (total_marks / max_marks) * 100
    else:
        percentage = 0

    percentage = round(percentage, 1)

    # ==============================
    # SEND DATA TO HTML
    # ==============================

    return render_template(
        "student_result.html",
        results=results,
        total_marks=total_marks,
        max_marks=max_marks,
        percentage=percentage
    )


# ==============================
# RUN APPLICATION
# ==============================

if __name__ == "__main__":
    app.run(debug=True)