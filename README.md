# TestFlow – Web-Based Software Testing & Quality Assurance Management System

**TestFlow** is a web-based QA management application built to simplify and organize the software testing lifecycle. It provides a centralized platform for managing projects, test cases, test executions, defects, analytics, and quality reports.

Developed using Python and Flask, TestFlow supports different user roles and helps QA teams manage testing activities from test case creation to defect resolution and reporting.

## Key Features

- **Role-Based Access Control (RBAC):** Separate access for QA Managers, Testers, and Bug Fixers.
- **Project Management:** Create, update, and track projects with status indicators.
- **Test Case Management:** Create and manage test cases with steps, preconditions, test data, expected results, and priorities.
- **Search and Filters:** Filter test cases by project, priority, status, and module.
- **Test Execution:** Record test results as PASS, FAIL, or BLOCKED, with execution history.
- **Defect Management:** Create, assign, track, and update bugs through their lifecycle.
- **Automated Bug Creation Prompt:** Failing a test prompts the tester to create a defect with relevant test context.
- **Bug Fixing Workspace:** Provides developers with an assigned-bugs workspace and status updates.
- **Interactive Analytics:** Visualize testing performance through charts for execution results, bug severity, and trends.
- **PDF Reports:** Generate downloadable QA reports using ReportLab.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend Framework | Flask |
| ORM / Database | Flask-SQLAlchemy, SQLite |
| Frontend | HTML5, CSS3, JavaScript |
| UI Framework | Bootstrap 5 |
| Data Visualization | Chart.js |
| PDF Generation | ReportLab |
| Browser Automation | Selenium |

## Application Screenshots

Screenshots will be added here to demonstrate the actual application interface and features.

<!-- Add screenshots of the dashboard, projects, test cases, bug management, analytics, and reports here. -->

## Demo Login Credentials

The application includes sample accounts for exploring its role-based functionality.

| Role | Username | Password |
|---|---|---|
| QA Manager | `qa_manager` | `qa_manager123` |
| Tester | `tester` | `tester123` |
| Bug Fixer | `fixer` | `fixer123` |

**Note:** These are demonstration credentials for the seeded sample database. Do not use them for a production deployment.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/himanee40-bot/TestFlow-QA-Management.git
cd TestFlow-QA-Management
```

### 2. Create a virtual environment

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows**

```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Create your local configuration file

Copy the example configuration:

**macOS / Linux**

```bash
cp config.example.py config.py
```

**Windows**

```bash
copy config.example.py config.py
```

For a production deployment, configure your own secret key and database credentials through environment variables.

### 5. Initialize sample data

```bash
python seed.py
```

### 6. Run the application

```bash
python app.py
```

Open your browser and visit:

`http://127.0.0.1:5000`

## Project Structure

```text
TestFlow-QA-Management/
│
├── app.py
├── auth.py
├── config.example.py
├── database.py
├── models.py
├── routes.py
├── seed.py
├── requirements.txt
├── README.md
│
├── automation/
│   └── scripts/
│
├── reports/
│   └── generated/
│
├── static/
│   ├── css/
│   └── js/
│
└── templates/
    ├── dashboard.html
    ├── projects.html
    ├── testcases.html
    ├── execute.html
    ├── bugs.html
    ├── analytics.html
    └── ...
```

## End-to-End QA Workflow

```mermaid
flowchart TD
    A[QA Manager Creates Project] --> B[Tester Creates Test Cases]
    B --> C[Tester Executes Test Cases]
    C --> D{Execution Result}
    D -->|PASS| E[Dashboard Metrics Updated]
    D -->|FAIL| F[Bug Creation Prompt]
    F --> G[Bug Logged and Assigned]
    G --> H[Bug Fixer Updates Status]
    H --> I[Tester Retests]
    I --> J{Retest Result}
    J -->|Passed| K[Bug Closed]
    J -->|Failed| L[Bug Reopened]
    K --> M[Generate QA Report]
    L --> H
```

## Future Enhancements

- Excel/CSV import and export for test cases.
- Expanded Selenium and Playwright automation integration.
- CI/CD integration with GitHub Actions and Jenkins.
- Email notifications for bug assignments and status updates.

## Author

**Himanee Nipurte**

[GitHub Profile](https://github.com/himanee40-bot)

---

*TestFlow – Simplifying software testing and quality assurance management.*

## 📸 Application Screenshots

### 1. Dashboard
![Dashboard](screenshots/Dashboard.png)

### 2. Project Management
![Project Directory](screenshots/Project%20Directory.png)

### 3. Test Case Management
![Test Case Repository](screenshots/Test%20case%20repository.png)

### 4. Execution History
![Execution History](screenshots/Execution%20history.png)

### 5. Bug and Defect Management
![Bugs and Defects](screenshots/Bugs%20and%20Defect.png)

### 6. Bug Fixer Workspace
![Bug Fixer](screenshots/Bugs%20Fixer.png)

### 7. Automation Testing
![Automation Testing](screenshots/Automation%20Testing.png)

### 8. Reports
![Reports](screenshots/Reports.png)

### 9. Analytics Dashboard
![Analytics](screenshots/Analytics.png)

### 10. User Management
![User Management](screenshots/System%20user%20management.png)

### 11. Sample QA Report
![Sample Report](screenshots/Sample%20report.png)

### 12. Defect Details
![Defect Details](screenshots/Defect%20details.png)
