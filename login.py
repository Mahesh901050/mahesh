import streamlit as st
from utils.auth import authenticate_user, login_session
from utils.helper import log_activity
from utils.validation import validate_email
from utils.database import read_json, write_json, hash_password

def render_login():
    st.markdown("""
        <div style="text-align: center; margin-bottom: 2rem;">
            <h1 style="color: #ffffff; font-size: 2.4rem; font-weight: 700; margin-bottom: 0.2rem;">
                🎓 Student Smart Campus AI
            </h1>
            <p style="color: #94a3b8; font-size: 1rem;">Sign in to access your administrative dashboard & AI analytics</p>
        </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        tab1, tab2 = st.tabs(["🔑 Sign In", "🔒 Forgot Password"])

        with tab1:
            st.markdown('<div class="metric-card" style="padding: 2rem;">', unsafe_allow_html=True)
            
            with st.form("login_form", clear_on_submit=False):
                username_or_email = st.text_input("Username or Email", placeholder="e.g. admin or admin@smartcampus.edu")
                password = st.text_input("Password", type="password", placeholder="••••••••")
                remember_me = st.checkbox("Remember Me on this device", value=True)
                
                submit = st.form_submit_button("Log In to Campus AI", use_container_width=True)

                if submit:
                    if not username_or_email or not password:
                        st.error("⚠️ Please enter both username/email and password.")
                    else:
                        user = authenticate_user(username_or_email, password)
                        if user:
                            login_session(user)
                            log_activity(user["username"], "User Login", f"Successful login from {user['email']}")
                            st.success(f"🎉 Welcome back, {user['full_name']}!")
                            st.rerun()
                        else:
                            st.error("❌ Invalid credentials. Default credentials: `admin` / `admin123`")
            
            st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            st.info("💡 **Default Demo Accounts:**\n- Admin: `admin` / `admin123`\n- Faculty: `faculty` / `faculty123`")

            if st.button("Need an account? Register Here", use_container_width=True):
                st.session_state["current_page"] = "Register"
                st.rerun()

        with tab2:
            st.markdown('<div class="metric-card" style="padding: 2rem;">', unsafe_allow_html=True)
            st.subheader("Reset Your Password")
            st.write("Enter your registered email address. We will verify your account and allow password reset.")
            
            with st.form("forgot_password_form"):
                reset_email = st.text_input("Registered Email Address", placeholder="name@smartcampus.edu")
                new_pass = st.text_input("New Password", type="password", placeholder="Minimum 8 characters")
                confirm_new_pass = st.text_input("Confirm New Password", type="password", placeholder="••••••••")
                reset_submit = st.form_submit_button("Reset Password", use_container_width=True)

                if reset_submit:
                    valid_e, err_e = validate_email(reset_email)
                    if not valid_e:
                        st.error(f"⚠️ {err_e}")
                    elif len(new_pass) < 8:
                        st.error("⚠️ New password must be at least 8 characters long.")
                    elif new_pass != confirm_new_pass:
                        st.error("⚠️ Passwords do not match.")
                    else:
                        users = read_json("users.json")
                        found = False
                        for u in users:
                            if u.get("email", "").strip().lower() == reset_email.strip().lower():
                                u["password"] = hash_password(new_pass)
                                found = True
                                break
                        if found:
                            write_json("users.json", users)
                            log_activity(reset_email, "Password Reset", "Password reset successfully via self-service.")
                            st.success("✅ Password updated successfully! You can now log in with your new password.")
                        else:
                            st.error("❌ No user account found with that email address.")
            
            st.markdown('</div>', unsafe_allow_html=True)
