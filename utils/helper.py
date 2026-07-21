import json
import pandas as pd
from datetime import datetime
from utils.database import read_json, write_json

def log_activity(username: str, action: str, details: str):
    """Automatically log an event to history.json."""
    try:
        history = read_json("history.json")
        new_entry = {
            "id": f"HIS-{len(history) + 101}",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "username": username or "System",
            "action": action,
            "details": details
        }
        history.insert(0, new_entry) # newest logs first
        write_json("history.json", history)
    except Exception as e:
        print(f"Error logging activity: {e}")

def get_attendance_stats():
    """Calculate campus-wide attendance stats."""
    students = read_json("students.json")
    attendance = read_json("attendance.json")
    
    total_students = len(students)
    today_str = datetime.now().strftime("%Y-%m-%d")
    
    today_records = [a for a in attendance if a.get("date") == today_str]
    present_today = len([a for a in today_records if a.get("status") == "Present"])
    absent_today = len([a for a in today_records if a.get("status") == "Absent"])
    leave_today = len([a for a in today_records if a.get("status") == "Leave"])
    late_today = len([a for a in today_records if a.get("status") == "Late"])
    
    total_records = len(attendance)
    if total_records > 0:
        overall_present_count = len([a for a in attendance if a.get("status") in ["Present", "Late"]])
        attendance_percentage = round((overall_present_count / total_records) * 100, 1)
    else:
        attendance_percentage = 0.0

    notices = read_json("notices.json")
    announcements = read_json("announcements.json")

    return {
        "total_students": total_students,
        "present_today": present_today,
        "absent_today": absent_today,
        "leave_today": leave_today,
        "late_today": late_today,
        "total_notices": len(notices),
        "total_announcements": len(announcements),
        "attendance_percentage": attendance_percentage
    }

def convert_to_csv(data_list: list) -> str:
    """Convert a list of dicts to CSV string format."""
    if not data_list:
        return ""
    df = pd.DataFrame(data_list)
    return df.to_csv(index=False)
