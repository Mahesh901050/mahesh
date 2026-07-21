import re

def validate_email(email: str) -> tuple[bool, str]:
    """Validate email address pattern."""
    if not email:
        return False, "Email address is required."
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    if not re.match(pattern, email.strip()):
        return False, "Invalid email format. E.g., student@smartcampus.edu"
    return True, ""

def validate_phone(phone: str) -> tuple[bool, str]:
    """Validate phone number (minimum 10 digits)."""
    if not phone:
        return False, "Phone number is required."
    cleaned = re.sub(r"[\s\-\+\(\)]", "", phone.strip())
    if not cleaned.isdigit() or len(cleaned) < 10 or len(cleaned) > 15:
        return False, "Invalid phone number. Must contain 10-15 digits."
    return True, ""

def validate_password(password: str) -> tuple[bool, str]:
    """Validate password (minimum 8 characters)."""
    if not password:
        return False, "Password is required."
    if len(password) < 8:
        return False, "Password must be at least 8 characters long."
    return True, ""

def validate_student_id(student_id: str) -> tuple[bool, str]:
    """Validate student ID format."""
    if not student_id or not student_id.strip():
        return False, "Student ID is required."
    return True, ""

def validate_registration_form(data: dict) -> tuple[bool, str]:
    """Validate all registration input fields."""
    required = ["full_name", "username", "email", "phone", "department", "year", "password", "confirm_password"]
    for field in required:
        if not data.get(field, "").strip():
            return False, f"All fields are required. Missing: {field.replace('_', ' ').title()}"
    
    valid_email, err_e = validate_email(data["email"])
    if not valid_email:
        return False, err_e
        
    valid_phone, err_p = validate_phone(data["phone"])
    if not valid_phone:
        return False, err_p
        
    valid_pwd, err_pw = validate_password(data["password"])
    if not valid_pwd:
        return False, err_pw
        
    if data["password"] != data["confirm_password"]:
        return False, "Passwords do not match. Please re-enter."
        
    return True, ""
