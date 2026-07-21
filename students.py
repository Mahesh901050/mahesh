import streamlit as st
import pandas as pd
from utils.database import read_json, write_json
from utils.helper import log_activity, convert_to_csv
from utils.validation import validate_email, validate_phone

def render_students():
    st.markdown("""
        <div class="campus-header">
            <div>
                <h1>👨‍🎓 Student Management Directory</h1>
                <p>Add, edit, search, filter, and manage campus student records</p>
            </div>
            <div>
                <span class="badge badge-low" style="font-size: 0.9rem; padding: 0.5rem 1rem;">Active Directory</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

    students = read_json("students.json")
    user = st.session_state.get("user", {})

    tab1, tab2, tab3 = st.tabs(["📋 View Directory", "➕ Add New Student", "📊 Export & Tools"])

    # --- TAB 1: VIEW, SEARCH & FILTER DIRECTORY ---
    with tab1:
        st.markdown("<h3 style='color:#ffffff;'>Filter & Search Directory</h3>", unsafe_allow_html=True)
        col_search, col_f1, col_f2, col_f3 = st.columns([2, 1, 1, 1])

        with col_search:
            search_query = st.text_input("🔍 Search by Name, Roll No, or ID", placeholder="Type keywords...")
        with col_f1:
            depts = ["All Departments"] + list(set(s.get("department", "") for s in students if s.get("department")))
            filter_dept = st.selectbox("Department", depts)
        with col_f2:
            years = ["All Years", "1st Year", "2nd Year", "3rd Year", "4th Year"]
            filter_year = st.selectbox("Year", years)
        with col_f3:
            sems = ["All Semesters"] + [f"Semester {i}" for i in range(1, 9)]
            filter_sem = st.selectbox("Semester", sems)

        # Apply Filters
        filtered = students
        if search_query.strip():
            q = search_query.strip().lower()
            filtered = [s for s in filtered if q in s.get("name", "").lower() or q in s.get("roll_number", "").lower() or q in s.get("student_id", "").lower()]
        
        if filter_dept != "All Departments":
            filtered = [s for s in filtered if s.get("department") == filter_dept]
            
        if filter_year != "All Years":
            filtered = [s for s in filtered if s.get("year") == filter_year]

        if filter_sem != "All Semesters":
            filtered = [s for s in filtered if s.get("semester") == filter_sem]

        st.markdown(f"**Showing {len(filtered)} of {len(students)} Student Records**")
        st.markdown("<br>", unsafe_allow_html=True)

        if filtered:
            df_display = pd.DataFrame(filtered)
            columns_to_show = ["student_id", "name", "roll_number", "department", "year", "semester", "email", "phone"]
            df_table = df_display[columns_to_show].rename(columns={
                "student_id": "Student ID",
                "name": "Full Name",
                "roll_number": "Roll No",
                "department": "Department",
                "year": "Year",
                "semester": "Semester",
                "email": "Email",
                "phone": "Phone"
            })
            st.dataframe(df_table, use_container_width=True, hide_index=True)

            # Actions section (Update / Delete / View Detail)
            st.markdown("<h4 style='color:#ffffff; margin-top:1.5rem;'>⚙️ Student Actions & Operations</h4>", unsafe_allow_html=True)
            sel_student_id = st.selectbox("Select Student ID for Details / Action", [s["student_id"] for s in filtered])
            
            selected_student = next((s for s in students if s["student_id"] == sel_student_id), None)
            
            if selected_student:
                act_col1, act_col2 = st.columns(2)

                with act_col1:
                    st.markdown('<div class="metric-card">', unsafe_allow_html=True)
                    st.subheader(f"📌 Details: {selected_student['name']}")
                    st.write(f"**Student ID:** `{selected_student['student_id']}`")
                    st.write(f"**Roll Number:** `{selected_student['roll_number']}`")
                    st.write(f"**Department:** {selected_student['department']}")
                    st.write(f"**Year & Semester:** {selected_student['year']} ({selected_student['semester']})")
                    st.write(f"**Email:** {selected_student['email']}")
                    st.write(f"**Phone:** {selected_student['phone']}")
                    st.write(f"**Address:** {selected_student.get('address', 'N/A')}")
                    
                    if st.button(f"🗑️ Delete {selected_student['name']}", type="primary", use_container_width=True):
                        updated_list = [s for s in students if s["student_id"] != sel_student_id]
                        write_json("students.json", updated_list)
                        log_activity(user.get("username", "admin"), "Student Deleted", f"Deleted student {selected_student['name']} ({sel_student_id})")
                        st.success(f"Deleted student record for {selected_student['name']}.")
                        st.rerun()
                    st.markdown('</div>', unsafe_allow_html=True)

                with act_col2:
                    st.markdown('<div class="metric-card">', unsafe_allow_html=True)
                    st.subheader(f"✏️ Edit Record: {selected_student['name']}")
                    with st.form(f"edit_student_{selected_student['student_id']}"):
                        u_name = st.text_input("Name", value=selected_student["name"])
                        u_roll = st.text_input("Roll Number", value=selected_student["roll_number"])
                        u_dept = st.text_input("Department", value=selected_student["department"])
                        u_year = st.selectbox("Year", ["1st Year", "2nd Year", "3rd Year", "4th Year"], index=["1st Year", "2nd Year", "3rd Year", "4th Year"].index(selected_student.get("year", "1st Year")) if selected_student.get("year") in ["1st Year", "2nd Year", "3rd Year", "4th Year"] else 0)
                        u_sem = st.selectbox("Semester", [f"Semester {i}" for i in range(1, 9)], index=int(selected_student.get("semester", "Semester 1").replace("Semester ", "")) - 1 if "Semester" in selected_student.get("semester", "") else 0)
                        u_email = st.text_input("Email", value=selected_student["email"])
                        u_phone = st.text_input("Phone", value=selected_student["phone"])
                        u_addr = st.text_area("Address", value=selected_student.get("address", ""))

                        submit_update = st.form_submit_button("Update Student Info", use_container_width=True)

                        if submit_update:
                            for s in students:
                                if s["student_id"] == sel_student_id:
                                    s["name"] = u_name.strip()
                                    s["roll_number"] = u_roll.strip()
                                    s["department"] = u_dept.strip()
                                    s["year"] = u_year
                                    s["semester"] = u_sem
                                    s["email"] = u_email.strip()
                                    s["phone"] = u_phone.strip()
                                    s["address"] = u_addr.strip()
                                    break
                            write_json("students.json", students)
                            log_activity(user.get("username", "admin"), "Student Updated", f"Updated student {u_name} ({sel_student_id})")
                            st.success(f"Updated record for {u_name}!")
                            st.rerun()
                    st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.warning("No student records found matching your filters.")

    # --- TAB 2: ADD NEW STUDENT ---
    with tab2:
        st.markdown('<div class="metric-card" style="padding:2rem;">', unsafe_allow_html=True)
        st.subheader("➕ Register New Student into Database")
        
        with st.form("add_student_form", clear_on_submit=True):
            ac1, ac2 = st.columns(2)

            with ac1:
                auto_id = f"STU-2024-{len(students) + 101:03d}"
                s_id = st.text_input("Student ID (Auto-Generated)", value=auto_id, disabled=True)
                s_name = st.text_input("Full Name", placeholder="e.g. Maya Lin")
                s_roll = st.text_input("Roll Number", placeholder="e.g. CS2024099")
                s_dept = st.selectbox("Department", [
                    "Computer Science & Engineering",
                    "Information Technology",
                    "Electronics & Communication",
                    "Electrical Engineering",
                    "Mechanical Engineering",
                    "Civil Engineering",
                    "Business Administration"
                ])
                s_year = st.selectbox("Academic Year", ["1st Year", "2nd Year", "3rd Year", "4th Year"])

            with ac2:
                s_sem = st.selectbox("Semester", [f"Semester {i}" for i in range(1, 9)])
                s_email = st.text_input("Email Address", placeholder="maya.l@smartcampus.edu")
                s_phone = st.text_input("Phone Number", placeholder="9876543210")
                s_address = st.text_area("Home Address", placeholder="Street, City, Zip")

            submit_add = st.form_submit_button("Add Student Record", use_container_width=True)

            if submit_add:
                if not s_name.strip() or not s_roll.strip() or not s_email.strip():
                    st.error("⚠️ Name, Roll Number, and Email are required fields.")
                else:
                    v_email, err_e = validate_email(s_email)
                    v_phone, err_p = validate_phone(s_phone) if s_phone else (True, "")

                    if not v_email:
                        st.error(f"⚠️ {err_e}")
                    elif not v_phone:
                        st.error(f"⚠️ {err_p}")
                    else:
                        new_student = {
                            "student_id": auto_id,
                            "name": s_name.strip(),
                            "roll_number": s_roll.strip(),
                            "department": s_dept,
                            "year": s_year,
                            "semester": s_sem,
                            "email": s_email.strip(),
                            "phone": s_phone.strip(),
                            "address": s_address.strip()
                        }
                        students.append(new_student)
                        write_json("students.json", students)
                        log_activity(user.get("username", "admin"), "Student Added", f"Added new student {s_name} ({auto_id})")
                        st.success(f"🎉 Student {s_name} registered successfully!")
                        st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

    # --- TAB 3: EXPORT & TOOLS ---
    with tab3:
        st.markdown('<div class="metric-card" style="padding:2rem;">', unsafe_allow_html=True)
        st.subheader("📥 Export Student Database")
        st.write("Export all current student records to CSV or JSON format for administrative reporting.")

        e_col1, e_col2 = st.columns(2)
        with e_col1:
            csv_data = convert_to_csv(students)
            st.download_button(
                label="📄 Download Student Directory (CSV)",
                data=csv_data,
                file_name="smart_campus_students.csv",
                mime="text/csv",
                use_container_width=True
            )

        with e_col2:
            import json
            json_str = json.dumps(students, indent=2)
            st.download_button(
                label="📦 Download Raw Database (JSON)",
                data=json_str,
                file_name="students.json",
                mime="application/json",
                use_container_width=True
            )
        st.markdown('</div>', unsafe_allow_html=True)
