CREATE TABLE student_accounts (
    account_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    FOREIGN KEY (student_id) REFERENCES students(student_id)
);
INSERT INTO results (student_id, subject, marks, max_marks)
VALUES
(2, 'Mathematics', 85, 100),
(2, 'Data Structures', 91, 100),
(2, 'Python', 88, 100),

(3, 'Mathematics', 78, 100),
(3, 'Data Structures', 84, 100),
(3, 'Python', 81, 100);

USE srms;

CREATE TABLE IF NOT EXISTS faculty (
    faculty_id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    designation VARCHAR(100),
    department VARCHAR(100),
    email VARCHAR(100),
    phone VARCHAR(20),
    specialization VARCHAR(150),
    joining_date DATE,
    office_room VARCHAR(50),
    courses VARCHAR(255)
);

INSERT INTO faculty
(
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
)
VALUES
(
    'FAC-1001',
    'Dr. Meera Kapoor',
    'Associate Professor',
    'Computer Science & Engineering',
    'meera.kapoor@college.edu',
    '+91 98765 43210',
    'Data Structures, Algorithms & AI',
    '2018-07-16',
    'CSE-204',
    'Data Structures, Python, Database Management Systems'
);