import streamlit as st
import pandas as pd
from utils.database import read_json
from utils.helper import convert_to_csv

def render_history():
    st.markdown("""
        <div class="campus-header">
            <div>
                <h1>📜 Activity & System Audit History Log</h1>
                <p>Complete historical log of logins, attendance updates, notice creations, and student edits</p>
            </div>
            <div>
                <span class="badge badge-low" style="font-size: 0.9rem; padding: 0.5rem 1rem;">Audit Trail</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

    history = read_json("history.json")

    st.markdown('<div class="metric-card" style="padding: 1.8rem;">', unsafe_allow_html=True)
    
    col_s, col_f = st.columns([3, 1])
    with col_s:
        query = st.text_input("🔍 Search History Records", placeholder="Search by username, action, or details...")
    with col_f:
        actions = ["All Actions"] + list(set(h.get("action", "") for h in history if h.get("action")))
        selected_action = st.selectbox("Action Filter", actions)

    filtered = history
    if query.strip():
        q = query.strip().lower()
        filtered = [h for h in filtered if q in h.get("username", "").lower() or q in h.get("action", "").lower() or q in h.get("details", "").lower()]

    if selected_action != "All Actions":
        filtered = [h for h in filtered if h.get("action") == selected_action]

    st.markdown(f"**Found {len(filtered)} Audit Log Entries**")
    st.markdown("<br>", unsafe_allow_html=True)

    if filtered:
        df_hist = pd.DataFrame(filtered)
        df_display = df_hist[["id", "timestamp", "username", "action", "details"]].rename(columns={
            "id": "Log ID",
            "timestamp": "Timestamp",
            "username": "User",
            "action": "Action Type",
            "details": "Details & Description"
        })
        st.dataframe(df_display, use_container_width=True, hide_index=True)

        st.markdown("<br>", unsafe_allow_html=True)
        csv_logs = convert_to_csv(filtered)
        st.download_button(
            label="📥 Download Audit Logs (CSV)",
            data=csv_logs,
            file_name="campus_activity_audit_logs.csv",
            mime="text/csv"
        )
    else:
        st.info("No matching audit logs found.")

    st.markdown('</div>', unsafe_allow_html=True)
