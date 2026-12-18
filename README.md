# Healthcare Backend

REST API for managing patients, doctors and the assignments between them, built with Django, Django REST Framework and PostgreSQL. Authentication uses JWT.

## How it works

There is one kind of account: a **user** who registers and signs in. Patients and doctors are not accounts, they are records that a signed-in user creates and manages. Assigning a doctor to a patient links two of those records.

```
User --creates--> Patient ---+
                             +--- PatientDoctorMapping (one row per patient and doctor pair)
User --creates--> Doctor  ---+
```

| Records | Who can read them | Who can change or delete them |
|---|---|---|
| Patients | Only the user who added them | That user |
| Doctors | Every signed-in user | The user who added them |
| Assignments | The user who owns the patient | That user, who can assign any doctor to their own patients |

Requests without a valid token get `401`. Patients that belong to someone else return `404`, so their existence is not revealed.

## Setup

Requires **Python 3.10+** (developed on 3.12) and **PostgreSQL 14+**.

### 1. Get the code

```bash
git clone https://github.com/utkarsh-being-dev/healthcare-django-backend.git
cd healthcare-django-backend
```

### 2. Create a virtual environment and install packages

macOS / Linux:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Windows (PowerShell):

```powershell
py -3 -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If PowerShell refuses to run the activation script, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once and try again. In Command Prompt use `venv\Scripts\activate.bat`.

### 3. Create the database

Open a PostgreSQL shell:

| OS | Command |
|---|---|
| macOS (Homebrew) | `psql postgres` |
| Linux (Debian/Ubuntu) | `sudo -u postgres psql` |
| Windows | open "SQL Shell (psql)" from the Start menu, or run `psql -U postgres` |

Then run (choose your own password):

```sql
CREATE USER healthcare_user WITH PASSWORD 'choose-a-password' CREATEDB;
CREATE DATABASE healthcare OWNER healthcare_user;
\q
```

`CREATEDB` lets Django create a temporary database when running the tests.

### 4. Configure environment variables

```bash
cp .env.example .env        # Windows: copy .env.example .env
```
Edit the .env file and put your changed password in the env file in front of `DB_PASSWORD`.

Generate a secret key:

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Edit `.env` and fill in the values. `DB_NAME`, `DB_USER` and `DB_PASSWORD` must match the database and user you created in step 3 (or use your own existing database and user):

| Variable | Meaning | Default |
|---|---|---|
| `SECRET_KEY` | Django secret key (required) | none |
| `DEBUG` | `True` for local development | `False` |
| `ALLOWED_HOSTS` | Comma-separated host names | `localhost,127.0.0.1` |
| `DB_NAME` / `DB_USER` / `DB_PASSWORD` | Database credentials | `healthcare` / `postgres` / empty |
| `DB_HOST` / `DB_PORT` | Database location | `localhost` / `5432` |
| `ACCESS_TOKEN_MINUTES` | JWT access token lifetime | `60` |
| `AUTH_THROTTLE_RATE` | Rate limit for register and login | `20/min` |

The `.env` file is ignored by git and must never be committed.

### 5. Create the tables and run the server

```bash
python manage.py migrate
python manage.py test        # optional: runs the test suite
python manage.py runserver
```

The API is now available at http://127.0.0.1:8000/.

You can check that everything works in either of two ways:

- **Browser:** open http://127.0.0.1:8000/, create an account and use the built-in interface to add patients and doctors and assign them.
- **Thunder Client or Postman:** import the collection from the [`postman/`](postman/) folder (`postman/healthcare.postman_collection.json`) and run the requests in order. See [Trying it out](#trying-it-out) for details.

### Troubleshooting

| Error | Likely cause |
|---|---|
| `KeyError: 'SECRET_KEY'` | `.env` is missing or not in the project root |
| `connection refused` | PostgreSQL is not running (macOS: `brew services start postgresql`, Linux: `sudo systemctl start postgresql`) |
| `password authentication failed` | `DB_PASSWORD` in `.env` does not match the database user's password |
| `permission denied to create database` (tests) | the database user was created without `CREATEDB` |

## Endpoints

All endpoints except register, login and refresh need the header `Authorization: Bearer <access token>`.

| Method | URL | Description |
|---|---|---|
| POST | `/api/auth/register/` | Register with `name`, `email`, `password` |
| POST | `/api/auth/login/` | Get `access` and `refresh` tokens |
| POST | `/api/auth/refresh/` | Get a new access token |
| GET, POST | `/api/patients/` | List your patients, add a patient |
| GET, PUT, PATCH, DELETE | `/api/patients/<id>/` | Read, update, delete a patient |
| GET, POST | `/api/doctors/` | List all doctors, add a doctor |
| GET, PUT, PATCH, DELETE | `/api/doctors/<id>/` | Read, update, delete a doctor |
| GET, POST | `/api/mappings/` | List assignments, assign a doctor |
| GET | `/api/mappings/<patient_id>/` | Doctors assigned to a patient |
| DELETE | `/api/mappings/<id>/` | Remove an assignment (mapping id) |

### Sample request bodies

```json
// POST /api/auth/register/
{ "name": "Asha", "email": "asha@example.com", "password": "Str0ng-pass-123" }

