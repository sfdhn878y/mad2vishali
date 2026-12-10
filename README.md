# Exam Portal

Examination management portal with three roles: Admin, Examiner and Student.

Built with Flask, Vue, SQLite, Redis, Celery and JWT.

## Requirements

- Python 3.12
- Node.js 22.18 or newer 22.x, or 24.12 or newer
- Redis (on Windows, install it inside WSL Ubuntu)

## How to run

The commands below are for Windows PowerShell. Open a new terminal for each step, in the project folder, and keep all of them open.

### 1. Redis

```powershell
wsl redis-server
```

If it says "Address already in use", Redis is already running. Run `wsl` instead and keep that window open.

### 2. Backend

```powershell
pip install -r requirements.txt
$env:JWT_SECRET_KEY = "any-long-random-text-of-32-characters-or-more"
$env:GRADEX_INTERNAL_API_KEY = "another-random-text"
$env:GRADEX_ADMIN_PASSWORD = "choose-an-admin-password"
python app.py
```

The backend runs on http://127.0.0.1:5000.

### 3. Frontend

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Open http://localhost:5173.

### 4. Celery worker

Needed for the CSV export and for emails.

```powershell
$env:GRADEX_INTERNAL_API_URL = "http://127.0.0.1:5000"
$env:GRADEX_INTERNAL_API_KEY = "another-random-text"
$env:SMTP_EMAIL = "your-gmail-address"
$env:SMTP_PASSWORD = "your-gmail-app-password"
python -m celery -A celery_config.celery_app worker --loglevel=info --pool=solo
```

`GRADEX_INTERNAL_API_KEY` must be the same as in step 2. The two `SMTP` lines are only needed for emails.

### 5. Celery beat

Needed for the daily reminder and the monthly report.

```powershell
python -m celery -A celery_config.celery_app beat --loglevel=info
```

## Login

| Role | How to get an account |
|---|---|
| Admin | Email `admin@example.com`, password from `GRADEX_ADMIN_PASSWORD` |
| Examiner | Created by the Admin |
| Student | Register on the login page |

## Database

The database `instance/gradex.db` and the Admin account are created automatically when the backend starts.

There are no migrations. After changing a model, delete `instance/gradex.db` and start the backend again. This removes all data.

`GRADEX_ADMIN_PASSWORD` is used only when the Admin account is first created.

## Scheduled emails

| Job | Time (IST) |
|---|---|
| Daily examination reminder | Every day at 00:05 |
| Monthly report | 1st of each month at 08:00 |

Both run in test mode by default, so all emails go to `SMTP_EMAIL`. To send them to the real recipients, set these before starting the worker:

```powershell
$env:GRADEX_REMINDER_TEST_MODE = "false"
$env:GRADEX_REPORT_TEST_MODE = "false"
```

The monthly report then goes to the Admin email. Because `admin@example.com` is not a real address, also set `$env:GRADEX_ADMIN_REPORT_EMAIL`.
