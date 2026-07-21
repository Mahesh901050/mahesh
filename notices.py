import streamlit as st
from datetime import datetime, date
from utils.database import read_json, write_json
from utils.helper import log_activity

def render_notices():
    st.markdown("""
        <div class="campus-header">
            <div>
                <h1>📄 Official Notice Board</h1>
                <p>Manage administrative notices, exam schedules, and deadline alerts</p>
            </div>
            <div>
                <span class="badge badge-low" style="font-size: 0.9rem; padding: 0.5rem 1rem;">Bulletin Board</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

    notices = read_json("notices.json")
    user = st.session_state.get("user", {})

    tab1, tab2 = st.tabs(["📄 Active Notices", "➕ Add New Notice"])

    # --- TAB 1: VIEW & SEARCH NOTICES ---
    with tab1:
        n_search = st.text_input("🔍 Search Notices", placeholder="Type title or category...")
        n_cat_filter = st.selectbox("Category Filter", ["All Categories", "Academic", "Exam", "Event", "General", "Sports"])

        filtered_notices = notices
        if n_search.strip():
            q = n_search.strip().lower()
            filtered_notices = [n for n in filtered_notices if q in n.get("title", "").lower() or q in n.get("description", "").lower()]

        if n_cat_filter != "All Categories":
            filtered_notices = [n for n in filtered_notices if n.get("category") == n_cat_filter]

        st.markdown(f"**Showing {len(filtered_notices)} Notices**")
        st.markdown("<br>", unsafe_allow_html=True)

        if filtered_notices:
            for item in filtered_notices:
                cat = item.get("category", "General")
                expiry = item.get("expiry_date", "No Expiry")
                
                st.markdown(f"""
                    <div class="metric-card" style="margin-bottom: 1.2rem; padding: 1.5rem; border-left: 4px solid #f59e0b;">
                        <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                            <div>
                                <h3 style="color: #ffffff; margin: 0 0 0.4rem 0;">{item.get('title')}</h3>
                                <span class="badge badge-medium">🏷️ {cat}</span>
                                &nbsp;•&nbsp; <span style="color: #94a3b8; font-size: 0.85rem;">🗓️ Posted: {item.get('created_at', 'N/A')}</span>
                                &nbsp;•&nbsp; <span style="color: #f87171; font-size: 0.85rem;">⏳ Expiry Date: {expiry}</span>
                            </div>
                        </div>
                        <p style="color: #cbd5e1; margin-top: 1rem; font-size: 0.95rem; line-height: 1.5;">{item.get('description')}</p>
                    </div>
                """, unsafe_allow_html=True)

                nd_col1, nd_col2 = st.columns([1, 4])
                with nd_col1:
                    if st.button(f"🗑️ Delete #{item.get('id')}", key=f"del_ntc_{item.get('id')}"):
                        updated_notices = [n for n in notices if n.get("id") != item.get("id")]
                        write_json("notices.json", updated_notices)
                        log_activity(user.get("username", "admin"), "Notice Deleted", f"Deleted notice '{item.get('title')}'")
                        st.success(f"Deleted notice '{item.get('title')}'")
                        st.rerun()
                st.divider()
        else:
            st.info("No notices available.")

    # --- TAB 2: ADD NOTICE ---
    with tab2:
        st.markdown('<div class="metric-card" style="padding: 2rem;">', unsafe_allow_html=True)
        st.subheader("➕ Add New Notice to Bulletin Board")

        with st.form("add_notice_form", clear_on_submit=True):
            ntc_title = st.text_input("Notice Title", placeholder="e.g. Mid-Semester Examination Schedule Released")
            ntc_desc = st.text_area("Notice Description", placeholder="Enter notice details...")
            
            nc1, nc2 = st.columns(2)
            with nc1:
                ntc_cat = st.selectbox("Category", ["Academic", "Exam", "Event", "General", "Sports"])
            with nc2:
                ntc_expiry = st.date_input("Expiry Date", value=datetime.now())

            submit_ntc = st.form_submit_button("Post Notice", use_container_width=True)

            if submit_ntc:
                if not ntc_title.strip() or not ntc_desc.strip():
                    st.error("⚠️ Title and Description are required fields.")
                else:
                    new_notice = {
                        "id": f"NTC-{len(notices) + 101:03d}",
                        "title": ntc_title.strip(),
                        "description": ntc_desc.strip(),
                        "category": ntc_cat,
                        "expiry_date": ntc_expiry.strftime("%Y-%m-%d"),
                        "created_at": datetime.now().strftime("%Y-%m-%d")
                    }
                    notices.insert(0, new_notice)
                    write_json("notices.json", new_notice if False else notices)
                    log_activity(user.get("username", "admin"), "Notice Created", f"Created notice '{ntc_title}'")
                    st.success(f"🎉 Notice '{ntc_title}' posted successfully!")
                    st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)