// POST /api/patients/
{ "name": "Ravi Kumar", "age": 34, "gender": "male", "phone": "9876543210", "medical_history": "Asthma" }

// POST /api/doctors/
{ "name": "Dr. Mehta", "specialization": "Cardiology", "email": "mehta@example.com", "experience_years": 8 }

// POST /api/mappings/
{ "patient": 1, "doctor": 1 }
```

### Web interface

Open http://127.0.0.1:8000/ in a browser after starting the server. The page is a small single-file client for the same REST API: create an account or sign in, then add, edit and delete patients and doctors, filter doctors by specialization, and assign doctors to patients. A request log at the bottom shows every API call it makes. It lives in [`templates/index.html`](templates/index.html) and needs no build step.

### Trying it out

A Postman collection is in [`postman/`](postman/) and also imports into Thunder Client (VS Code). Create an environment variable `base_url` = `http://127.0.0.1:8000`, then run Register and Login first.

- **Postman:** the token and record ids are saved automatically by the collection's scripts.
- **Thunder Client:** copy the `access` token from the login response into the Bearer auth field of the other requests, and type record ids into the URLs.

With curl (macOS / Linux):

```bash
curl -X POST http://127.0.0.1:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email": "asha@example.com", "password": "Str0ng-pass-123"}'

curl http://127.0.0.1:8000/api/patients/ -H "Authorization: Bearer <access token>"
```

`GET /api/mappings/` returns the assignments for your own patients, not every assignment in the system, because other users' patients are private.

List endpoints are paginated (10 per page). Use `?page=2` to move through the results; responses contain `count`, `next`, `previous` and `results`.

Doctors can be filtered with `GET /api/doctors/?specialization=cardio` (case-insensitive, partial match).

Register and login are rate limited to 20 requests per minute per IP (configurable with `AUTH_THROTTLE_RATE`). Exceeding it returns `429 Too Many Requests`.

## Design decisions

- **Email login:** a custom user model uses email instead of a username.
- **Patient privacy:** querysets are filtered by the logged-in user, so someone else's patient returns 404 rather than revealing that it exists.
- **Doctors are shared:** every user can view and assign any doctor, but only the user who added a doctor can edit or delete it.
- **Mappings are scoped:** you only see and manage assignments for your own patients. A database constraint prevents duplicate assignments.
- **Safe deletes:** a patient or doctor that still has an assignment cannot be deleted. The API returns `409 Conflict`, and the assignment has to be removed first. Related rows are never deleted silently.

## Assignment checklist

| Requirement | Where |
|---|---|
| Django and Django REST Framework | `config/settings.py`, the `ViewSet` and generic views in each app |
| PostgreSQL | `DATABASES` in `config/settings.py`, credentials from `.env` |
| JWT with `djangorestframework-simplejwt` | `REST_FRAMEWORK` and `SIMPLE_JWT` in `config/settings.py`, `accounts/views.py` |
| Register and login endpoints | `accounts/` (`/api/auth/register/`, `/api/auth/login/`) |
| Patient, doctor and mapping endpoints | `patients/`, `doctors/`, `mappings/` |
| Django ORM models | `models.py` in each app, with migrations in `migrations/` |
| Validation and error handling | Serializers, `config/validators.py`, `config/exceptions.py` (409 for blocked deletes) |
| Environment variables for sensitive settings | `.env.example`, loaded in `config/settings.py` |
| Authenticated-only access | `IsAuthenticated` is the default permission for every endpoint except register and login |

## Tests

```bash
python manage.py test
```

The database user needs permission to create the temporary test database.

## Project structure

```
config/     settings, root URLs, shared permission and validator
templates/  single-page web interface served at /
accounts/   user model, register, login
patients/   patient CRUD
doctors/    doctor CRUD
mappings/   patient-doctor assignments
```

## Possible improvements

- Filtering on more fields and search
- Token blacklist and logout
- API documentation with OpenAPI / Swagger
