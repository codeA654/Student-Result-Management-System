CREATE DATABASE IF NOT EXISTS srms CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE srms;
SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS assessment_marks;
DROP TABLE IF EXISTS assessment_types;
DROP TABLE IF EXISTS faculty_subjects;
DROP TABLE IF EXISTS subjects;
DROP TABLE IF EXISTS results;
DROP TABLE IF EXISTS student_accounts;
DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS faculty_accounts;
DROP TABLE IF EXISTS faculty;
SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE faculty (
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
) ENGINE=InnoDB;

CREATE TABLE faculty_accounts (
    faculty_id VARCHAR(20) PRIMARY KEY,
    password VARCHAR(100) NOT NULL,
    CONSTRAINT fk_faculty_account FOREIGN KEY (faculty_id)
        REFERENCES faculty(faculty_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE students (
    student_id INT AUTO_INCREMENT PRIMARY KEY,
    roll_no VARCHAR(30) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL,
    class VARCHAR(100) NOT NULL,
    department VARCHAR(100) DEFAULT 'Computer Science & Engineering',
    semester TINYINT UNSIGNED DEFAULT 3,
    batch VARCHAR(20) DEFAULT '2025-2029',
    section VARCHAR(20),
    email VARCHAR(120),
    phone VARCHAR(20),
    date_of_birth DATE,
    address VARCHAR(255),
    guardian_name VARCHAR(100),
    guardian_phone VARCHAR(20),
    INDEX idx_students_class (class),
    INDEX idx_students_department (department)
) ENGINE=InnoDB;

CREATE TABLE student_accounts (
    student_id INT PRIMARY KEY,
    password VARCHAR(100) NOT NULL,
    CONSTRAINT fk_student_account FOREIGN KEY (student_id)
        REFERENCES students(student_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE subjects (
    subject_id INT AUTO_INCREMENT PRIMARY KEY,
    subject_code VARCHAR(20) NOT NULL UNIQUE,
    subject_name VARCHAR(150) NOT NULL UNIQUE,
    subject_type ENUM('THEORY','PRACTICAL') NOT NULL,
    credits DECIMAL(3,1) DEFAULT 3.0,
    semester TINYINT UNSIGNED DEFAULT 3,
    department VARCHAR(100) DEFAULT 'Computer Science & Engineering'
) ENGINE=InnoDB;

CREATE TABLE faculty_subjects (
    faculty_id VARCHAR(20) NOT NULL,
    subject_id INT NOT NULL,
    academic_session VARCHAR(20) DEFAULT '2026-27',
    PRIMARY KEY (faculty_id, subject_id),
    CONSTRAINT fk_fs_faculty FOREIGN KEY (faculty_id)
        REFERENCES faculty(faculty_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_fs_subject FOREIGN KEY (subject_id)
        REFERENCES subjects(subject_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- Compatibility table used directly by the current Flask result pages.
-- Each row is one student's aggregate for one subject, out of 150.
CREATE TABLE results (
    result_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    subject VARCHAR(150) NOT NULL,
    marks DECIMAL(6,2) NOT NULL,
    max_marks DECIMAL(6,2) NOT NULL DEFAULT 150,
    CONSTRAINT fk_results_student FOREIGN KEY (student_id)
        REFERENCES students(student_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT chk_results_marks CHECK (marks >= 0 AND marks <= max_marks),
    CONSTRAINT chk_results_max_marks CHECK (max_marks > 0),
    UNIQUE KEY uq_student_subject (student_id, subject),
    INDEX idx_results_student (student_id),
    INDEX idx_results_subject (subject)
) ENGINE=InnoDB;

CREATE TABLE assessment_types (
    assessment_code VARCHAR(10) PRIMARY KEY,
    assessment_name VARCHAR(50) NOT NULL,
    max_marks DECIMAL(5,2) NOT NULL
) ENGINE=InnoDB;

INSERT INTO assessment_types (assessment_code, assessment_name, max_marks) VALUES
('UT1','Unit Test 1',10),
('MID1','Mid Semester 1',30),
('UT2','Unit Test 2',10),
('MID2','Mid Semester 2',30),
('PUT','Pre University Test',70);

CREATE TABLE assessment_marks (
    assessment_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    subject_id INT NOT NULL,
    assessment_code VARCHAR(10) NOT NULL,
    marks DECIMAL(5,2) NOT NULL,
    CONSTRAINT fk_am_student FOREIGN KEY (student_id)
        REFERENCES students(student_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_am_subject FOREIGN KEY (subject_id)
        REFERENCES subjects(subject_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_am_assessment FOREIGN KEY (assessment_code)
        REFERENCES assessment_types(assessment_code) ON DELETE RESTRICT ON UPDATE CASCADE,
    UNIQUE KEY uq_student_subject_assessment (student_id, subject_id, assessment_code),
    INDEX idx_am_student (student_id),
    INDEX idx_am_subject (subject_id)
) ENGINE=InnoDB;

INSERT INTO faculty
(faculty_id,name,designation,department,email,phone,specialization,joining_date,office_room,courses) VALUES
('FAC-1001','Dr. Meera Kapoor','Associate Professor','Computer Science & Engineering','meera.kapoor@college.edu','+91 98765 43210','Data Structures, Algorithms & AI','2018-07-16','CSE-204','Data Structures'),
('FAC-1002','Dr. Rajiv Sharma','Professor','Computer Science & Engineering','rajiv.sharma@college.edu','+91 98765 43211','Artificial Intelligence & Machine Learning','2015-07-20','CSE-201','Database Management Systems'),
('FAC-1003','Dr. Neha Verma','Assistant Professor','Computer Science & Engineering','neha.verma@college.edu','+91 98765 43212','Database & Web Development','2020-08-03','CSE-205','Computer Networks'),
('FAC-1004','Prof. Amit Tiwari','Assistant Professor','Computer Science & Engineering','amit.tiwari@college.edu','+91 98765 43213','Networks & Cyber Security','2019-07-15','CSE-203','Operating Systems'),
('FAC-1005','Dr. Pooja Singh','Associate Professor','Computer Science & Engineering','pooja.singh@college.edu','+91 98765 43214','Operating Systems & Distributed Computing','2017-08-01','CSE-202','Computer Organization'),
('FAC-1006','Dr. Sandeep Gupta','Professor','Computer Science & Engineering','sandeep.gupta@college.edu','+91 98765 43215','Algorithms & Computational Theory','2014-07-14','CSE-206','Discrete Mathematics'),
('FAC-1007','Prof. Anjali Mishra','Assistant Professor','Computer Science & Engineering','anjali.mishra@college.edu','+91 98765 43216','Software Engineering & Programming','2021-08-02','CSE-207','Programming Laboratory'),
('FAC-1008','Dr. Vivek Agarwal','Associate Professor','Computer Science & Engineering','vivek.agarwal@college.edu','+91 98765 43217','Computer Architecture & Systems','2016-07-18','CSE-208','Data Structures'),
('FAC-1009','Dr. Nidhi Srivastava','Assistant Professor','Computer Science & Engineering','nidhi.srivastava@college.edu','+91 98765 43218','Data Science & Programming','2022-08-01','CSE-209','Programming Laboratory'),
('FAC-1010','Prof. Karan Malhotra','Assistant Professor','Computer Science & Engineering','karan.malhotra@college.edu','+91 98765 43219','Software Testing & Systems','2021-07-19','CSE-210','Database Laboratory');

INSERT INTO faculty_accounts (faculty_id,password) VALUES
('FAC-1001','faculty123'),('FAC-1002','faculty456'),('FAC-1003','faculty789'),('FAC-1004','faculty234'),
('FAC-1005','faculty567'),('FAC-1006','faculty890'),('FAC-1007','faculty345'),('FAC-1008','faculty678'),
('FAC-1009','faculty901'),('FAC-1010','faculty012');

INSERT INTO students
(student_id,roll_no,name,class,department,semester,batch,section,email,phone,date_of_birth,address,guardian_name,guardian_phone) VALUES
(1,'2025BT046','Aryan Singh Chauhan','CSE-2-A1','Computer Science & Engineering',3,'2025-2029','A1','aryan@college.edu','+91 90000 00001','2006-04-14','Kanpur, Uttar Pradesh','Rajesh Singh','+91 90000 10001'),
(2,'22CSE0147','Aniket Pandey','CSE-2-A1','Computer Science & Engineering',3,'2025-2029','A1','aniket@college.edu','+91 90000 00002','2006-07-12','Kanpur, Uttar Pradesh','Suresh Pandey','+91 90000 10002'),
(3,'22CSE0148','Rahul Sharma','CSE-2-A1','Computer Science & Engineering',3,'2025-2029','A1','rahul@college.edu','+91 90000 00003','2006-02-20','Lucknow, Uttar Pradesh','Vijay Sharma','+91 90000 10003'),
(4,'22CSE0149','Priya Sharma','CSE-2-A1','Computer Science & Engineering',3,'2025-2029','A1','priya@college.edu','+91 90000 00004','2006-09-18','Kanpur, Uttar Pradesh','Amit Sharma','+91 90000 10004'),
(5,'22CSE0150','Rohan Verma','CSE-2-A1','Computer Science & Engineering',3,'2025-2029','A1','rohan@college.edu','+91 90000 00005','2006-01-09','Unnao, Uttar Pradesh','Manoj Verma','+91 90000 10005'),
(6,'22CSE0151','Sneha Gupta','CSE-2-A1','Computer Science & Engineering',3,'2025-2029','A1','sneha@college.edu','+91 90000 00006','2006-05-26','Kanpur, Uttar Pradesh','Anil Gupta','+91 90000 10006'),
(7,'22CSE0152','Kunal Singh','CSE-2-A1','Computer Science & Engineering',3,'2025-2029','A1','kunal@college.edu','+91 90000 00007','2006-11-03','Fatehpur, Uttar Pradesh','Deepak Singh','+91 90000 10007'),
(8,'22CSE0153','Aman Yadav','CSE-2-A1','Computer Science & Engineering',3,'2025-2029','A1','aman@college.edu','+91 90000 00008','2006-03-15','Kanpur, Uttar Pradesh','Ramesh Yadav','+91 90000 10008'),
(9,'22CSE0154','Kavya Mishra','CSE-2-A1','Computer Science & Engineering',3,'2025-2029','A1','kavya@college.edu','+91 90000 00009','2006-08-21','Lucknow, Uttar Pradesh','Sanjay Mishra','+91 90000 10009'),
(10,'22CSE0155','Aditya Srivastava','CSE-2-A1','Computer Science & Engineering',3,'2025-2029','A1','aditya@college.edu','+91 90000 00010','2006-06-30','Kanpur, Uttar Pradesh','Ashok Srivastava','+91 90000 10010');

INSERT INTO student_accounts (student_id,password) VALUES
(1,'student123'),(2,'student123'),(3,'student123'),(4,'student123'),(5,'student123'),
(6,'student123'),(7,'student123'),(8,'student123'),(9,'student123'),(10,'student123');

INSERT INTO subjects (subject_id,subject_code,subject_name,subject_type,credits,semester) VALUES
(1,'CS301','Data Structures','THEORY',4.0,3),
(2,'CS302','Database Management Systems','THEORY',4.0,3),
(3,'CS303','Operating Systems','THEORY',4.0,3),
(4,'CS304','Computer Networks','THEORY',3.0,3),
(5,'CS305','Discrete Mathematics','THEORY',4.0,3),
(6,'CS306P','Programming Laboratory','PRACTICAL',2.0,3),
(7,'CS307P','Database Laboratory','PRACTICAL',2.0,3),
(8,'CS308P','Web Development Laboratory','PRACTICAL',2.0,3);

INSERT INTO faculty_subjects (faculty_id,subject_id) VALUES
('FAC-1001',1),('FAC-1002',2),('FAC-1003',4),('FAC-1004',3),('FAC-1005',3),
('FAC-1006',5),('FAC-1007',6),('FAC-1008',1),('FAC-1009',6),('FAC-1010',7);

-- 10 students x 8 subjects x 5 assessment components = 400 rows.
-- A student-specific factor gives the dashboard a visible spread of performance.
INSERT INTO assessment_marks (student_id,subject_id,assessment_code,marks)
SELECT s.student_id, sub.subject_id, at.assessment_code,
CASE at.assessment_code
WHEN 'UT1' THEN LEAST(10,GREATEST(0, CASE WHEN s.student_id IN (7,8,9,10) THEN 3 ELSE 5 END + MOD(s.student_id*3+sub.subject_id*2,6) + IF(sub.subject_type='PRACTICAL',1,0)))
WHEN 'MID1' THEN LEAST(30,GREATEST(0, CASE WHEN s.student_id IN (7,8,9,10) THEN 10 ELSE 16 END + MOD(s.student_id*5+sub.subject_id*3,12) + IF(sub.subject_type='PRACTICAL',2,0)))
WHEN 'UT2' THEN LEAST(10,GREATEST(0, CASE WHEN s.student_id IN (7,8,9,10) THEN 3 ELSE 5 END + MOD(s.student_id*4+sub.subject_id,6) + IF(sub.subject_type='PRACTICAL',1,0)))
WHEN 'MID2' THEN LEAST(30,GREATEST(0, CASE WHEN s.student_id IN (7,8,9,10) THEN 11 ELSE 17 END + MOD(s.student_id*2+sub.subject_id*4,12) + IF(sub.subject_type='PRACTICAL',2,0)))
WHEN 'PUT' THEN LEAST(70,GREATEST(0, CASE WHEN s.student_id IN (7,8,9,10) THEN 25 ELSE 39 END + MOD(s.student_id*7+sub.subject_id*5,26) + IF(sub.subject_type='PRACTICAL',8,0)))
END
FROM students s CROSS JOIN subjects sub CROSS JOIN assessment_types at;

-- Aggregate rows used by current Flask result/dashboard pages.
INSERT INTO results (student_id,subject,marks,max_marks)
SELECT am.student_id, sub.subject_name, ROUND(SUM(am.marks),2), 150
FROM assessment_marks am
JOIN subjects sub ON sub.subject_id=am.subject_id
GROUP BY am.student_id,am.subject_id,sub.subject_name;

-- Verification
SELECT COUNT(*) AS faculties FROM faculty;
SELECT COUNT(*) AS faculty_accounts FROM faculty_accounts;
SELECT COUNT(*) AS students FROM students;
SELECT COUNT(*) AS student_accounts FROM student_accounts;
SELECT COUNT(*) AS subjects FROM subjects;
SELECT COUNT(*) AS faculty_subject_links FROM faculty_subjects;
SELECT COUNT(*) AS results FROM results;
SELECT COUNT(*) AS assessment_marks FROM assessment_marks;

USE srms;

UPDATE student_accounts
SET password = CASE student_id
    WHEN 1 THEN 'aryan123'
    WHEN 2 THEN 'aniket123'
    WHEN 3 THEN 'rahul123'
    WHEN 4 THEN 'priya123'
    WHEN 5 THEN 'rohan123'
    WHEN 6 THEN 'sneha123'
    WHEN 7 THEN 'kunal123'
    WHEN 8 THEN 'aman123'
    WHEN 9 THEN 'kavya123'
    WHEN 10 THEN 'aditya123'
END;

USE srms;
CREATE TABLE admin_accounts (
    admin_id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    password_hash VARCHAR(255) NOT NULL
);
INSERT INTO admin_accounts
(admin_id, name, password_hash)
VALUES ('Tony', 'Tony', 'jarvis');