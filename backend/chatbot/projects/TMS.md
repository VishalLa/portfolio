---
title: Trekking Management Application
tech: [Vue 3, JavaScript, Flask, Python, SQLAlchemy, SQLite, Redis, Celery, JWT, Bootstrap, Axios, Chart.js]
link: https://github.com/VishalLa/Trekking-Management-Application-Mad2-project
github: https://github.com/VishalLa/Trekking-Management-Application-Mad2-project
year: 2026
---

## Overview
A role-based trekking management web application built as a Modern Application Development 2 project. Trekkers can discover and book treks, staff can manage assigned trips, and administrators can manage users, treks, staff assignments, and reports through separate Vue portals backed by a Flask REST API.

## Problem it solves
Trek operations involve several connected workflows: publishing trips, coordinating staff, tracking capacity and bookings, collecting payment status, communicating updates, and retaining historical records. This application brings those tasks into one system with separate permissions and dashboards for administrators, staff, and trekkers.

## Key features
- **Role-based portals:** Separate admin, staff, and trekker dashboards and page routes.
- **Account lifecycle:** Trekker registration, email verification, login, password reset, account status management, and JWT-protected API requests.
- **Trek administration:** Create and update treks, manage status and capacity, search records, and assign staff to treks.
- **Trek discovery:** Browse approved/open treks and search by trek name, location, dates, duration, difficulty, or status.
- **Bookings:** Book multiple places, check available capacity, prevent duplicate bookings, view booking history, and cancel bookings.
- **Payment flow prototype:** Track payment state and validate card-shaped input through a local simulated payment service.
- **Asynchronous work:** Celery and Redis handle email, CSV booking exports, scheduled trek reminders, automatic closure of past treks, monthly reports, and booking archival.
- **Reports and exports:** Admin reporting views and downloadable trekker booking history, including archived records.
- **Caching:** Redis-backed Flask-Caching speeds up selected frequently requested lists, with invalidation when related data changes.

## Frontend
The single-page application is built with **Vue 3** and **Vite**. `frontend/src/main.js` initializes Vue, Pinia, Vue Router, and Bootstrap. Router configuration in `frontend/src/routers/index.js` groups pages into public authentication routes and nested admin, staff, and trekker portals.

Page-level views are organized in `frontend/src/views/` by role. Reusable components in `frontend/src/components/` provide shared navigation, profiles, status badges, confirmation dialogs, booking flows, payment forms, and administration modals. **Axios** is used for HTTP communication with the Flask API, **Pinia** provides the application state store, **Bootstrap** supplies layout and styling primitives, and **Chart.js** supports dashboard visualizations.

The frontend focuses on collecting user actions and displaying results. Authorization and business rules are enforced by the backend as well, so access does not rely only on hiding or showing UI routes.

## Backend and architecture
The backend is a layered **Flask REST API**. `backend/app.py` loads configuration, configures CORS and caching, initializes JWT handling and the database, and registers the authentication, admin, staff, and trekker blueprints under `/api`.

- **Routes and API (`backend/api/`, `backend/auth/`):** Expose JSON endpoints for authentication and role-specific actions. Route handlers authenticate requests, validate inputs, call services, and format responses.
- **Security and configuration (`backend/core/`):** Load environment-based settings, define shared helpers, and hash and verify passwords. JWT identity and role claims are checked by the authorization helpers before protected operations.
- **Business services (`backend/service/`):** Keep application rules out of route handlers. Services cover registration, password operations, trek and staff management, trekker profiles, bookings, and report data.
- **Persistence (`backend/database/`):** SQLAlchemy models and sessions map Python objects to a SQLite database. `User` is shared across roles; trekker and staff profile tables extend it. `Trek` tracks dates, difficulty, price, status, and slots. `Booking` links a trekker to a trek, and `BookingArchive` preserves historical booking details. A many-to-many association links staff to treks, while a uniqueness constraint prevents duplicate user/trek booking rows.
- **Background tasks (`backend/tasks/`):** Celery tasks handle work that can run outside the request lifecycle, including email, scheduled reminders, reporting, exports, and archival. Tasks can retry selected failures.
- **Cache and task configuration (`backend/cache.py`, `backend/celery_app.py`):** Redis is configured as the cache store and Celery broker/result backend. Celery Beat schedules periodic work using the `Asia/Kolkata` timezone.

## Typical booking workflow
1. A trekker registers, verifies their email, and logs in. The API returns a JWT used on protected requests.
2. The trekker browses or searches the available trek list in the Vue portal.
3. The booking service checks the account, trek, remaining capacity, start date, and duplicate-booking constraint before creating a pending-payment booking and reducing available slots.
4. The payment flow updates the booking's payment status after the local payment simulation returns success.
5. The trekker can review or cancel bookings. Booking exports are generated asynchronously, and historical bookings can be retained in the archive model.

Administrators create and manage treks and accounts, and assign staff. Staff use their portal to see assigned treks and update operational information. Scheduled jobs help manage reminders, reports, and past treks.

## Technology choices and how they are used
- **Vue 3, JavaScript, Vite:** Build and serve the responsive browser-based SPA.
- **Pinia and Vue Router:** Manage shared frontend state and organize role-specific page navigation.
- **Bootstrap, Axios, Chart.js:** Provide UI styling, API requests, and report/dashboard charts.
- **Python and Flask:** Implement the REST API and application startup.
- **SQLAlchemy and SQLite:** Define relational models and persist users, role profiles, treks, bookings, and archives.
- **JWT and password hashing:** Authenticate API requests and protect role-specific operations; passwords are stored as hashes.
- **Redis and Flask-Caching:** Cache selected read-heavy data and invalidate relevant entries after mutations.
- **Celery and Celery Beat:** Run asynchronous tasks and scheduled maintenance outside the normal HTTP request path.

## Challenges and what I learned
- **Role and permission design:** Building distinct portals made it important to enforce role checks in the API as well as structure the frontend routes.
- **Background processing:** Integrating Celery and Redis introduced separate worker and scheduler configuration, task status handling, and retries.
- **Email integration:** Registration verification and account notifications required learning how to configure SMTP credentials and send mail asynchronously.
- **Frontend routing and state:** Organizing nested dashboards by role helped me practice Vue Router and shared state patterns across portal pages.
- **Relational modeling:** The project uses explicit user profiles, a staff/trek association, booking constraints, and archive records to represent its business relationships.
- **Reporting and charts:** Building dashboard visualizations and CSV exports connected frontend reporting needs to backend aggregation and background jobs.

## Implementation notes
- The repository README identifies this as a MAD2 academic project and documents local setup for the Vue frontend, Flask backend, Redis, and Celery.
- Payment handling in `backend/tasks/payment_service.py` is a local simulation that validates fields and simulates approval/decline; it is not a live payment-provider integration. Although Stripe appears in the dependency list, the described local booking flow does not charge a real card through Stripe.
- The development configuration uses SQLite and local environment settings. Production deployment would need appropriately managed secrets, database configuration, email credentials, worker/scheduler processes, and payment integration.