# Online Tuition Master & Lesson Management Platform
**Course:** COMP 21034 - Python Programming Certificate Course (Group 02)

## Setup Instructions for Team Members
1. Clone the repo: `git clone <repo-url>`
2. Switch to dev branch: `git checkout dev`
3. Create virtual environment: `python3 -m venv venv`
4. Activate venv:
   - Mac/Linux: `source venv/bin/activate`
   - Windows: `venv\Scripts\activate`
5. Install dependencies: `pip install -r requirements.txt`
6. Run migrations: `python manage.py migrate`
7. Start server: `python manage.py runserver`