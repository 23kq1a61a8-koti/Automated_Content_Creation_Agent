import streamlit as st
import sqlite3
from datetime import datetime, date, time
from pathlib import Path
from content_engine import generate_content

DB_PATH = Path(__file__).with_name("content_schedule.db")

def connect():
    return sqlite3.connect(DB_PATH)

def init_db():
    with connect() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic TEXT NOT NULL,
                platform TEXT NOT NULL,
                caption TEXT NOT NULL,
                hashtags TEXT NOT NULL,
                scheduled_at TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Scheduled',
                created_at TEXT NOT NULL
            )
        """)

init_db()
st.set_page_config(page_title="AI Content Agent", page_icon="🗓️", layout="wide")
st.title("🤖 Automated Content Creation and Scheduling Agent")
st.caption("A student-friendly AIML project demo for generating and organizing social-media content.")

with st.sidebar:
    st.header("Project controls")
    st.info("This demo stores scheduled posts locally in SQLite. It does not publish directly to social-media accounts.")

tab1, tab2, tab3 = st.tabs(["✨ Create content", "🗓️ Schedule posts", "📊 Dashboard"])

with tab1:
    st.subheader("Generate social-media content")
    topic = st.text_input("Enter your topic", placeholder="Example: Importance of learning AI")
    platform = st.selectbox("Choose platform", ["Instagram", "Facebook", "LinkedIn", "X (Twitter)"])
    tone = st.selectbox("Choose writing tone", ["Friendly", "Professional", "Motivational", "Educational"])
    audience = st.text_input("Target audience", placeholder="Example: College students")
    if st.button("Generate content", type="primary"):
        if not topic.strip():
            st.warning("Please enter a topic first.")
        else:
            result = generate_content(topic.strip(), platform, tone, audience.strip())
            st.session_state["generated"] = {"topic": topic.strip(), "platform": platform,
                "caption": result["caption"], "hashtags": result["hashtags"]}
            st.success("Content generated. Review and edit it before scheduling.")

    if "generated" in st.session_state:
        item = st.session_state["generated"]
        st.markdown("#### Generated caption")
        caption = st.text_area("Caption (editable)", value=item["caption"], height=180, key="caption_edit")
        hashtags = st.text_input("Hashtags (editable)", value=item["hashtags"], key="hashtags_edit")
        st.session_state["generated"]["caption"] = caption
        st.session_state["generated"]["hashtags"] = hashtags

with tab2:
    st.subheader("Schedule a post")
    if "generated" not in st.session_state:
        st.info("First generate content in the Create content tab.")
    else:
        item = st.session_state["generated"]
        st.write(f"**Platform:** {item['platform']}  |  **Topic:** {item['topic']}")
        schedule_date = st.date_input("Schedule date", min_value=date.today(), value=date.today())
        schedule_time = st.time_input("Schedule time", value=time(18, 0))
        if st.button("Save scheduled post", type="primary"):
            when = datetime.combine(schedule_date, schedule_time)
            with connect() as con:
                con.execute("""INSERT INTO posts
                    (topic, platform, caption, hashtags, scheduled_at, status, created_at)
                    VALUES (?, ?, ?, ?, ?, 'Scheduled', ?)""",
                    (item["topic"], item["platform"], item["caption"], item["hashtags"],
                     when.isoformat(timespec="minutes"), datetime.now().isoformat(timespec="seconds")))
            st.success("Post saved to your local schedule.")
            st.session_state.pop("generated", None)

with tab3:
    st.subheader("Post management dashboard")
    with connect() as con:
        rows = con.execute("""SELECT id, topic, platform, caption, hashtags, scheduled_at, status
                              FROM posts ORDER BY scheduled_at DESC""").fetchall()
    if not rows:
        st.info("No posts scheduled yet. Create your first post.")
    else:
        total = len(rows)
        scheduled = sum(1 for r in rows if r[6] == "Scheduled")
        published = sum(1 for r in rows if r[6] == "Published")
        c1, c2, c3 = st.columns(3)
        c1.metric("Total posts", total)
        c2.metric("Scheduled", scheduled)
        c3.metric("Marked published", published)
        for row in rows:
            pid, topic, platform, caption, hashtags, scheduled_at, status = row
            with st.expander(f"{platform} · {topic} · {scheduled_at} · {status}"):
                st.write(caption)
                st.write(hashtags)
                st.caption(f"Post ID: {pid}")
                col1, col2 = st.columns(2)
                if status != "Published" and col1.button("Mark as published", key=f"pub{pid}"):
                    with connect() as con:
                        con.execute("UPDATE posts SET status='Published' WHERE id=?", (pid,))
                    st.rerun()
                if col2.button("Delete post", key=f"del{pid}"):
                    with connect() as con:
                        con.execute("DELETE FROM posts WHERE id=?", (pid,))
                    st.rerun()

st.divider()
st.caption("Academic prototype: scheduling is stored in the app; automatic publishing requires approved platform APIs and credentials.")
