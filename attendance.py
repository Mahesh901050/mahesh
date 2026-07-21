import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
from utils.database import read_json, write_json
from utils.helper import log_activity

def render_attendance():
    st.markdown("""
        <div class="campus-header">
            <div>
                <h1>✅ Campus Attendance Module</h1>
                <p>Record daily attendance, view attendance rates, and analyze statistics</p>
            </div>
            <div>
                <span class="badge badge-low" style="font-size: 0.9rem; padding: 0.5rem 1rem;">Tracking Engine</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

    students = read_json("students.json")
    attendance = read_json("attendance.json")
    user = st.session_state.get("user", {})

    tab1, tab2, tab3 = st.tabs(["📝 Mark Attendance", "📊 Attendance Statistics", "📜 History & Logs"])

    # --- TAB 1: MARK ATTENDANCE ---
    with tab1:
        st.markdown('<div class="metric-card" style="padding: 1.8rem;">', unsafe_allow_html=True)
        st.subheader("🗓️ Select Department & Date to Mark Attendance")

        m_col1, m_col2, m_col3 = st.columns([1, 1, 1])

        with m_col1:
            depts = ["All Departments"] + list(set(s.get("department", "") for s in students if s.get("department")))
            sel_dept = st.selectbox("Department", depts, key="att_dept")
        with m_col2:
            years = ["All Years", "1st Year", "2nd Year", "3rd Year", "4th Year"]
            sel_year = st.selectbox("Year", years, key="att_year")
        with m_col3:
            sel_date = st.date_input("Attendance Date", value=datetime.now())
            sel_date_str = sel_date.strftime("%Y-%m-%d")

        # Filter target students
        target_students = students
        if sel_dept != "All Departments":
            target_students = [s for s in target_students if s.get("department") == sel_dept]
        if sel_year != "All Years":
            target_students = [s for s in target_students if s.get("year") == sel_year]

        st.markdown(f"**Found {len(target_students)} students for {sel_date_str}**")
        st.markdown("<br>", unsafe_allow_html=True)

        if target_students:
            with st.form("mark_attendance_form"):
                attendance_inputs = {}

                # Create input row for each student
                for idx, student in enumerate(target_students):
                    s_id = student["student_id"]
                    s_name = student["name"]
                    s_roll = student["roll_number"]
                    
                    # Find existing record if present
                    existing_rec = next((a for a in attendance if a.get("student_id") == s_id and a.get("date") == sel_date_str), None)
                    default_status = existing_rec.get("status", "Present") if existing_rec else "Present"

                    cols = st.columns([1, 2, 1.5, 2])
                    with cols[0]:
                        st.write(f"**{s_id}**")
                    with cols[1]:
                        st.write(f"{s_name} (`{s_roll}`)")
                    with cols[2]:
                        st.write(f"{student.get('department', 'N/A')}")
                    with cols[3]:
                        status_val = st.radio(
                            f"Status for {s_id}",
                            options=["Present", "Absent", "Leave", "Late"],
                            index=["Present", "Absent", "Leave", "Late"].index(default_status),
                            horizontal=True,
                            key=f"status_radio_{s_id}_{sel_date_str}",
                            label_visibility="collapsed"
                        )
                        attendance_inputs[s_id] = status_val
                    st.divider()

                submit_att = st.form_submit_button("💾 Save Attendance Records", use_container_width=True)

                if submit_att:
                    # Remove any existing records for these students on this date
                    updated_attendance = [a for a in attendance if not (a.get("date") == sel_date_str and a.get("student_id") in attendance_inputs)]

                    for s_id, status_choice in attendance_inputs.items():
                        st_obj = next((s for s in target_students if s["student_id"] == s_id), {})
                        new_att_entry = {
                            "attendance_id": f"ATT-{len(updated_attendance) + 101:03d}",
                            "student_id": s_id,
                            "student_name": st_obj.get("name", ""),
                            "roll_number": st_obj.get("roll_number", ""),
                            "department": st_obj.get("department", ""),
                            "date": sel_date_str,
                            "status": status_choice,
                            "marked_by": user.get("username", "admin")
                        }
                        updated_attendance.append(new_att_entry)

                    write_json("attendance.json", updated_attendance)
                    log_activity(
                        user.get("username", "admin"),
                        "Attendance Marked",
                        f"Saved attendance for {len(attendance_inputs)} students on {sel_date_str}"
                    )
                    st.success(f"🎉 Attendance successfully saved for {sel_date_str}!")
                    st.rerun()
        else:
            st.info("No students found for the selected department/year criteria.")
        
        st.markdown('</div>', unsafe_allow_html=True)

    # --- TAB 2: STATISTICS ---
    with tab2:
        st.markdown("<h3 style='color:#ffffff;'>📊 Campus Attendance Statistics</h3>", unsafe_allow_html=True)
        
        if attendance:
            df_att = pd.DataFrame(attendance)

            sc1, sc2 = st.columns(2)

            with sc1:
                st.markdown('<div class="metric-card">', unsafe_allow_html=True)
                st.subheader("Overall Status Breakdown")
                status_counts = df_att["status"].value_counts().reset_index()
                status_counts.columns = ["Status", "Count"]

                fig_status = px.pie(
                    status_counts, 
                    values="Count", 
                    names="Status", 
                    color="Status",
                    color_discrete_map={"Present": "#10b981", "Absent": "#ef4444", "Leave": "#f59e0b", "Late": "#a855f7"},
                    hole=0.4
                )
                fig_status.update_layout(paper_bgcolor='rgba(0,0,0,0)', font=dict(color='#ffffff'))
                st.plotly_chart(fig_status, use_container_width=True)
                st.markdown('</div>', unsafe_allow_html=True)

            with sc2:
                st.markdown('<div class="metric-card">', unsafe_allow_html=True)
                st.subheader("Department Attendance Distribution")
                dept_att = df_att.groupby(["department", "status"]).size().reset_index(name="Count")
                
                fig_dept = px.bar(
                    dept_att, 
                    x="department", 
                    y="Count", 
                    color="status",
                    barmode="group",
                    color_discrete_map={"Present": "#10b981", "Absent": "#ef4444", "Leave": "#f59e0b", "Late": "#a855f7"}
                )
                fig_dept.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)', 
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#ffffff'),
                    xaxis=dict(showgrid=False),
                    yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.1)')
                )
                st.plotly_chart(fig_dept, use_container_width=True)
                st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.info("No attendance statistics available yet.")

    # --- TAB 3: HISTORY & LOGS ---
    with tab3:
        st.markdown("<h3 style='color:#ffffff;'>📜 Complete Attendance Log</h3>", unsafe_allow_html=True)
        if attendance:
            df_hist = pd.DataFrame(attendance)
            df_hist_show = df_hist[["attendance_id", "date", "student_name", "roll_number", "department", "status", "marked_by"]].rename(columns={
                "attendance_id": "ID",
                "date": "Date",
                "student_name": "Student Name",
                "roll_number": "Roll No",
                "department": "Department",
                "status": "Status",
                "marked_by": "Marked By"
            })
            st.dataframe(df_hist_show, use_container_width=True, hide_index=True)
        else:
            st.info("No attendance records in history.")
