import streamlit as st
from utils.auth import register_new_user
from utils.validation import validate_registration_form
from utils.helper import log_activity

def render_register():
    st.markdown("""
        <div style="text-align: center; margin-bottom: 2rem;">
            <h1 style="color: #ffffff; font-size: 2.4rem; font-weight: 700; margin-bottom: 0.2rem;">
                📝 Create New Account
            </h1>
            <p style="color: #94a3b8; font-size: 1rem;">Join the Student Smart Campus AI Platform</p>
        </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 3, 1])

    with col2:
        st.markdown('<div class="metric-card" style="padding: 2.2rem;">', unsafe_allow_html=True)

        with st.form("register_form", clear_on_submit=False):
            c1, c2 = st.columns(2)
            with c1:
                full_name = st.text_input("Full Name", placeholder="e.g. Eleanor Vance")
                username = st.text_input("Username", placeholder="e.g. eleanor_v")
                email = st.text_input("Email Address", placeholder="eleanor@smartcampus.edu")
                phone = st.text_input("Mobile Number", placeholder="9876543210")
            
            with c2:
                department = st.selectbox("Department", [
                    "Computer Science & Engineering",
                    "Information Technology",
                    "Electronics & Communication",
                    "Electrical Engineering",
                    "Mechanical Engineering",
                    "Civil Engineering",
                    "Business Administration"
                ])
                year = st.selectbox("Role / Academic Year", [
                    "Student",
                    "1st Year",
                    "2nd Year",
                    "3rd Year",
                    "4th Year",
                    "Faculty",
                    "Staff"
                ])
                password = st.text_input("Password", type="password", placeholder="Minimum 8 characters")
                confirm_password = st.text_input("Confirm Password", type="password", placeholder="Repeat password")

            submit = st.form_submit_button("Complete Registration", use_container_width=True)

            if submit:
                form_data = {
                    "full_name": full_name,
                    "username": username,
                    "email": email,
                    "phone": phone,
                    "department": department,
                    "year": year,
                    "password": password,
                    "confirm_password": confirm_password,
                    "role": "Admin" if year == "Faculty" else "Student"
                }

                is_valid, err_msg = validate_registration_form(form_data)
                if not is_valid:
                    st.error(f"⚠️ {err_msg}")
                else:
                    success, msg = register_new_user(form_data)
                    if success:
                        log_activity(username, "New Registration", f"Account created for {full_name} ({email})")
                        st.success(f"🎉 {msg}")
                        st.balloons()
                        st.session_state["current_page"] = "Login"
                        st.rerun()
                    else:
                        st.error(f"❌ {msg}")

        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)

        if st.button("Already have an account? Log In", use_container_width=True):
            st.session_state["current_page"] = "Login"
            st.rerun()
