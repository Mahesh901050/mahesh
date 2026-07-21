import streamlit as st
import json
import zipfile
import io
from utils.database import read_json, write_json, hash_password
from utils.auth import verify_password
from utils.helper import log_activity

def render_settings():
    st.markdown("""
        <div class="campus-header">
            <div>
                <h1>⚙️ System Settings & User Preferences</h1>
                <p>Manage account profile, security preferences, theme customization & database backup</p>
            </div>
            <div>
                <span class="badge badge-low" style="font-size: 0.9rem; padding: 0.5rem 1rem;">Configuration</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

    user = st.session_state.get("user", {})

    tab1, tab2, tab3 = st.tabs(["👤 Profile Settings", "🔒 Password & Security", "💾 Database Backup & Reset"])

    # --- TAB 1: PROFILE SETTINGS ---
    with tab1:
        st.markdown('<div class="metric-card" style="padding: 2rem;">', unsafe_allow_html=True)
        st.subheader("👤 User Profile Details")

        with st.form("update_profile_form"):
            c1, c2 = st.columns(2)
            with c1:
                p_name = st.text_input("Full Name", value=user.get("full_name", ""))
                p_username = st.text_input("Username", value=user.get("username", ""), disabled=True)
                p_email = st.text_input("Email Address", value=user.get("email", ""))
            with c2:
                p_phone = st.text_input("Mobile Phone", value=user.get("phone", ""))
                p_dept = st.text_input("Department", value=user.get("department", ""))
                p_role = st.text_input("Role", value=user.get("role", ""), disabled=True)

            submit_prof = st.form_submit_button("Save Profile Changes", use_container_width=True)

            if submit_prof:
                users = read_json("users.json")
                for u in users:
                    if u.get("username") == user.get("username"):
                        u["full_name"] = p_name.strip()
                        u["email"] = p_email.strip()
                        u["phone"] = p_phone.strip()
                        u["department"] = p_dept.strip()
                        st.session_state["user"] = u
                        break
                write_json("users.json", users)
                log_activity(user.get("username"), "Profile Updated", "Updated personal profile information.")
                st.success("🎉 Profile information updated successfully!")
                st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

    # --- TAB 2: PASSWORD & SECURITY ---
    with tab2:
        st.markdown('<div class="metric-card" style="padding: 2rem;">', unsafe_allow_html=True)
        st.subheader("🔒 Update Password")

        with st.form("change_password_form"):
            curr_pass = st.text_input("Current Password", type="password")
            new_pass = st.text_input("New Password", type="password", placeholder="Minimum 8 characters")
            confirm_new_pass = st.text_input("Confirm New Password", type="password")

            submit_pass = st.form_submit_button("Change Password", use_container_width=True)

            if submit_pass:
                users = read_json("users.json")
                user_rec = next((u for u in users if u.get("username") == user.get("username")), None)
                
                if not user_rec or not verify_password(curr_pass, user_rec.get("password", "")):
                    st.error("❌ Current password is incorrect.")
                elif len(new_pass) < 8:
                    st.error("⚠️ New password must be at least 8 characters long.")
                elif new_pass != confirm_new_pass:
                    st.error("⚠️ New passwords do not match.")
                else:
                    user_rec["password"] = hash_password(new_pass)
                    write_json("users.json", users)
                    log_activity(user.get("username"), "Password Changed", "Successfully changed account password.")
                    st.success("🎉 Password updated successfully!")

        st.markdown('</div>', unsafe_allow_html=True)

    # --- TAB 3: DATABASE BACKUP & RESET ---
    with tab3:
        st.markdown('<div class="metric-card" style="padding: 2rem;">', unsafe_allow_html=True)
        st.subheader("💾 Complete Database Export & Backup")
        st.write("Export all system JSON database files in a single bundled package.")

        db_files = ["users.json", "students.json", "attendance.json", "announcements.json", "notices.json", "history.json"]
        
        # Package into in-memory zip file
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
            for fname in db_files:
                data = read_json(fname)
                zip_file.writestr(fname, json.dumps(data, indent=2))
        
        zip_buffer.seek(0)
        
        st.download_button(
            label="📦 Download Full Database Bundle (.zip)",
            data=zip_buffer.getvalue(),
            file_name="smart_campus_database_backup.zip",
            mime="application/zip",
            use_container_width=True
        )

        st.divider()
        st.markdown("<h4 style='color:#ef4444;'>⚠️ Danger Zone: Database Maintenance</h4>", unsafe_allow_html=True)
        st.write("Reset database back to initial seed data. This will recreate standard admin and student records.")

        if st.button("🚨 Reset Database to Factory Seed State", type="primary"):
            from utils.database import init_db
            for fname in db_files:
                write_json(fname, [])
            init_db()
            log_activity(user.get("username", "admin"), "Database Reset", "Reset database tables to default seed state.")
            st.success("✅ Database reset complete with fresh seed data!")
            st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)
