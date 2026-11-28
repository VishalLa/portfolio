---
title: Hospital Management System
tech: [Python, Flask, Flask-RESTful, Flask-SQLAlchemy, SQLite, Flask-Login, Flask-Bcrypt, Flask-WTF, Jinja2, APScheduler, HTML, CSS, JavaScript]
link: https://github.com/VishalLa/23f2003086_MAD1-project--Hospital-Management-System-
github: https://github.com/VishalLa/23f2003086_MAD1-project--Hospital-Management-System-
year: 2025
---

## Overview
A role-based hospital management web application built with Flask, server-rendered Jinja templates, and a REST API. It supports hospital administrators, doctors, and patients with workflows for managing departments, doctor availability, appointments, and patient treatment history.

## Problem it solves
Hospital appointment coordination requires patients to find the right department and doctor, doctors to publish available time slots, and administrators to maintain staff and patient records. This application brings those workflows into one system and keeps appointment status and treatment records connected to the relevant patient and doctor.

## Key features
- **Three role-based experiences:** Separate login and dashboard flows for administrators, doctors, and patients.
- **Patient registration and authentication:** Registration forms, password hashing, and Flask-Login session management.
- **Department and doctor directory:** Admins manage departments and doctors; patients can view departments, doctor details, and available shifts.
- **Doctor scheduling:** Doctors manage morning/evening availability by date. A scheduled job prepares availability records for the current week.
- **Appointment booking:** Patients book a doctor, date, and shift. The API checks availability, account status, and existing booked slots before creating an appointment.
- **Appointment lifecycle:** Doctors can view assigned and upcoming appointments, update treatment history, complete or cancel appointments; patients can review history and cancel bookings.
- **Treatment records:** Appointment-linked records can store tests, diagnosis, prescription, and follow-up date.
- **Administration:** Manage doctor and patient records, departments, blacklist status, and overview dashboards.
- **Search and dashboards:** Role-specific pages provide search and summaries of relevant appointments and records.
- **Scheduled maintenance:** APScheduler marks past booked appointments as missed and refreshes weekly doctor availability.

## Frontend
The frontend uses **Flask with Jinja2 templates** rather than a separate JavaScript single-page application. `templates/` contains page layouts for authentication, admin dashboards, doctor workflows, patient booking/history, and department details. Flask controllers render pages and pass template data to those views.

HTML forms are defined and validated with **Flask-WTF / WTForms**. Static assets in `static/css/` and `static/js/` provide page styling and browser-side interactions. The server-rendered pages also call the app's JSON API where dashboards or user interactions need to load or update data.

## Backend and application structure
`app.py` creates and configures the Flask app, initializes SQLAlchemy, login management, and the scheduler, registers page blueprints, registers Flask-RESTful endpoints, and creates the database tables. The local development server runs on port 5000.

- **Page controllers (`applications/controllers/`):** Flask blueprints for the landing/auth pages, admin pages, patient pages, doctor pages, and department/doctor discovery. They coordinate form submissions, call internal API endpoints where appropriate, and render templates.
- **REST API (`applications/API/`):** Flask-RESTful `Resource` classes return and update JSON data. APIs are grouped into `admin_api`, `doctor_api`, `patient_api`, and `department_api`; `index_api.py` includes patient registration. `app.py` registers these resources under the `/api` prefix.
- **Database models (`applications/models.py`):** SQLAlchemy models define `Admin`, `Doctor`, `Patient`, `Department`, `Appointment`, `Treatment`, and `DoctorAvailability`, along with their foreign keys and relationships. Appointments connect patients and doctors; a treatment is associated with an appointment; availability records represent morning and evening shifts for a doctor and date.
- **Database extension (`applications/database.py`):** Creates the Flask-SQLAlchemy and Bcrypt extension instances that are initialized by the application.
- **Forms (`applications/forms.py`):** WTForms definitions handle login and patient registration inputs, including required values, email format, and password confirmation.
- **Configuration (`applications/config.py`):** Sets the SQLite database location and development API configuration.
- **Scheduling (`applications/scheduler_manager.py`, `applications/tasks.py`):** APScheduler registers periodic jobs. Past appointments still marked booked become missed, and weekly availability rows are generated for active doctors.
- **API helpers (`applications/API/helper.py`):** Shared helpers support IDs and date validation used by API operations.

## Main data and request flows

### Booking an appointment
1. A patient browses departments and doctors, then checks the doctor's date and shift availability.
2. The patient selects a date, visit type, shift, and optional reason.
3. The booking API validates the date and shift, checks that a matching availability record exists, verifies that the doctor and patient are active, and rejects a duplicate booked slot for that doctor/patient/date/shift.
4. The API creates an appointment with a booked status. The patient and doctor dashboards can then display it.
5. The doctor updates the treatment information and completes or cancels the appointment. Past booked appointments are marked missed by a scheduled task.

### Admin and staffing management
Administrators use dashboard pages and JSON resources to create and edit doctors, patients, and departments, inspect appointments, and blacklist or restore accounts. Doctors manage availability and their assigned appointment workflows. Patients use their dashboard to find departments, view doctor information, book appointments, and access their appointment history.

## Technology choices and how they are used
- **Python and Flask:** Run the web application, page controllers, and API resources.
- **Flask-RESTful:** Provides structured JSON resources for dashboards and CRUD-like operations.
- **Flask-SQLAlchemy and SQLite:** Define and persist relational hospital data in a local database.
- **Flask-Login:** Maintains authenticated user sessions for page flows.
- **Flask-Bcrypt / Bcrypt:** Hash and verify account passwords rather than storing plaintext passwords.
- **Flask-WTF / WTForms:** Build and validate form input on the server.
- **Jinja2, HTML, CSS, JavaScript:** Render and style the browser interface and add client-side behavior.
- **APScheduler:** Runs recurring appointment-status and availability maintenance jobs inside the application process.

## Challenges and what I learned
- **Modeling relationships:** Connecting doctors, patients, departments, appointments, treatment records, and dated shift availability required careful use of relational keys and ORM relationships.
- **Scheduling:** Automating weekly availability setup and missed-appointment updates introduced background scheduling and application-context considerations.
- **Separating page and data responsibilities:** The project uses rendered page controllers alongside JSON API resources, which helped me understand how browser views and backend operations can be organized as distinct layers.
- **Role-based workflows:** Each role needs different pages and actions, so the project required thinking through how the same appointment is managed across patient, doctor, and admin perspectives.
- **Input validation:** Appointment dates, shifts, registration fields, and availability must be checked before database changes are made.

## Implementation notes
- The repository README is brief; this project summary is based on the current Flask routes, models, templates, forms, and scheduler modules.
- The application is configured as a local development project using SQLite. It should not be represented as a deployed or production hospital system without further hardening and deployment work.
- `app.py` seeds an initial administrator account with a fixed development password, and configuration contains a hard-coded secret key. These values must be replaced with secure environment-based settings before any real deployment.