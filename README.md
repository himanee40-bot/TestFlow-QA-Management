# TestFlow — Web-Based Software Testing & Quality Assurance Management System

TestFlow is a web application designed for software testing teams, QA automation engineers, and software engineering students. Built with **Python, Flask, SQLAlchemy, Bootstrap 5, and Chart.js**, TestFlow provides complete software testing lifecycle management: **Projects, Test Cases, Executions, Pass/Fail Metrics, Defect/Bug Tracking, Analytics, Reports, and PDF Exporting**.

---

## 🌟 Key Features

- **Role-Based Access Control (RBAC):**
  - **QA Manager:** Full QA system governance, project CRUD, test case & automation management, user account management.
  - **Tester:** Test case creation, execution logging, defect reporting.
  - **Bug Fixer (Developer):** Dedicated "Assigned Bugs" workspace, status progression (`IN PROGRESS`, `FIXED`), fix notes.
- **Project Management:** Project creation, tracking, status indicators (Active, On Hold, Completed).
- **Test Case Management:** Rich test case creation, module tagging, preconditions, steps, test data, expected outcomes, priority levels (Critical, High, Medium, Low).
- **Combinable Filters & Search:** Filter test cases simultaneously by Project, Priority, Status, and Module or keyword search.
- **Test Execution Engine:** Interactive test execution console with real-time result logging (`PASS`, `FAIL`, `BLOCKED`) and execution history audit trail.
- **Automated Bug Creation Prompt:** Failing a test automatically prompts the tester to log a bug pre-filled with test steps and error output.
- **Defect Lifecycle Management:** Full bug state machine: `OPEN -> ASSIGNED -> IN PROGRESS -> FIXED -> RETEST -> CLOSED` (or `REOPENED`).
- **Interactive Analytics:** Chart.js visual charts (Pass vs Fail doughnut chart, Bug Severity bar chart, Execution Trend line chart).
- **PDF Report Generation:** One-click ReportLab PDF export with quality statements and audit tables.

---

## 🔑 Demo Login Credentials

The application comes pre-seeded with three demo accounts:

| Role | Username | Password | Purpose / Access |
|---|---|---|---|
| **QA Manager** | `qa_manager` | `qa_manager123` | Full administrative & QA governance control, user management, project management |
| **Tester** | `tester` | `tester123` | Test case creation, test execution, defect reporting |
| **Bug Fixer** | `fixer` | `fixer123` | Developer workspace, resolving assigned defects |

---

## 🛠️ Technology Stack

- **Backend:** Python 3.13, Flask 3.0.2, Werkzeug (Password Hashing)
- **Database:** SQLite 3 with Flask-SQLAlchemy 3.1.1 ORM
- **Frontend:** HTML5, CSS3, JavaScript (ES6+), Bootstrap 5.3.2, Bootstrap Icons
- **Data Visualization:** Chart.js
- **PDF Generation:** ReportLab 4.1.0

---

## 🚀 Quick Start Guide

### 1. Clone or Download Repository
```bash
cd quick-nobel
```

### 2. Create & Activate Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux / macOS
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Seed Database & Run Application
```bash
python seed.py
python app.py
```
Open your browser and navigate to: **`http://127.0.0.1:5000`**

---

## 📂 Folder Structure

```
TestFlow/
├── app.py                  # Application factory, route registration & error handlers
├── config.py               # Flask configuration & database path bindings
├── database.py             # SQLAlchemy DB and LoginManager initialization
├── models.py               # Data models (User, Project, TestCase, TestExecution, Bug)
├── auth.py                 # Authentication blueprint & RBAC decorators
├── routes.py               # Core application routes, views & PDF exporter
├── seed.py                 # Database seeder script with demo accounts & sample data
├── requirements.txt        # Pinned Python package dependencies
├── README.md               # Complete project documentation
├── templates/              # Jinja2 HTML templates
│   ├── base.html           # Master layout with responsive sidebar
│   ├── login.html          # Login view with quick-fill buttons
│   ├── dashboard.html      # 8 KPI cards & activity feed
│   ├── projects.html       # Projects listing & modal
│   ├── project_details.html# Single project view & test suite tabs
│   ├── testcases.html      # Test cases table & combinable filters
│   ├── testcase_form.html  # Test case creation/edit form
│   ├── execute.html        # Test execution console & fail-bug prompt
│   ├── execution_history.html # Global audit trail of test runs
│   ├── bugs.html           # Defect directory & severity filters
│   ├── bug_details.html    # Defect details & lifecycle state transitions
│   ├── bug_form.html       # Bug report form with pre-filled test context
│   ├── bug_fixer.html      # Developer "Assigned Bugs" workspace
│   ├── reports.html        # Summary metrics & PDF export trigger
│   ├── analytics.html      # Chart.js visual charts
│   ├── users.html          # Admin user management
│   ├── 403.html            # Custom Forbidden error page
│   ├── 404.html            # Custom Not Found error page
│   └── 500.html            # Custom Server Error page
├── static/
│   ├── css/style.css       # Custom QA dark/light design system & status badges
│   └── js/dashboard.js     # Chart.js helper scripts
└── database/
    └── testflow.db         # SQLite database file
```

---

## 🔄 End-to-End QA Workflow Diagram

```mermaid
graph TD
    A[Admin creates Project] --> B[Tester adds Test Cases]
    B --> C[Tester Executes Test Case]
    C -->|Outcome: PASS| D[Dashboard Stats Update Live]
    C -->|Outcome: FAIL| E[System Prompts Bug Creation]
    E --> F[Bug Logged & Assigned to Bug Fixer]
    F --> G[Bug Fixer updates status to IN PROGRESS / FIXED]
    G --> H[Tester Retests & Verifies]
    H -->|Verified| I[Bug Status: CLOSED]
    H -->|Failed| J[Bug Status: REOPENED]
    I --> K[Generate Summary Report & Export PDF]
```

---

## 🔮 Future Enhancements

1. **Excel/CSV Import & Export:** Bulk import test cases from Excel files (`openpyxl`).
2. **Automated Selenium / Playwright Integration:** Execute web UI automation scripts directly from TestFlow.
3. **CI/CD Pipeline Webhooks:** Trigger automated test suite runs via GitHub Actions or Jenkins API webhooks.
4. **Email Notifications:** Automatic SMTP alerts when a bug is assigned or reopened.
