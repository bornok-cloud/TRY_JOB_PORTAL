# Online Job Portal Management System (Flask + MySQL)

This is a functional starter project for an **Online Job Portal Management System** built with:
- **Python Flask**
- **MySQL (XAMPP)**
- **PyMySQL connector**
- **HTML + Bootstrap templates**

## Included Modules

### Admin
- Homepage
- Login / Logout
- Manage Job Seekers
- Manage Employers
- Manage Posted Jobs
- Dashboard statistics

### Jobseeker
- Sign Up / Login / Logout
- Search Jobs
- Advanced Job Search (salary, experience, location)
- Manage Profile
- Resume Builder
- Resume Upload (PDF parser)
- Resume Scoring (keyword-based AI matching)
- Save Job feature
- Job recommendation engine
- Apply Online
- Interview status tracking
- Internal messaging

### Employer
- Sign Up / Login / Logout
- Post Jobs
- View number of applicants per job
- Applicant filtering dashboard
- Update application status
- Interview scheduling system
- Internal messaging

## Note About AI Matching
The included AI matching is a **simple keyword-based resume scoring system**. It is functional and suitable for a school/project system, but it is not a full machine-learning model.

## Note About Email Notification
The structure is ready for email notification configuration, but actual mail sending is **not yet wired in**. Internal messaging is included and working.

## Setup Guide

### 1) Start XAMPP
Open XAMPP and start:
- Apache
- MySQL

### 2) Create the database
Open phpMyAdmin and create:
- `job_portal_db`

Or run:
```sql
CREATE DATABASE job_portal_db;
```

### 3) Open the project folder
```bash
cd job_portal_flask
```

### 4) Create and activate virtual environment
```bash
python -m venv venv
```

Windows PowerShell:
```powershell
venv\Scripts\activate
```

### 5) Install dependencies
```bash
pip install -r requirements.txt
```

### 6) Configure environment
Copy `.env.example` to `.env` and edit:
- DB username
- DB password
- DB host
- DB name

Example:
```env
SECRET_KEY=your-secret-key
DB_USER=root
DB_PASSWORD=
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=job_portal_db
```

### 7) Run the project
```bash
python run.py
```

Then open:
- `http://127.0.0.1:5000`

## Important First Step After Running
Create users through signup first.

If you want an **admin account**, either:
1. insert it manually in the database, or
2. temporarily change one user's `role` in phpMyAdmin to `admin`.

## Main Project Structure
```text
job_portal_flask/
├── app/
│   ├── admin/
│   ├── auth/
│   ├── employer/
│   ├── jobseeker/
│   ├── main/
│   ├── static/
│   ├── templates/
│   ├── __init__.py
│   ├── models.py
│   └── utils.py
├── uploads/
├── config.py
├── requirements.txt
├── run.py
└── README.md
```

## Suggested Next Upgrades
- Add real email sending with Flask-Mail
- Add pagination
- Add CV download/view feature
- Add employer analytics charts
- Add AJAX live search
- Add role-based decorators
- Add password reset and email verification
- Add machine-learning recommendation engine

