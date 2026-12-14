# AI-Based Smart Campus: Attendance & Energy Management System

A web application to manage student attendance, classroom energy use and hostel rooms in one place.

> Note: This is a demo project. Face recognition, camera alerts and student location are simulated. No AI model is used.

## Features
- Role-based login: Student, Faculty, Incharge, Hostel Warden
- Attendance marking with a simulated face scan and optional camera preview
- Classroom fan and light control, with auto switch-off for empty rooms
- Alerts for wrong activities and energy waste
- Hostel fan warnings and cleaning status
- Exam schedule and backlog details
- Account management (add, remove, reset password)

## Technologies
| Layer | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python (standard library: http.server) |
| Database | SQLite |

## Project Structure
    project/
    ├── app.py         Python server and API
    ├── database.sql   Table definitions and demo data
    ├── index.html     Page structure
    ├── style.css      Styling
    ├── script.js      Frontend logic
    └── README.md      Project documentation

`campus.db` is created automatically on the first run.

## How to Run
1. Install Python 3. No extra packages are needed.
2. Open a terminal in the project folder.
3. Run `python app.py`
4. Open http://localhost:8000 in a browser.
5. Press Ctrl+C to stop the server.

## Demo Logins (password: 1234)
| Role | User ID |
|---|---|
| Student | CS001 to CS045 |
| Faculty | FAC01 to FAC06 |
| Incharge | INC01 |
| Hostel Warden | WRD01 |

On the college login screen, any college name and ID of 3 or more characters is accepted.

## Database Tables
accounts, students, faculty, rooms, floors, hostel, exams, backlogs, alerts, weekly, energy, settings

## Security
- Passwords are stored as salted hashes.
- The server checks the user's role before allowing an action.
- Face Login is a demo and does not ask for a password, so it is not secure.

## Reset Data
Stop the server, delete `campus.db`, and run `python app.py` again.

## Limitations
- Runs on the local computer only.
- Some dashboard figures (total students, weekly attendance, energy usage) are sample values.
- Users must log in again after a page refresh or server restart.

## Future Scope
- Real face recognition
- IoT sensors for fans and lights
- Live CCTV based activity detection
- Online deployment
