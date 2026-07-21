import streamlit as st
import pandas as pd
from datetime import datetime
from utils.database import read_json, write_json
from utils.helper import log_activity

def render_announcements():
    st.markdown("""
        <div class="campus-header">
            <div>
                <h1>📢 Campus Announcements Board</h1>
                <p>Broadcast news, hackathons, academic updates, and official communications</p>
            </div>
            <div>
                <span class="badge badge-low" style="font-size: 0.9rem; padding: 0.5rem 1rem;">Broadcast Center</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

    announcements = read_json("announcements.json")
    user = st.session_state.get("user", {})

    tab1, tab2 = st.tabs(["📣 Active Announcements", "➕ Create Announcement"])

    # --- TAB 1: VIEW & SEARCH ANNOUNCEMENTS ---
    with tab1:
        search_ann = st.text_input("🔍 Search Announcements", placeholder="Type title or keywords...")
        prio_filter = st.selectbox("Filter Priority", ["All Priorities", "High", "Medium", "Low"])

        filtered_ann = announcements
        if search_ann.strip():
            q = search_ann.strip().lower()
            filtered_ann = [a for a in filtered_ann if q in a.get("title", "").lower() or q in a.get("description", "").lower()]

        if prio_filter != "All Priorities":
            filtered_ann = [a for a in filtered_ann if a.get("priority") == prio_filter]

        st.markdown(f"**Showing {len(filtered_ann)} Announcements**")
        st.markdown("<br>", unsafe_allow_html=True)

        if filtered_ann:
            for item in filtered_ann:
                prio = item.get("priority", "Medium")
                badge_class = f"badge-{prio.lower()}"
                
                st.markdown(f"""
                    <div class="metric-card" style="margin-bottom: 1.2rem; padding: 1.5rem;">
                        <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                            <div>
                                <h3 style="color: #ffffff; margin: 0 0 0.4rem 0;">{item.get('title')}</h3>
                                <span class="badge {badge_class}">{prio} Priority</span>
                                &nbsp;•&nbsp; <span style="color: #94a3b8; font-size: 0.85rem;">📅 {item.get('date')}</span>
                                &nbsp;•&nbsp; <span style="color: #94a3b8; font-size: 0.85rem;">👤 {item.get('author', 'Admin')}</span>
                            </div>
                        </div>
                        <p style="color: #cbd5e1; margin-top: 1rem; font-size: 0.95rem; line-height: 1.5;">{item.get('description')}</p>
                    </div>
                """, unsafe_allow_html=True)

                c_del, c_edit = st.columns([1, 4])
                with c_del:
                    if st.button(f"🗑️ Delete #{item.get('id')}", key=f"del_ann_{item.get('id')}"):
                        updated_ann = [a for a in announcements if a.get("id") != item.get("id")]
                        write_json("announcements.json", updated_ann)
                        log_activity(user.get("username", "admin"), "Announcement Deleted", f"Deleted '{item.get('title')}'")
                        st.success(f"Deleted announcement '{item.get('title')}'")
                        st.rerun()
                st.divider()
        else:
            st.info("No announcements found.")

    # --- TAB 2: CREATE ANNOUNCEMENT ---
    with tab2:
        st.markdown('<div class="metric-card" style="padding: 2rem;">', unsafe_allow_html=True)
        st.subheader("📢 Create & Publish New Announcement")

        with st.form("create_announcement_form", clear_on_submit=True):
            ann_title = st.text_input("Announcement Title", placeholder="e.g. Annual Hackathon 2026 Registration")
            ann_desc = st.text_area("Detailed Announcement Description", placeholder="Enter full details...")
            
            c1, c2 = st.columns(2)
            with c1:
                ann_prio = st.selectbox("Priority Level", ["High", "Medium", "Low"])
            with c2:
                ann_author = st.text_input("Author Name", value=user.get("full_name", "Dr. Sarah Jenkins"))

            submit_ann = st.form_submit_button("Publish Announcement", use_container_width=True)

            if submit_ann:
                if not ann_title.strip() or not ann_desc.strip():
                    st.error("⚠️ Title and Description are required fields.")
                else:
                    new_ann = {
                        "id": f"ANN-{len(announcements) + 101:03d}",
                        "title": ann_title.strip(),
                        "description": ann_desc.strip(),
                        "date": datetime.now().strftime("%Y-%m-%d"),
                        "priority": ann_prio,
                        "author": ann_author.strip()
                    }
                    announcements.insert(0, new_ann)
                    write_json("announcements.json", announcements)
                    log_activity(user.get("username", "admin"), "Announcement Created", f"Published '{ann_title}'")
                    st.success(f"🎉 Announcement '{ann_title}' published successfully!")
                    st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)
