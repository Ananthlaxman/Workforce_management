# Workforce Management & Attendance System

A full-stack starter implementation using React + Vite and Django REST Framework + MySQL.

## Features
- Single administrator account (Django superuser) with JWT authentication.
- Protected React application with Dashboard, Companies, Employees and Attendance Center.
- Company schedules, working days, coordinates and configurable GPS geofence radius.
- Employee directory linked to companies.
- Admin-managed punch-in, punch-out, on-duty and temporary out/return records.
- Server-generated attendance timestamps and server-side geofence validation.
- Dashboard metrics and recent attendance activity.

## Important GPS behaviour
The browser requests a fresh high-accuracy location for every attendance action. The API rejects missing or invalid coordinates and checks the reported point against the company's configured geofence radius using a Haversine distance calculation. Browser geolocation requires HTTPS in production (localhost is allowed for development). GPS can be spoofed on some devices; this is a practical location check, not tamper-proof proof of physical presence.

## 1. MySQL setup
Create a database:

```sql
CREATE DATABASE workforce_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

## 2. Backend setup
Requirements: Python 3.10+ (3.11/3.12 recommended), MySQL Server and a working `mysqlclient` build environment.

Windows PowerShell:

```powershell
cd backend
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` with your MySQL username/password and a new Django `SECRET_KEY`, then:

```powershell
python manage.py makemigrations companies employees attendance
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The admin account created by `createsuperuser` is the one and only intended application administrator. Do not expose Django's admin or API publicly without HTTPS, strong credentials, backups and production security configuration.

API base: `http://127.0.0.1:8000/api/`
Health check: `http://127.0.0.1:8000/api/health/`
Django admin: `http://127.0.0.1:8000/admin/`

## 3. Frontend setup
Open a second terminal:

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Open `http://localhost:5173` and sign in with the Django superuser username and password.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/login/` | Obtain JWT access and refresh tokens |
| POST | `/api/auth/refresh/` | Refresh access token |
| GET/POST | `/api/companies/` | List/create companies |
| GET/PUT/PATCH/DELETE | `/api/companies/{id}/` | Manage a company |
| GET/POST | `/api/employees/` | List/create employees |
| GET/PUT/PATCH/DELETE | `/api/employees/{id}/` | Manage an employee |
| GET | `/api/attendance/` | Filter attendance by company, employee and date |
| POST | `/api/attendance/punch-in/` | Create today's attendance with GPS validation |
| POST | `/api/attendance/{id}/punch-out/` | Close attendance with GPS validation |
| POST | `/api/attendance/{id}/duty-event/` | Start/end on-duty or temporary exit |
| GET | `/api/attendance/dashboard/` | Dashboard statistics |

All application endpoints except health and JWT login/refresh require an authenticated staff/superuser account. The UI expects the single superuser created through `createsuperuser`.

## Attendance event values
`POST /api/attendance/{id}/duty-event/` accepts `event` values: `ON_DUTY_START`, `ON_DUTY_END`, `OUT_START`, `OUT_END`, plus `latitude` and `longitude`. A `reason` is optional.

## Notes / next production steps
- The dashboard's absent count is derived as active employees minus employees with a present attendance record for the selected local date. No absent rows are automatically created.
- Lunch times and working days are stored as company configuration. The initial worked-minutes property subtracts completed temporary-out intervals; it does not yet deduct the configured lunch interval or completed on-duty periods. Confirm the intended payroll policy before using totals for salary calculations.
- Admin-only permissions are enforced server-side with `IsAdminUser`. Do not rely on hiding frontend controls as security.
- For production, configure HTTPS, secure cookies/token storage, rate limiting, logging/audit trails, database backups, allowed hosts, CORS and secrets. Consider device-bound authentication and stronger anti-spoofing controls if location is used for payroll or compliance.
- The initial API uses Django's default user model and Django superuser creation for a single administrator. It intentionally does not provide public admin registration.
