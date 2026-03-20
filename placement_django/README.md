# 🎓 Automated Campus Placement Management System
### Django Version — MCA Final Year Major Project
**Tech Stack:** Python · Django 4.2 · SQLite · Bootstrap 5 · Chart.js

---

## 📁 Project Structure

```
placement_django/
│
├── manage.py                        # Django management CLI
├── setup.py                         # One-click setup script
├── requirements.txt                 # Python dependencies
├── pythonanywhere_wsgi.py           # WSGI config template
│
├── placement_system/                # Django project config
│   ├── settings.py                  # All settings
│   ├── urls.py                      # Root URL config
│   └── wsgi.py                      # WSGI entry point
│
└── placement_portal/                # Main Django app
    ├── models.py                    # Database models (ORM)
    ├── views.py                     # All view functions
    ├── urls.py                      # App URL patterns
    ├── forms.py                     # All Django forms
    ├── admin.py                     # Django admin config
    ├── apps.py                      # App configuration
    ├── migrations/                  # Auto-generated migrations
    ├── static/
    │   ├── css/style.css            # Complete stylesheet
    │   └── js/main.js               # JavaScript utilities
    └── templates/placement/
        ├── base.html                # Shared layout
        ├── index.html               # Landing page
        ├── login.html               # Login page
        ├── register_student.html    # Student registration
        ├── register_company.html    # Company registration
        ├── admin_dashboard.html     # Admin overview
        ├── admin_students.html      # Manage students
        ├── admin_companies.html     # Manage companies
        ├── admin_jobs.html          # Approve/reject jobs
        ├── admin_report.html        # Placement charts
        ├── student_dashboard.html   # Student home
        ├── student_profile.html     # Edit profile
        ├── student_jobs.html        # Browse jobs
        ├── student_applications.html# Track applications
        ├── company_dashboard.html   # Company home
        ├── company_post_job.html    # Post a job
        ├── company_jobs.html        # List jobs
        ├── company_applications.html# Review applicants
        └── 404.html                 # Error page
```

---

## 🗃️ Database Models

| Model        | Description                                            |
|--------------|--------------------------------------------------------|
| `User`       | Django built-in — handles login/auth automatically    |
| `Student`    | Profile: CGPA, department, resume, skills, placed flag |
| `Company`    | Profile: name, industry, approval status               |
| `Job`        | Posting: title, salary, CGPA filter, status            |
| `Application`| Links student ↔ job with status tracking               |
| `Placement`  | Confirmed offers with package details                  |

---

## ⚙️ Deploy to PythonAnywhere — Step by Step

### Step 1 — Upload the project

In PythonAnywhere **Files** tab, upload `placement_django.zip` then open a **Bash console**:

```bash
cd ~
unzip placement_django.zip
cd placement_django
```

---

### Step 2 — Create a virtual environment

```bash
mkvirtualenv --python=/usr/bin/python3.10 myenv
workon myenv
```

---

### Step 3 — Run the setup script

```bash
python setup.py
```

This will automatically:
- Install all dependencies
- Create the SQLite database
- Run all migrations
- Collect static files
- Ask you to create a superuser (admin) account

When prompted for superuser:
```
Username: admin
Email: admin@placement.edu
Password: (choose something strong)
```

---

### Step 4 — Configure the Web app

1. Go to **Web** tab → **Add a new web app**
2. Choose **Manual configuration**
3. Choose **Python 3.10**

**WSGI file** — click the WSGI file link and replace everything with:

```python
import sys, os

path = '/home/YOUR_USERNAME/placement_django'
if path not in sys.path:
    sys.path.insert(0, path)

os.environ['DJANGO_SETTINGS_MODULE'] = 'placement_system.settings'
os.environ['DEBUG'] = 'False'

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

Replace `YOUR_USERNAME` with your PythonAnywhere username (e.g. `priyanshur0410`).

---

**Static files** — In the Web tab, scroll to Static Files and add:

| URL        | Directory                                              |
|------------|--------------------------------------------------------|
| `/static/` | `/home/YOUR_USERNAME/placement_django/staticfiles/`    |
| `/media/`  | `/home/YOUR_USERNAME/placement_django/media/`          |

---

### Step 5 — Reload and visit

Click the green **Reload** button.

Visit: `https://YOUR_USERNAME.pythonanywhere.com`

---

## 🔑 Login Credentials

| Role    | How to create                                          |
|---------|--------------------------------------------------------|
| Admin   | Created during `setup.py` (superuser)                 |
| Student | Register at `/register/student/`                      |
| Company | Register at `/register/company/` then admin approves  |

### Admin access
- Custom dashboard: `/admin-panel/`
- Django built-in admin: `/admin/` ← **full CRUD on all models**

---

## 🌐 URL Reference

| URL                            | Description                  |
|--------------------------------|------------------------------|
| `/`                            | Landing page                 |
| `/login/`                      | Login (all roles)            |
| `/logout/`                     | Logout                       |
| `/register/student/`           | Student registration         |
| `/register/company/`           | Company registration         |
| `/dashboard/`                  | Role-based redirect          |
| `/admin-panel/`                | Custom admin dashboard       |
| `/admin-panel/students/`       | Manage students              |
| `/admin-panel/companies/`      | Approve companies            |
| `/admin-panel/jobs/`           | Approve jobs                 |
| `/admin-panel/report/`         | Placement statistics         |
| `/student/dashboard/`          | Student home                 |
| `/student/profile/`            | Edit profile & resume        |
| `/student/jobs/`               | Browse eligible jobs         |
| `/student/applications/`       | Track applications           |
| `/company/dashboard/`          | Company home                 |
| `/company/jobs/post/`          | Post a job                   |
| `/company/jobs/`               | List jobs                    |
| `/company/applications/<id>/`  | Review applicants            |
| `/admin/`                      | Django built-in admin        |

---

## 🔒 Security Features

- Django's built-in CSRF protection on every form
- Passwords hashed with PBKDF2 (Django default)
- Role-based access via custom decorators
- `DEBUG=False` enforced on PythonAnywhere
- WhiteNoise serves static files securely
- File upload restricted to `/media/` directory

---

## 🖥️ Run Locally (Windows/Mac/Linux)

```bash
# 1. Create virtual environment
python -m venv venv

# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run migrations
python manage.py migrate

# 4. Create admin account
python manage.py createsuperuser

# 5. Run development server
python manage.py runserver

# Visit: http://127.0.0.1:8000
```

---

## ✅ Flask vs Django — What Changed

| Feature         | Flask (old)              | Django (new)               |
|-----------------|--------------------------|----------------------------|
| Database        | Raw SQL + MySQL          | ORM + SQLite (zero config) |
| Auth            | Manual sessions + bcrypt | Built-in `django.contrib.auth` |
| Admin panel     | Custom built             | Free at `/admin/`          |
| Forms           | Manual HTML              | Django Forms with validation |
| Migrations      | Manual `database.sql`    | `makemigrations` / `migrate` |
| Deployment      | Manual WSGI setup        | Native PythonAnywhere support |
| CSRF protection | Manual                   | Automatic on all forms     |
