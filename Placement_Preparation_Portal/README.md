# PrepPath – Placement Preparation Portal

A full-stack student web application for placement preparation.

## Features
- Student registration and login
- Password hashing
- Aptitude and technical MCQ quizzes
- Automatic scoring and saved quiz history
- Student dashboard with attempt and point summaries
- HR interview question practice

## Technology
- Frontend: HTML, CSS, Bootstrap 5
- Backend: Python Flask
- Database: SQLite

## Run locally
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Create a virtual environment: `python -m venv .venv`
4. Activate it:
   - Windows: `.venv\\Scripts\\activate`
   - macOS/Linux: `source .venv/bin/activate`
5. Install packages: `pip install -r requirements.txt`
6. Start: `python app.py`
7. Visit `http://127.0.0.1:5000` and register an account.

The SQLite database is created automatically.

## GitHub upload
Upload the project folder contents. Do not upload `.venv`, `__pycache__`, `portal.db`, or secret credentials.
Before public deployment, replace the development secret key, use an environment variable, and disable Flask debug mode.
