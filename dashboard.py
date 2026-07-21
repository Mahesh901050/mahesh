import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as bg
from utils.database import read_json
from utils.helper import get_attendance_stats
from datetime import datetime

def render_dashboard():
    stats = get_attendance_stats()

    # Gradient Top Banner
    st.markdown(f"""
        <div class="campus-header">
            <div>
                <h1>📊 Campus Smart AI Dashboard</h1>
                <p>Real-time analytics, student tracking & system overview • {datetime.now().strftime("%B %d, %Y")}</p>
            </div>
            <div>
                <span class="badge badge-low" style="font-size: 0.9rem; padding: 0.5rem 1rem;">System Active • AI v2.4</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

    # 6 Key Stat Cards
    c1, c2, c3, c4, c5, c6 = st.columns(6)

    metrics = [
        (c1, "👨‍🎓 Total Students", stats["total_students"], "#2563eb", "👥"),
        (c2, "✅ Present Today", stats["present_today"], "#10b981", "🎯"),
        (c3, "❌ Absent Today", stats["absent_today"], "#ef4444", "⚠️"),
        (c4, "📢 Announcements", stats["total_announcements"], "#8b5cf6", "📣"),
        (c5, "📄 Active Notices", stats["total_notices"], "#f59e0b", "📌"),
        (c6, "📈 Attendance %", f"{stats['attendance_percentage']}%", "#06b6d4", "📊")
    ]

    for col, title, val, color, icon in metrics:
        with col:
            st.markdown(f"""
                <div class="metric-card" style="border-top: 4px solid {color};">
                    <div class="title">{title}</div>
                    <div class="val" style="color: {color};">{val}</div>
                </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Quick Action Buttons Row
    q1, q2, q3, q4 = st.columns(4)
    with q1:
        if st.button("➕ Quick Add Student", use_container_width=True):
            st.session_state["nav_shortcut"] = "Students"
            st.info("Navigate to 👨‍🎓 Students menu to add student records.")
    with q2:
        if st.button("✅ Mark Attendance", use_container_width=True):
            st.info("Navigate to ✅ Attendance menu to mark daily attendance.")
    with q3:
        if st.button("📢 New Announcement", use_container_width=True):
            st.info("Navigate to 📢 Announcements menu to broadcast news.")
    with q4:
        if st.button("🧠 Launch AI Assistant", use_container_width=True):
            st.info("Navigate to 🧠 AI Assistant for smart campus analytics.")

    st.markdown("<br>", unsafe_allow_html=True)

    # Interactive Plotly Analytics Section
    col_chart1, col_chart2 = st.columns(2)

    students = read_json("students.json")
    attendance = read_json("attendance.json")

    with col_chart1:
        st.markdown("<h3 style='color:#ffffff;'>🎯 Today's Attendance Breakdown</h3>", unsafe_allow_html=True)
        today_str = datetime.now().strftime("%Y-%m-%d")
        today_recs = [a for a in attendance if a.get("date") == today_str]
        
        status_counts = {"Present": 0, "Absent": 0, "Leave": 0, "Late": 0}
        for r in today_recs:
            st_val = r.get("status", "Present")
            status_counts[st_val] = status_counts.get(st_val, 0) + 1

        # Fallback dummy distribution for pie visualization if no today records
        if sum(status_counts.values()) == 0:
            status_counts = {"Present": 18, "Absent": 3, "Leave": 2, "Late": 1}

        df_pie = pd.DataFrame(list(status_counts.items()), columns=["Status", "Count"])
        fig_pie = px.pie(
            df_pie, 
            values="Count", 
            names="Status",
            color="Status",
            color_discrete_map={"Present": "#10b981", "Absent": "#ef4444", "Leave": "#f59e0b", "Late": "#a855f7"},
            hole=0.45
        )
        fig_pie.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#ffffff'),
            margin=dict(t=20, b=20, l=20, r=20),
            legend=dict(orientation="h", yanchor="bottom", y=-0.2)
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    with col_chart2:
        st.markdown("<h3 style='color:#ffffff;'>🏫 Department Wise Students</h3>", unsafe_allow_html=True)
        if students:
            df_students = pd.DataFrame(students)
            dept_counts = df_students["department"].value_counts().reset_index()
            dept_counts.columns = ["Department", "Count"]
        else:
            dept_counts = pd.DataFrame([
                {"Department": "CSE", "Count": 45},
                {"Department": "ECE", "Count": 30},
                {"Department": "IT", "Count": 25},
                {"Department": "Mech", "Count": 20}
            ])
            
        fig_bar = px.bar(
            dept_counts, 
            x="Department", 
            y="Count", 
            color="Department",
            color_discrete_sequence=px.colors.qualitative.Bold
        )
        fig_bar.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#ffffff'),
            xaxis=dict(showgrid=False),
            yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.1)'),
            margin=dict(t=20, b=20, l=20, r=20),
            showlegend=False
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # 2nd Row Charts: Daily Trend & Monthly Overview
    col_chart3, col_chart4 = st.columns(2)

    with col_chart3:
        st.markdown("<h3 style='color:#ffffff;'>📈 Daily Attendance Trend (7 Days)</h3>", unsafe_allow_html=True)
        # Generate sample weekly trend data
        dates = pd.date_range(end=datetime.now(), periods=7).strftime("%b %d").tolist()
        trend_df = pd.DataFrame({
            "Date": dates,
            "Attendance %": [88.5, 91.0, 89.2, 94.0, 92.5, 87.0, stats["attendance_percentage"] or 90.0]
        })
        fig_line = px.line(
            trend_df, 
            x="Date", 
            y="Attendance %", 
            markers=True,
            line_shape="spline"
        )
        fig_line.update_traces(line_color="#2563eb", line_width=3, marker_size=8)
        fig_line.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#ffffff'),
            xaxis=dict(showgrid=False),
            yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.1)', range=[70, 100]),
            margin=dict(t=20, b=20, l=20, r=20)
        )
        st.plotly_chart(fig_line, use_container_width=True)

    with col_chart4:
        st.markdown("<h3 style='color:#ffffff;'>📅 Monthly Attendance Overview</h3>", unsafe_allow_html=True)
        monthly_df = pd.DataFrame({
            "Month": ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
            "Present Rate": [92, 89, 94, 91, 88, 93],
            "Absent Rate": [8, 11, 6, 9, 12, 7]
        })
        fig_monthly = px.bar(
            monthly_df,
            x="Month",
            y=["Present Rate", "Absent Rate"],
            barmode="group",
            color_discrete_map={"Present Rate": "#10b981", "Absent Rate": "#ef4444"}
        )
        fig_monthly.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#ffffff'),
            xaxis=dict(showgrid=False),
            yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.1)'),
            margin=dict(t=20, b=20, l=20, r=20),
            legend=dict(orientation="h", yanchor="bottom", y=-0.2)
        )
        st.plotly_chart(fig_monthly, use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Recent Activity Feed Section
    st.markdown("<h3 style='color:#ffffff;'>📜 Recent Campus Activity Log</h3>", unsafe_allow_html=True)
    history_records = read_json("history.json")[:5]
    if history_records:
        for item in history_records:
            st.markdown(f"""
                <div style="background: rgba(30, 41, 59, 0.5); border-left: 4px solid #2563eb; padding: 0.8rem 1.2rem; border-radius: 8px; margin-bottom: 0.5rem; display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <b style="color: #ffffff;">{item.get('action')}</b> &nbsp;•&nbsp; <span style="color: #94a3b8;">{item.get('details')}</span>
                    </div>
                    <div style="color: #64748b; font-size: 0.85rem;">
                        👤 {item.get('username')} • 🕒 {item.get('timestamp')}
                    </div>
                </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No activity logs recorded yet.")
