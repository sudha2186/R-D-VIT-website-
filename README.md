# TechSprout - VIT Faculty Research Portal (Flask Version)

## Setup & Run

### 1. Install dependencies
```
pip install -r requirements.txt
```

### 2. Run the app
```
python app.py
```

### 3. Open in browser
Go to: http://127.0.0.1:5000

## Project Structure
```
flask_app/
├── app.py                  ← Flask backend (all routes + API)
├── requirements.txt        ← Python dependencies
├── faculty_metrics.xlsx    ← Faculty data
├── department_metrics.xlsx ← Department data
├── templates/
│   ├── base.html           ← Navbar + shared layout
│   ├── home.html           ← Home page
│   ├── faculty_dashboard.html
│   ├── faculty_profiles.html ← Search + profile view
│   ├── department.html     ← Department-wise faculty table
│   └── impact_metrics.html ← Bar chart + metrics table
└── static/
    └── profile_photos/     ← Default profile photo
```

## Pages
- `/`                  → Home
- `/faculty-dashboard` → Faculty Dashboard
- `/faculty-profiles`  → Search and view faculty profiles
- `/department`        → Department-wise faculty list
- `/impact-metrics`    → Charts and metrics by department
