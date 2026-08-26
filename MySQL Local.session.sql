CREATE TABLE teachers (
    teacher_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL
);

INSERT INTO teachers (name, email, password)
VALUES (
    'Mrs. Sharma',
    'sharma@college.com',
    'admin123'
);

CREATE TABLE students (
    student_id INT PRIMARY KEY AUTO_INCREMENT,
    roll_no VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    class VARCHAR(50) NOT NULL,
    teacher_id INT,
    FOREIGN KEY (teacher_id) REFERENCES teachers(teacher_id)
);

INSERT INTO students (roll_no, name, class, teacher_id)
VALUES (
    'CSE101',
    'Aryan Singh',
    'CSE-3A',
    1
);

CREATE TABLE results (
    result_id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT,
    subject VARCHAR(100) NOT NULL,
    marks INT NOT NULL,
    max_marks INT DEFAULT 100,

    FOREIGN KEY (student_id) REFERENCES students(student_id)
);

INSERT INTO results (student_id, subject, marks, max_marks)
VALUES
(1, 'Mathematics', 99, 100),
(1, 'Data Structures', 100, 100),
(1, 'Python', 100, 100);

SELECT * FROM teachers;
SELECT * FROM students;
SELECT * FROM results;

SELECT
    students.name,
    students.roll_no,
    results.subject,
    results.marks
FROM students
JOIN results
ON students.student_id = results.student_id
WHERE students.student_id = 1;

USE srms;

SELECT * FROM students;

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
WHERE students.student_id = 1;

SELECT student_id, roll_no, name FROM students;

SELECT *
FROM students
JOIN results
ON students.student_id = results.student_id
WHERE students.student_id = 1;

DELETE FROM results
WHERE result_id BETWEEN 1 AND 6;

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
WHERE students.student_id = 1;

UPDATE students
SET name = 'Aryan Singh Chauhan'
WHERE students.student_id = 1;