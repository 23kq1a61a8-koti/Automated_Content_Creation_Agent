 
import streamlit as st
import sqlite3
from datetime import datetime, date, time
from pathlib import Path
import uuid
from content_engine import generate_content

DB_PATH = Path(__file__).with_name("content_schedule.db")
UPLOAD_DIR = Path(__file__).with_name("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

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

        # Add image_path to existing databases safely
        columns = [
            row[1] for row in
            con.execute("PRAGMA table_info(posts)").fetchall()
        ]
        if "image_path" not in columns:
            con.execute("ALTER TABLE posts ADD COLUMN image_path TEXT")

init_db()

st.set_page_config(
    page_title="AI Content Agent",
    page_icon="🗓️",
    layout="wide"
)

st.title("🤖 Automated Content Creation and Scheduling Agent")
st.caption("Create content, upload photos and organize social-media posts.")

with st.sidebar:
    st.header("Project controls")
    st.info(
        "This application stores posts and uploaded photos locally. "
        "It does not publish directly to social-media accounts."
    )

tab1, tab2, tab3 = st.tabs([
    "✨ Create Content",
    "🗓️ Schedule Posts",
    "📊 Dashboard"
])

# CREATE CONTENT
with tab1:
    st.subheader("Create your social-media post")

    topic = st.text_input(
        "Enter your topic or describe your photo",
        placeholder="Example: College memories"
    )

    platform = st.selectbox(
        "Choose platform",
        ["Instagram", "Facebook", "LinkedIn", "X (Twitter)"]
    )

    tone = st.selectbox(
        "Choose writing tone",
        ["Friendly", "Professional", "Motivational", "Educational"]
    )

    audience = st.text_input(
        "Target audience",
        placeholder="Example: College students"
    )

    st.markdown("### 📷 Upload your photo")

    uploaded_photo = st.file_uploader(
        "Choose an image",
        type=["jpg", "jpeg", "png"]
    )

    if uploaded_photo:
        st.image(
            uploaded_photo,
            caption="Your uploaded photo",
            use_container_width=True
        )

    if st.button("Generate Content", type="primary"):
        if not topic.strip():
            st.warning("Please enter a topic or photo description.")
        else:
            result = generate_content(
                topic.strip(),
                platform,
                tone,
                audience.strip()
            )

            image_path = ""

            if uploaded_photo:
                extension = Path(uploaded_photo.name).suffix.lower()
                filename = f"{uuid.uuid4().hex}{extension}"
                saved_path = UPLOAD_DIR / filename

                saved_path.write_bytes(uploaded_photo.getvalue())
                image_path = str(saved_path)

            st.session_state["generated"] = {
                "topic": topic.strip(),
                "platform": platform,
                "caption": result["caption"],
                "hashtags": result["hashtags"],
                "image_path": image_path
            }

            st.success("Content generated successfully!")

    if "generated" in st.session_state:
        item = st.session_state["generated"]

        st.markdown("### Generated Post")

        if item.get("image_path") and Path(item["image_path"]).is_file():
            st.image(item["image_path"], width=350)

        caption = st.text_area(
            "Edit your caption",
            value=item["caption"],
            height=150,
            key="caption_edit"
        )

        hashtags = st.text_input(
            "Edit your hashtags",
            value=item["hashtags"],
            key="hashtags_edit"
        )

        item["caption"] = caption
        item["hashtags"] = hashtags

        st.success("You can now schedule your post in the Schedule Posts tab.")

# SCHEDULE POSTS
with tab2:
    st.subheader("Schedule your post")

    if "generated" not in st.session_state:
        st.info("First generate content in the Create Content tab.")
    else:
        item = st.session_state["generated"]

        st.write("Platform:", item["platform"])
        st.write("Topic:", item["topic"])

        if item.get("image_path") and Path(item["image_path"]).is_file():
            st.image(item["image_path"], width=300)

        schedule_date = st.date_input(
            "Schedule date",
            min_value=date.today(),
            value=date.today()
        )

        schedule_time = st.time_input(
            "Schedule time",
            value=time(18, 0)
        )

        if st.button("Save Scheduled Post", type="primary"):
            when = datetime.combine(schedule_date, schedule_time)

            with connect() as con:
                con.execute("""
                    INSERT INTO posts
                    (topic, platform, caption, hashtags,
                     scheduled_at, status, created_at, image_path)
                    VALUES (?, ?, ?, ?, ?, 'Scheduled', ?, ?)
                """, (
                    item["topic"],
                    item["platform"],
                    item["caption"],
                    item["hashtags"],
                    when.isoformat(timespec="minutes"),
                    datetime.now().isoformat(timespec="seconds"),
                    item.get("image_path", "")
                ))

            st.success("Post and photo details saved successfully!")
            st.session_state.pop("generated", None)

# DASHBOARD
with tab3:
    st.subheader("Post Management Dashboard")

    with connect() as con:
        rows = con.execute("""
            SELECT id, topic, platform, caption, hashtags,
                   scheduled_at, status, image_path
            FROM posts
            ORDER BY scheduled_at DESC
        """).fetchall()

    if not rows:
        st.info("No posts scheduled yet.")
    else:
        total = len(rows)
        scheduled = sum(1 for r in rows if r[6] == "Scheduled")
        published = sum(1 for r in rows if r[6] == "Published")

        c1, c2, c3 = st.columns(3)
        c1.metric("Total Posts", total)
        c2.metric("Scheduled", scheduled)
        c3.metric("Marked Published", published)

        for row in rows:
            pid, topic, platform, caption, hashtags, scheduled_at, status, image_path = row

            with st.expander(
                f"{platform} | {topic} | {scheduled_at} | {status}"
            ):
                if image_path and Path(image_path).is_file():
                    st.image(image_path, width=350)

                st.write("Caption:", caption)
                st.write("Hashtags:", hashtags)
                st.caption(f"Post ID: {pid}")

                col1, col2 = st.columns(2)

                if status != "Published":
                    if col1.button("Mark as Published", key=f"pub{pid}"):
                        with connect() as con:
                            con.execute(
                                "UPDATE posts SET status='Published' WHERE id=?",
                                (pid,)
                            )
                        st.rerun()

                if col2.button("Delete Post", key=f"del{pid}"):
                    with connect() as con:
                        con.execute(
                            "DELETE FROM posts WHERE id=?", (pid,)
                        )

                    st.rerun()

st.divider()
st.caption(
    "Academic prototype: posts and photos are stored locally. "
    "Automatic social-media publishing requires approved platform APIs."
)
