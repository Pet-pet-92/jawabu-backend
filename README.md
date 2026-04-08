# Deputy Principal Backend (Standalone)

This is a **completely standalone Django backend** for the **Deputy Principal Portal**, created as an independent service within the Jawabu system.

## Quick start (Windows / PowerShell)

Create a virtualenv, install dependencies, then run migrations and start the server.

```powershell
cd deputy_principal_backend

python -m venv .venv
.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 8001
```

## Environment

Copy `env.example` to `.env` and adjust as needed.

## API

- `POST /api/auth/login/`
- `POST /api/auth/logout/`
- `POST /api/auth/refresh-token/`
- `GET /api/auth/validate-token/`
- `GET /api/deputy/dashboard/`

