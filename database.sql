-- ===== TABLES =====
CREATE TABLE accounts(user_id TEXT PRIMARY KEY, role TEXT NOT NULL, name TEXT NOT NULL,
  password TEXT NOT NULL, extra INTEGER DEFAULT 0);
CREATE TABLE students(id TEXT PRIMARY KEY REFERENCES accounts(user_id) ON DELETE CASCADE,
  present INTEGER DEFAULT 0, time TEXT DEFAULT '-', place TEXT DEFAULT '-', attendance INTEGER DEFAULT 0);
CREATE TABLE faculty(id TEXT PRIMARY KEY REFERENCES accounts(user_id) ON DELETE CASCADE,
  dept TEXT DEFAULT '-', subject TEXT DEFAULT '-', present INTEGER DEFAULT 0, place TEXT DEFAULT '-');
CREATE TABLE rooms(name TEXT PRIMARY KEY, block TEXT, fan INTEGER, light INTEGER, people INTEGER);
CREATE TABLE floors(block TEXT, floor_name TEXT);
CREATE TABLE hostel(room TEXT PRIMARY KEY, hostel TEXT, student_id TEXT, fan INTEGER, clean TEXT, cleaned TEXT);
CREATE TABLE exams(subject TEXT, date TEXT);
CREATE TABLE backlogs(student_id TEXT, subject TEXT);
CREATE TABLE alerts(id INTEGER PRIMARY KEY AUTOINCREMENT, type TEXT, student_id TEXT, place TEXT, time TEXT);
CREATE TABLE weekly(day TEXT, present INTEGER);
CREATE TABLE energy(day TEXT, kwh INTEGER);
CREATE TABLE settings(key TEXT PRIMARY KEY, value INTEGER);

-- ===== DEMO DATA =====
INSERT INTO accounts(user_id,role,name,password) VALUES
 ('CS001','student','Riya Sharma','1234'),('CS002','student','Aarav Reddy','1234'),('CS003','student','Sneha Patel','1234'),
 ('CS004','student','Kiran Kumar','1234'),('CS005','student','Divya Rao','1234'),('CS006','student','Rahul Verma','1234'),
 ('CS007','student','Ananya Iyer','1234'),('CS008','student','Vikram Singh','1234'),('CS009','student','Pooja Nair','1234'),
 ('CS010','student','Manoj Naidu','1234'),('CS011','student','Lakshmi Devi','1234'),('CS012','student','Sai Teja','1234'),
 ('CS013','student','Harini K','1234'),('CS014','student','Arjun Das','1234'),('CS015','student','Meghana R','1234'),
 ('CS016','student','Rohit Jain','1234'),('CS017','student','Swathi M','1234'),('CS018','student','Karthik B','1234'),
 ('CS019','student','Nisha Gupta','1234'),('CS020','student','Praveen Raju','1234'),('CS021','student','Bhavana S','1234'),
 ('CS022','student','Tarun Yadav','1234'),('CS023','student','Keerthi P','1234'),('CS024','student','Ajay Kumar','1234'),
 ('CS025','student','Sowmya T','1234'),('CS026','student','Deepak Rao','1234'),('CS027','student','Anjali Menon','1234'),
 ('CS028','student','Varun Reddy','1234'),('CS029','student','Priya Singh','1234'),('CS030','student','Naveen Babu','1234'),
 ('CS031','student','Jyothi L','1234'),('CS032','student','Suresh Goud','1234'),('CS033','student','Madhavi N','1234'),
 ('CS034','student','Charan Teja','1234'),('CS035','student','Ritika Shah','1234'),('CS036','student','Uday Kiran','1234'),
 ('CS037','student','Shruthi V','1234'),('CS038','student','Gopi Krishna','1234'),('CS039','student','Neha Kapoor','1234'),
 ('CS040','student','Ramesh Chary','1234'),('CS041','student','Tejaswi A','1234'),('CS042','student','Bharath S','1234'),
 ('CS043','student','Mounika D','1234'),('CS044','student','Yash Agarwal','1234'),('CS045','student','Sandhya R','1234');

