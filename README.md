# Automated Content Creation and Scheduling Agent

## Project overview
A beginner-friendly academic prototype that generates social-media captions and hashtags from a user topic, lets the user edit the content, saves a post schedule, and tracks post status in a dashboard.

## Features
- Topic-based caption generation
- Platform selection: Instagram, Facebook, LinkedIn and X
- Tone selection: Friendly, Professional, Motivational and Educational
- Hashtag generation
- Date/time scheduling
- SQLite database storage
- Dashboard to view, mark as published, and delete posts

## Requirements
- Python 3.9 or later
- Internet connection for installing Streamlit (not needed after installation)

## Run on Windows
1. Install Python from https://www.python.org/downloads/
2. During installation, tick **Add Python to PATH**.
3. Extract this ZIP file.
4. Open the extracted folder.
5. Click the folder address bar, type `cmd`, and press Enter.
6. Run:
   ```
   py -m pip install -r requirements.txt
   py -m streamlit run app.py
   ```
7. The app opens in your browser, usually at `http://localhost:8501`.

If `py` does not work, try replacing `py` with `python`.

## Important academic note
The included generator is a lightweight template-based baseline so the demo works without a paid API key. It demonstrates the complete content workflow, but it is not a trained deep-learning model. In your report and viva, describe it honestly as a rule/template-based content-generation baseline with automated hashtag extraction. A genuine LLM integration can be added as an extension.

## Limitations
- Posts are saved locally; the app does not publish to social-media accounts.
- Automatic publishing needs official platform APIs, permissions, and credentials.
- The local SQLite database is created automatically as `content_schedule.db`.

## Suggested future enhancements
- Integrate a language model for richer AI-generated content.
- Add user login and role management.
- Add calendar view and notification reminders.
- Connect official social-media publishing APIs.
- Add analytics for engagement metrics.
