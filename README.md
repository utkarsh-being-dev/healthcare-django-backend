# Healthcare Backend

REST API for managing patients, doctors and the assignments between them, built with Django, Django REST Framework and PostgreSQL. Authentication uses JWT.

## Setup

Requires Python 3.10+ and PostgreSQL.

```bash
git clone https://github.com/utkarsh-being-dev/healthcare-django-backend.git
cd healthcare-backend

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

createdb -U postgres healthcare # or: CREATE DATABASE healthcare;
cp .env.example .env            # then fill in SECRET_KEY and DB_PASSWORD

python manage.py migrate
python manage.py runserver
```

To generate a secret key:

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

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

A Postman collection is in [`postman/`](postman/). Run "Register" and then "Login" first; the token and record ids are saved automatically.

## Design decisions

- **Email login:** a custom user model uses email instead of a username.
- **Patient privacy:** querysets are filtered by the logged-in user, so someone else's patient returns 404 rather than revealing that it exists.
- **Doctors are shared:** every user can view and assign any doctor, but only the user who added a doctor can edit or delete it.
- **Mappings are scoped:** you only see and manage assignments for your own patients. A database constraint prevents duplicate assignments.

## Tests

```bash
python manage.py test
```

The database user needs permission to create the temporary test database.

## Project structure

```
config/     settings, root URLs, shared permission and validator
accounts/   user model, register, login
patients/   patient CRUD
doctors/    doctor CRUD
mappings/   patient-doctor assignments
```

## Possible improvements

- Pagination and filtering on list endpoints
- Rate limiting on the auth endpoints
- API documentation with OpenAPI / Swagger