INSERT INTO accounts(user_id,role,name,password) VALUES
 ('FAC01','faculty','Dr. Ramesh Babu','1234'),('FAC02','faculty','Prof. Anitha Rao','1234'),
 ('FAC03','faculty','Dr. Suresh Kumar','1234'),('FAC04','faculty','Mrs. Padma Latha','1234'),
 ('FAC05','faculty','Mr. Venkat Rao','1234'),('FAC06','faculty','Dr. Kavitha S','1234'),
 ('INC01','incharge','Prof. Lakshmi Narayana','1234'),('WRD01','warden','Mrs. Sunitha','1234');

INSERT INTO faculty VALUES
 ('FAC01','CSE','Data Structures',1,'B-101'),('FAC02','CSE','DBMS',1,'Lab A-201'),
 ('FAC03','ECE','Computer Networks',1,'C-203'),('FAC04','CSE','Operating Systems',0,'-'),
 ('FAC05','Maths','Maths-III',1,'B-102'),('FAC06','CSE','Machine Learning',1,'Seminar Hall');

-- 45 students: first 42 present, 3 absent
INSERT INTO students(id,present,time,place,attendance)
SELECT user_id, n<=42,
  CASE WHEN n<=42 THEN printf('09:%02d AM', 10+(n-1)%40) ELSE '-' END,
  CASE ((n-1)*3)%8 WHEN 0 THEN 'B-101' WHEN 1 THEN 'B-102' WHEN 2 THEN 'Lab A-201'
    WHEN 3 THEN 'Library' WHEN 4 THEN 'Canteen' WHEN 5 THEN 'Seminar Hall'
    WHEN 6 THEN 'C-203' ELSE 'Ground' END,
  60+((n-1)*7)%35
FROM (SELECT user_id, CAST(substr(user_id,3) AS INTEGER) AS n FROM accounts WHERE role='student');

-- 20 classrooms (4 blocks x 5 rooms)
WITH RECURSIVE k(i) AS (SELECT 0 UNION ALL SELECT i+1 FROM k WHERE i<19)
INSERT INTO rooms
SELECT substr('ABCD',i/5+1,1)||'-'||(101+i%5), substr('ABCD',i/5+1,1),
  i IN (0,3,6,9,12,15,18), i<12,
  CASE WHEN i IN (3,9,12) OR i%4=0 THEN 0 ELSE (8+i)%30 END
FROM k;

-- 20 hostel rooms (first 20 students)
WITH RECURSIVE k(i) AS (SELECT 0 UNION ALL SELECT i+1 FROM k WHERE i<19)
INSERT INTO hostel
SELECT printf('H%d-%02d', i/10+1, i%10+1), 'Hostel '||(i/10+1), printf('CS%03d', i+1),
  i IN (0,2,5,7,9,12,15),
  CASE WHEN i=6 THEN 'Requested' WHEN i%4=1 THEN 'Pending' ELSE 'Clean' END, '05-12-2026'
FROM k;

INSERT INTO floors VALUES
 ('A','Floor 1 - Classrooms'),('A','Floor 2 - Labs'),('A','Floor 3 - Seminar Hall'),('A','Floor 4 - Library'),
 ('B','Floor 1 - Classrooms'),('B','Floor 2 - Classrooms'),('B','Floor 3 - Labs'),
 ('C','Floor 1 - Admin Office'),('C','Floor 2 - Classrooms'),('C','Floor 3 - Computer Labs'),
 ('D','Floor 1 - Canteen'),('D','Floor 2 - Workshops');

INSERT INTO exams VALUES ('Data Structures','2026-12-10'),('Computer Networks','2026-12-14'),
 ('Software Engineering','2026-12-17'),('Machine Learning','2026-12-21');

INSERT INTO backlogs VALUES ('CS001','DBMS'),('CS001','OS'),('CS004','Maths-III'),
 ('CS006','OS'),('CS006','DBMS'),('CS006','COA'),('CS012','Physics');

INSERT INTO alerts(type,student_id,place,time) VALUES ('Mobile phone in class','CS001','B-101','10:05 AM');

INSERT INTO weekly VALUES ('Mon',1120),('Tue',1150),('Wed',1100),('Thu',1180),('Fri',1165);
INSERT INTO energy VALUES ('Mon',62),('Tue',58),('Wed',65),('Thu',54),('Fri',49),('Sat',40),('Sun',38);
INSERT INTO settings VALUES ('total_students',1250),('base_present',1138),('auto_off_count',0);
