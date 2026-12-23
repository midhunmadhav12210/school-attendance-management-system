CREATE DATABASE IF NOT EXISTS `AIPA Attendance`;

USE `AIPA Attendance`;

CREATE TABLE teacher (
    teacher_id INT AUTO_INCREMENT PRIMARY KEY,
    teacher_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE
);

CREATE TABLE student (
    student_id INT AUTO_INCREMENT PRIMARY KEY,
    admission_no VARCHAR(20) UNIQUE NOT NULL,
    student_name VARCHAR(150) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE
);

CREATE TABLE app_user (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('teacher','student') NOT NULL,
    student_id INT UNIQUE NULL,
    teacher_id INT UNIQUE NULL,
    FOREIGN KEY (student_id)
        REFERENCES student(student_id),
    FOREIGN KEY (teacher_id)
        REFERENCES teacher(teacher_id)
);

CREATE TABLE attendance (
    attendance_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    attendance_date DATE NOT NULL,
    status ENUM(
        'Present','Absent','Late','Leave'
    ) NOT NULL,
    remarks VARCHAR(255),
    marked_by INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id)
        REFERENCES student(student_id),
    FOREIGN KEY (marked_by)
        REFERENCES teacher(teacher_id),
    UNIQUE(student_id, attendance_date)
);

INSERT INTO teacher (teacher_name, email)
VALUES ('Adwaith', 'adwaith@aipa.edu');

select * from student;

USE `AIPA Attendance`;

INSERT INTO student (admission_no, student_name)
VALUES
('AIPA001', 'Adarsh.k'),
('AIPA002', 'Adit krishna.E'),
('AIPA003', 'Aflaha Mansoor.KP'),
('AIPA004', 'Ajayan.V'),
('AIPA005', 'Anupama.KP'),
('AIPA006', 'Anuranjana.PV'),
('AIPA007', 'Archana.A'),
('AIPA008', 'Devaprayag.M'),
('AIPA009', 'Faiza shifa puthiyottil'),
('AIPA010', 'Kashinath K roopesh'),
('AIPA011', 'Megna K'),
('AIPA012', 'Midhun Madhav.C'),
('AIPA013', 'Mosa Sidan MK'),
('AIPA014', 'Mohammed salthe Rayyan.PT'),
('AIPA015', 'Niranjan.P'),
('AIPA016', 'Nithin raj.T'),
('AIPA017', 'Nived R Nair'),
('AIPA018', 'Pranav.K'),
('AIPA019', 'Rithul.T'),
('AIPA020', 'Sarath chandra.M'),
('AIPA021', 'Vinayak.OS'),
('AIPA022', 'Vishnu.V'),
('AIPA023', 'Maneesh.BP'),
('AIPA024', 'Aniq Mohammed.P');