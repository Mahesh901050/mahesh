import os
import json
import threading
from datetime import datetime, date
import bcrypt

DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "database")
_file_locks = {}
_global_lock = threading.Lock()

def _get_lock(filename: str) -> threading.Lock:
    with _global_lock:
        if filename not in _file_locks:
            _file_locks[filename] = threading.Lock()
        return _file_locks[filename]

def get_db_filepath(filename: str) -> str:
    if not os.path.exists(DB_DIR):
        os.makedirs(DB_DIR, exist_ok=True)
    return os.path.join(DB_DIR, filename)

def read_json(filename: str) -> list:
    """Safely read JSON file with file lock and error handling."""
    filepath = get_db_filepath(filename)
    lock = _get_lock(filename)
    with lock:
        if not os.path.exists(filepath):
            return []
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if not content:
                    return []
                return json.loads(content)
        except Exception:
            return []

def write_json(filename: str, data: list) -> bool:
    """Safely write JSON file atomically with file lock."""
    filepath = get_db_filepath(filename)
    lock = _get_lock(filename)
    with lock:
        try:
            temp_filepath = filepath + ".tmp"
            with open(temp_filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            os.replace(temp_filepath, filepath)
            return True
        except Exception as e:
            print(f"Error writing to {filename}: {e}")
            return False

def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

def init_db():
    """Ensure database directory and JSON files exist with realistic seed data if empty."""
    os.makedirs(DB_DIR, exist_ok=True)

    today_str = datetime.now().strftime("%Y-%m-%d")

    # 1. Users table
    users_file = "users.json"
    users = read_json(users_file)
    if not users:
        default_admin_pwd = hash_password("admin123")
        default_faculty_pwd = hash_password("faculty123")
        seed_users = [
            {
                "id": "USR-101",
                "full_name": "Dr. Sarah Jenkins",
                "username": "admin",
                "email": "admin@smartcampus.edu",
                "phone": "+19876543210",
                "department": "Computer Science & Engineering",
                "year": "Faculty",
                "password": default_admin_pwd,
                "role": "Admin",
                "created_at": today_str
            },
            {
                "id": "USR-102",
                "full_name": "Prof. Robert Langdon",
                "username": "faculty",
                "email": "faculty@smartcampus.edu",
                "phone": "+19876543211",
                "department": "Information Technology",
                "year": "Faculty",
                "password": default_faculty_pwd,
                "role": "Faculty",
                "created_at": today_str
            }
        ]
        write_json(users_file, seed_users)

    # 2. Students table
    students_file = "students.json"
    students = read_json(students_file)
    if not students:
        seed_students = [
            {
                "student_id": "STU-2024-001",
                "name": "Alex Mercer",
                "roll_number": "CS2024001",
                "department": "Computer Science & Engineering",
                "year": "3rd Year",
                "semester": "Semester 5",
                "email": "alex.m@smartcampus.edu",
                "phone": "9876543210",
                "address": "124 Innovation Way, Tech Park"
            },
            {
                "student_id": "STU-2024-002",
                "name": "Sophia Chen",
                "roll_number": "CS2024002",
                "department": "Computer Science & Engineering",
                "year": "3rd Year",
                "semester": "Semester 5",
                "email": "sophia.c@smartcampus.edu",
                "phone": "9876543211",
                "address": "45 Cyber Street, Silicon Heights"
            },
            {
                "student_id": "STU-2024-003",
                "name": "Marcus Vance",
                "roll_number": "IT2024015",
                "department": "Information Technology",
                "year": "2nd Year",
                "semester": "Semester 3",
                "email": "marcus.v@smartcampus.edu",
                "phone": "9876543212",
                "address": "89 Digital Drive, Quantum Valley"
            },
            {
                "student_id": "STU-2024-004",
                "name": "Emma Watson",
                "roll_number": "ECE2024008",
                "department": "Electronics & Communication",
                "year": "4th Year",
                "semester": "Semester 7",
                "email": "emma.w@smartcampus.edu",
                "phone": "9876543213",
                "address": "12 Signal Boulevard, Micro City"
            },
            {
                "student_id": "STU-2024-005",
                "name": "Liam Hemsworth",
                "roll_number": "ME2024042",
                "department": "Mechanical Engineering",
                "year": "1st Year",
                "semester": "Semester 1",
                "email": "liam.h@smartcampus.edu",
                "phone": "9876543214",
                "address": "77 Dynamics Ave, Gear Town"
            }
        ]
        write_json(students_file, seed_students)

    # 3. Attendance table
    attendance_file = "attendance.json"
    attendance = read_json(attendance_file)
    if not attendance:
        seed_attendance = [
            {
                "attendance_id": "ATT-001",
                "student_id": "STU-2024-001",
                "student_name": "Alex Mercer",
                "roll_number": "CS2024001",
                "department": "Computer Science & Engineering",
                "date": today_str,
                "status": "Present",
                "marked_by": "admin"
            },
            {
                "attendance_id": "ATT-002",
                "student_id": "STU-2024-002",
                "student_name": "Sophia Chen",
                "roll_number": "CS2024002",
                "department": "Computer Science & Engineering",
                "date": today_str,
                "status": "Present",
                "marked_by": "admin"
            },
            {
                "attendance_id": "ATT-003",
                "student_id": "STU-2024-003",
                "student_name": "Marcus Vance",
                "roll_number": "IT2024015",
                "department": "Information Technology",
                "date": today_str,
                "status": "Absent",
                "marked_by": "admin"
            },
            {
                "attendance_id": "ATT-004",
                "student_id": "STU-2024-004",
                "student_name": "Emma Watson",
                "roll_number": "ECE2024008",
                "department": "Electronics & Communication",
                "date": today_str,
                "status": "Leave",
                "marked_by": "admin"
            },
            {
                "attendance_id": "ATT-005",
                "student_id": "STU-2024-005",
                "student_name": "Liam Hemsworth",
                "roll_number": "ME2024042",
                "department": "Mechanical Engineering",
                "date": today_str,
                "status": "Late",
                "marked_by": "admin"
            }
        ]
        write_json(attendance_file, seed_attendance)

    # 4. Announcements table
    announcements_file = "announcements.json"
    announcements = read_json(announcements_file)
    if not announcements:
        seed_announcements = [
            {
                "id": "ANN-001",
                "title": "Annual Hackathon 2026 Registration Open",
                "description": "Register your team of 4 for the Smart Campus Hackathon featuring $10,000 in prizes!",
                "date": today_str,
                "priority": "High",
                "author": "Dr. Sarah Jenkins"
            },
            {
                "id": "ANN-002",
                "title": "Campus Wide AI & Data Science Workshop",
                "description": "Hands-on session on LLMs, Computer Vision, and Neural Networks on Friday at Main Auditorium.",
                "date": today_str,
                "priority": "Medium",
                "author": "Prof. Robert Langdon"
            }
        ]
        write_json(announcements_file, seed_announcements)

    # 5. Notices table
    notices_file = "notices.json"
    notices = read_json(notices_file)
    if not notices:
        seed_notices = [
            {
                "id": "NTC-001",
                "title": "Mid-Semester Examination Schedule Released",
                "description": "The examination timetable for Fall 2026 has been published. Check your student portal.",
                "expiry_date": "2026-08-30",
                "category": "Exam",
                "created_at": today_str
            },
            {
                "id": "NTC-002",
                "title": "Library Extended Hours for Finals",
                "description": "The Central Library will remain open 24/7 during exam preparation weeks.",
                "expiry_date": "2026-09-15",
                "category": "Academic",
                "created_at": today_str
            }
        ]
        write_json(notices_file, seed_notices)

    # 6. History table
    history_file = "history.json"
    history = read_json(history_file)
    if not history:
        seed_history = [
            {
                "id": "HIS-001",
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "username": "admin",
                "action": "System Initialized",
                "details": "Smart Campus AI System initialized with database tables."
            }
        ]
        write_json(history_file, seed_history)

init_db()
