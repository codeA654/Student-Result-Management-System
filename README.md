# Academic Records Portal

**Student Result Management System (SRMS)** — a role-based web application for managing assessment marks and academic results, built as an AKTU B.Tech CSE mini-project.

The portal focuses on result management (not a full college ERP) and provides separate interfaces for **students**, **faculty** and **administrators**.

---

## Features

### Student portal
- Sign in with roll number and account credentials
- View individual subject-wise results
- Assessment components per subject: **UT1, MID1, UT2, MID2, PUT**
- Totals, percentages and grades
- Performance chart showing improving, declining or steady trends

### Faculty portal
- Sign in with faculty ID
- Dashboard listing students with class-level averages
- Flag students who may be struggling
- Open an individual student's result page
- Enter marks for subjects and assessment components
- Subject assignment per faculty member

### Admin portal
- Separate login page and dark-themed dashboard
- View, add, edit and delete student and faculty records
- Reset passwords, correct marks and assign subjects

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| Templates | Jinja |
| Database | MySQL (database name: `srms`) |
| Charts | Chart.js |
| Version control | Git + GitHub |

**Data flow:** Browser → Flask backend → MySQL → Flask/Jinja → Browser

JavaScript handles browser-side interactions; authentication, authorization and database operations are handled by Flask on the server.

---

## Project Structure

```
SRMS/
├── .vscode/
├── previous_files/
├── templates/
│   ├── admin_login.html
│   ├── admin_workplace.html
│   ├── faculty_dashboard.html
│   ├── faculty_profile.html
│   ├── login.html
│   ├── student_marks.html
│   ├── student_profile.html
│   └── student_result.html
├── Git commands.txt
├── main.py
├── MySQL Local.session.sql
└── README.md
```

> Template filenames above are reconstructed from truncated names; check your `templates/` folder for the exact names.

---

## Database

The MySQL database is named **`srms`** and includes these tables:

| Table | Purpose |
|---|---|
| `students` | Student profile and academic identity |
| `student_accounts` | Student login data |
| `faculty` | Faculty profile information |
| `faculty_accounts` | Faculty login data |
| `subjects` | Subject records |
| `faculty_subjects` | Faculty-to-subject assignments |
| `assessment_marks` | Individual marks per student, subject and assessment |
| `assessment_types` | UT1, MID1, UT2, MID2, PUT |
| `results` | Summarized results for dashboards and result pages |
| `admin_accounts` | Administrator accounts |

---

## Getting Started

### Prerequisites
- Python 3.8+
- MySQL Server (running locally)
- Git

### 1. Clone the repository
```bash
git clone <your-repository-url>
cd SRMS
```

### 2. Install dependencies
Install Flask and the MySQL connector used in `main.py` (check its import lines to confirm the exact package):
```bash
pip install flask mysql-connector-python
```

### 3. Set up the database
1. Start your MySQL server.
2. Create the database:
   ```sql
   CREATE DATABASE srms;
   ```
3. Import the schema and sample data from your SQL export (for example `MySQL Local.session.sql`).
4. Make sure the database host, username and password in `main.py` match your local MySQL setup.

### 4. Run the project
```bash
python main.py
```

Then open the local address shown in the terminal (usually `http://127.0.0.1:5000`) in your browser.

---

## Usage

| Role | Login with | Lands on |
|---|---|---|
| Student | Roll number + password | Result and profile pages |
| Faculty | Faculty ID + password | Class dashboard and mark entry |
| Admin | Admin credentials (separate login page) | Admin workspace |

---

## Design

| Portal | Base | Accent |
|---|---|---|
| Student | Cream + gold | Navy |
| Faculty | Cream + gold | Brown |
| Admin | Dark + gold | Forest green |

---

## Collaboration Workflow

- Work on feature branches (`main`, `frontend`, `backend`)
- Commit, push, review, then merge into `main`
- Keep `main` stable

---

## Roadmap / To Verify

- [ ] Confirm secure password hashing for all accounts, including admin
- [ ] Test each role's login, authorization and logout
- [ ] Test the full workflow: faculty enters marks → stored in `assessment_marks` → `results` updates → student sees correct result
- [ ] Verify grade and total calculations against each assessment's maximum marks
- [ ] Finish performance charts and class-level warning indicators
- [ ] Add a clean SQL export with schema and sample data

---

## License

This project was developed for academic purposes. Add a license here if you plan to share it publicly.
