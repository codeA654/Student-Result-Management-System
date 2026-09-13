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