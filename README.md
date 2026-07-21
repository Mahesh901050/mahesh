# 🎓 Student Smart Campus AI Management System

A production-grade, modular, responsive Streamlit web application powered by Python 3.12+, Custom CSS, Plotly graphics, and a robust thread-safe JSON Database (zero SQL / Mongo / SQLite dependencies).

![Campus Banner](assets/background.jpg)

---

## ✨ Features Highlight

- 🔑 **Authentication & Security:** Multi-role login (Admin / Faculty / Student), hashed passwords using `bcrypt`, session state retention, forgot password self-service.
- 📊 **Modern Dashboard:** Live KPI stat cards, glassmorphic UI design, Plotly pie/bar/line charts for attendance & department metrics, recent activity audit stream.
- 👨‍🎓 **Student Management:** Full CRUD (Add, Edit, Delete, Filter, Search), multi-field validation, CSV & JSON data exports.
- ✅ **Attendance Module:** Batch attendance marker with Present, Absent, Leave, Late statuses, department & date filters, real-time statistics.
- 📢 **Announcements & Notice Board:** Priority tagging (High, Medium, Low), category badges, expiry tracking, admin CRUD.
- 🧠 **AI Assistant Hub:**
  - AI Student Summary & Diagnostic Profiles
  - Attendance Risk Alert (< 75% debarment detector)
  - Smart Administrative Recommendations
  - Natural Language AI Search
  - Predictive Semester Attendance Forecasts
  - Executive AI Markdown Report Generator
- 📜 **Audit History Log:** Automated log of all platform interactions with timestamp and user details.
- ⚙️ **Settings & Security:** Profile updates, password changes, single-click full ZIP database backup & restore.

---

## 📁 Directory Structure

```
StudentSmartCampusAI/
│
├── app.py                 # Main entry point & sidebar router
├── login.py               # Login interface & password reset
├── register.py            # User registration form & validation
├── dashboard.py           # Dashboard analytics & Plotly charts
├── students.py            # Student CRUD directory & exports
├── attendance.py          # Attendance marker & breakdown charts
├── announcements.py       # Campus announcement board
├── notices.py             # Official bulletin notice board
├── ai_assistant.py        # Neural AI assistant & risk engine
├── history.py             # Activity audit trail
├── settings.py            # User preferences & DB backup
│
├── database/              # Thread-safe JSON database storage
│   ├── users.json
│   ├── students.json
│   ├── attendance.json
│   ├── announcements.json
│   ├── notices.json
│   └── history.json
│
├── utils/                 # Core backend utilities
│   ├── auth.py            # Bcrypt hashing & session manager
│   ├── database.py        # JSON atomic read/write & seed init
│   ├── helper.py          # Loggers, metric calculators & CSV converter
│   └── validation.py      # Regex & input form validators
│
├── assets/                # Visual styling & theme assets
│   ├── style.css          # Glassmorphism, custom CSS theme
│   ├── logo.png           # Campus branding logo
│   └── background.jpg     # Campus banner image
│
├── requirements.txt       # Dependencies manifest
├── runtime.txt            # Python 3.12.3 runtime spec
├── render.yaml            # Render deployment blueprint
└── README.md              # Project documentation
```

---

## 🚀 Quick Start (Local Setup)

### 1. Prerequisites
- Python 3.12 or higher installed.

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Launch the Application
```bash
streamlit run app.py
```

Open your browser at `http://localhost:8501`.

---

## 🔐 Default Demo Accounts

| Role | Username | Password |
|---|---|---|
| **Admin** | `admin` | `admin123` |
| **Faculty** | `faculty` | `faculty123` |

---

## ☁️ Deployment on Render

1. Push this workspace to your GitHub / GitLab repository.
2. Create a new **Web Service** on [Render](https://render.com).
3. Connect your repository. Render will automatically detect `render.yaml` or use the following build & start settings:
   - **Environment:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`
