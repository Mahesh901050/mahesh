import bcrypt
import streamlit as st
from utils.database import read_json, write_json, hash_password
from datetime import datetime

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password string against hashed password."""
    try:
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
    except Exception:
        return False

def authenticate_user(username_or_email: str, password: str):
    """Authenticate user by username or email and password."""
    users = read_json("users.json")
    identifier = username_or_email.strip().lower()
    for user in users:
        u_name = user.get("username", "").strip().lower()
        u_email = user.get("email", "").strip().lower()
        if identifier == u_name or identifier == u_email:
            if verify_password(password, user.get("password", "")):
                return user
    return None

def check_user_exists(username: str, email: str) -> tuple[bool, str]:
    """Check if username or email is already registered."""
    users = read_json("users.json")
    u_target = username.strip().lower()
    e_target = email.strip().lower()
    for u in users:
        if u.get("username", "").strip().lower() == u_target:
            return True, "Username is already taken. Please choose another."
        if u.get("email", "").strip().lower() == e_target:
            return True, "Email is already registered. Please login or use another email."
    return False, ""

def register_new_user(user_data: dict) -> tuple[bool, str]:
    """Register a new user into users.json safely."""
    exists, err_msg = check_user_exists(user_data["username"], user_data["email"])
    if exists:
        return False, err_msg

    users = read_json("users.json")
    new_id = f"USR-{len(users) + 101}"
    hashed_pwd = hash_password(user_data["password"])
    
    new_user = {
        "id": new_id,
        "full_name": user_data["full_name"].strip(),
        "username": user_data["username"].strip(),
        "email": user_data["email"].strip(),
        "phone": user_data.get("phone", "").strip(),
        "department": user_data.get("department", "").strip(),
        "year": user_data.get("year", "Student").strip(),
        "password": hashed_pwd,
        "role": user_data.get("role", "Student"),
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    users.append(new_user)
    if write_json("users.json", users):
        return True, "Registration successful! You can now log in."
    return False, "Failed to save user data. Please try again."

def init_session():
    """Initialize Streamlit session state keys if not already present."""
    if "authenticated" not in st.session_state:
        st.session_state["authenticated"] = False
    if "user" not in st.session_state:
        st.session_state["user"] = None
    if "current_page" not in st.session_state:
        st.session_state["current_page"] = "Dashboard"
    if "dark_mode" not in st.session_state:
        st.session_state["dark_mode"] = True

def login_session(user_info: dict):
    """Set authenticated session state."""
    st.session_state["authenticated"] = True
    st.session_state["user"] = user_info
    st.session_state["current_page"] = "Dashboard"

def logout_session():
    """Clear session state on logout."""
    st.session_state["authenticated"] = False
    st.session_state["user"] = None
    st.session_state["current_page"] = "Login"
