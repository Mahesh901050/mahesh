import os
import streamlit as st

# Set Streamlit Page Config as the first command
st.set_page_config(
    page_title="Student Smart Campus AI Management System",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

from utils.database import init_db
from utils.auth import init_session, logout_session
from utils.helper import log_activity

# Ensure Database & Seed files exist
init_db()

# Initialize session state variables
init_session()

# Load Custom CSS Theme
def load_css():
    css_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "style.css")
    if os.path.exists(css_path):
        with open(css_path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()

# Import Page Modules
import login
import register
import dashboard
import students
import attendance
import announcements
import notices
import ai_assistant
import history
import settings

# Authentication Control Flow
if not st.session_state.get("authenticated", False):
    page = st.session_state.get("current_page", "Login")
    if page == "Register":
        register.render_register()
    else:
        login.render_login()
else:
    # Sidebar Navigation Menu
    user = st.session_state.get("user", {})
    user_name = user.get("full_name", "User")
    user_role = user.get("role", "User")

    st.sidebar.markdown(f"""
        <div style="text-align: center; padding: 1rem 0; border-bottom: 1px solid rgba(255,255,255,0.1); margin-bottom: 1rem;">
            <div style="font-size: 2.5rem;">🎓</div>
            <h3 style="margin: 0.5rem 0 0 0; font-size: 1.2rem; color: #ffffff;">Smart Campus AI</h3>
            <p style="margin: 0; font-size: 0.85rem; color: #94a3b8;">Welcome, <b>{user_name}</b></p>
            <span style="background: rgba(37, 99, 235, 0.2); color: #60a5fa; padding: 0.2rem 0.6rem; border-radius: 12px; font-size: 0.75rem; font-weight: 600;">{user_role}</span>
        </div>
    """, unsafe_allow_html=True)

    menu_options = [
        "🏠 Dashboard",
        "👨‍🎓 Students",
        "✅ Attendance",
        "📢 Announcements",
        "📄 Notices",
        "🧠 AI Assistant",
        "📜 History",
        "⚙️ Settings"
    ]

    selected_nav = st.sidebar.radio("Navigation Menu", menu_options, label_visibility="collapsed")

    st.sidebar.markdown("<hr style='border-color: rgba(255,255,255,0.1); margin: 1.5rem 0;'>", unsafe_allow_html=True)

    # Dark Mode Toggle
    dark_mode = st.sidebar.toggle("🌙 Dark Mode", value=st.session_state.get("dark_mode", True))
    st.session_state["dark_mode"] = dark_mode

    # Logout Button
    if st.sidebar.button("🚪 Logout", use_container_width=True):
        log_activity(user.get("username", "user"), "User Logout", "Logged out of system.")
        logout_session()
        st.rerun()

    # Routing logic
    if selected_nav == "🏠 Dashboard":
        dashboard.render_dashboard()
    elif selected_nav == "👨‍🎓 Students":
        students.render_students()
    elif selected_nav == "✅ Attendance":
        attendance.render_attendance()
    elif selected_nav == "📢 Announcements":
        announcements.render_announcements()
    elif selected_nav == "📄 Notices":
        notices.render_notices()
    elif selected_nav == "🧠 AI Assistant":
        ai_assistant.render_ai_assistant()
    elif selected_nav == "📜 History":
        history.render_history()
    elif selected_nav == "⚙️ Settings":
        settings.render_settings()
