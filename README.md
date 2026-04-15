# Student Management

A full-stack student management system with an Angular frontend and a Django REST backend. The project supports role-based access for admins, teachers, and students, and includes attendance tracking, subject performance, fee payments, and dropout-risk analysis.

## Overview

This repository contains two main applications:

- `Student-Management-FrontEnd-UI` - Angular 9 client application
- `Student-Managment-backend` - Django 5 REST API with JWT authentication

The frontend talks to the backend at `http://127.0.0.1:8000/api`, and the backend uses MySQL as its primary database.

## Features

- JWT-based login and protected routes
- Role-aware views for admin, teacher, and student users
- Student listing and student detail pages
- Subject management with attendance and marks tracking
- Payment tracking with overdue and paid status handling
- Attendance projection to estimate how many future classes are needed to stay above the threshold
- Dropout-risk scoring using rule-based checks, with optional CatBoost model support
- Teacher-specific filtering so teachers only see students and subjects they are responsible for

## Project Structure

```text
Student-Management/
|-- README.md
|-- Student-Management-FrontEnd-UI/
|   |-- src/
|   |-- package.json
|   `-- angular.json
`-- Student-Managment-backend/
    |-- enrollment_app/
    |-- smart_enrollment/
    |-- manage.py
    |-- requirements.txt
    `-- start_project.ps1
```

## Tech Stack

### Frontend

- Angular 9
- TypeScript
- Bootstrap 4
- RxJS

### Backend

- Django 5
- Django REST Framework
- Simple JWT
- MySQL
- CatBoost, NumPy, and Pandas for optional ML-based risk prediction

## Main Application Flow

1. Users authenticate through the backend JWT token endpoint.
2. The Angular app stores the access token and loads the current user profile.
3. Based on the user role:
   - admins can manage all students
   - teachers see only their assigned subjects and related students
   - students see only their own record
4. Student details combine academic data, attendance, payments, and risk analysis in one view.

## Backend API Highlights

Base URL:

```text
http://127.0.0.1:8000/api/
```

Important endpoints:

- `POST /api/auth/token/` - obtain JWT access and refresh tokens
- `POST /api/auth/refresh/` - refresh access token
- `GET /api/students/` - list students
- `GET /api/students/{id}/` - get one student
- `GET /api/students/profile/` - get current logged-in user profile
- `GET /api/students/{id}/attendance_projection/` - attendance advice
- `GET /api/students/{id}/risk/` - dropout-risk summary
- `GET /api/students/{id}/payments/` - list payments for a student
- `POST /api/students/{id}/payments/` - create a payment
- `GET /api/students/{id}/subjects/` - list subjects for a student
- `POST /api/students/{id}/subjects/` - create a subject
- `PATCH /api/subjects/{id}/` - update subject details

## Local Setup

### Prerequisites

- Node.js and npm
- Python 3.8+
- MySQL Server

## Backend Setup

Open a terminal in:

```powershell
cd "C:\Users\Crispin\Desktop\Student-Management\Student-Managment-backend"
```

Create and activate a virtual environment if needed:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install Python dependencies:

```powershell
pip install -r requirements.txt
```

Configure MySQL and make sure a database named `smart_enrollment_db` exists. The current settings file points Django to a local MySQL instance in [settings.py](C:/Users/Crispin/Desktop/Student-Management/Student-Managment-backend/smart_enrollment/settings.py).

Run migrations:

```powershell
python manage.py migrate
```

Create an admin user:

```powershell
python manage.py createsuperuser
```

Start the backend server:

```powershell
python manage.py runserver
```

The backend will be available at:

- `http://127.0.0.1:8000/`
- Admin panel: `http://127.0.0.1:8000/admin/`

### Optional Windows Helper

The backend includes a PowerShell helper script:

```powershell
.\start_project.ps1
```

This script can install dependencies, run migrations, create a superuser, export training data, and start the server.

## Frontend Setup

Open a second terminal in:

```powershell
cd "C:\Users\Crispin\Desktop\Student-Management\Student-Management-FrontEnd-UI"
```

Install dependencies:

```powershell
npm install
```

Start the Angular dev server:

```powershell
npm start
```

The frontend will usually be available at:

```text
http://localhost:4200/
```

The Angular environment currently expects the backend API at [environment.ts](C:/Users/Crispin/Desktop/Student-Management/Student-Management-FrontEnd-UI/src/environments/environment.ts).

## Authentication and Roles

The app is designed around three user types:

- `admin` - full access to all students and management screens
- `teacher` - access limited to assigned subjects and matching students
- `student` - access limited to the student's own data

The frontend reads the current profile from the backend profile endpoint and adapts the UI accordingly.

## Machine Learning Support

The backend can optionally use a CatBoost model for dropout-risk prediction.

Relevant files:

- [train_dropout_model.py](C:/Users/Crispin/Desktop/Student-Management/Student-Managment-backend/train_dropout_model.py)
- [training_data.csv](C:/Users/Crispin/Desktop/Student-Management/Student-Managment-backend/training_data.csv)

If a trained model exists at `enrollment_app/risk_model.cbm`, the backend attempts to use it during risk calculation. Otherwise it falls back to the built-in rule-based logic.

## Useful Commands

### Backend

```powershell
python manage.py runserver
python manage.py migrate
python manage.py createsuperuser
python manage.py export_training_csv
python train_dropout_model.py
```

### Frontend

```powershell
npm start
npm run build
npm test
```

## Notes

- The backend folder is named `Student-Managment-backend` in the current repository, including the spelling used on disk.
- The current backend settings file contains development-oriented local configuration, including MySQL connection details and `DEBUG = True`. Review and secure these settings before deploying.
- CORS is currently open for local development.

## Future Improvements

- Move secrets and database credentials into environment variables
- Add a root-level `.env` strategy and deployment guide
- Add API tests and frontend integration tests
- Add seeded demo data for faster onboarding
- Document production build and deployment steps
