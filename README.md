## Lab 06 — Internship Request REST API

Lab 06 adds a Django REST Framework API to the Internship System. An authenticated user can create, list, view, update, and delete their own internship requests.

### Run locally

1. Activate your Python virtual environment.
2. Install dependencies with `python -m pip install -r requirements.txt`.
3. Create a local `.env` file with `SECRET_KEY` and `DEBUG=True`.
4. Apply migrations with `python manage.py migrate`.
5. Start the server with `python manage.py runserver`.
6. Open <http://127.0.0.1:8000/api/v1/internships/>.

### API endpoints

| Method | Endpoint | Action |
|---|---|---|
| GET | `/api/v1/internships/` | List your requests |
| POST | `/api/v1/internships/` | Create a request |
| GET | `/api/v1/internships/<id>/` | View one request |
| PUT / PATCH | `/api/v1/internships/<id>/` | Update one request |
| DELETE | `/api/v1/internships/<id>/` | Delete one request |

Use a local test account with Basic Auth when testing in Postman. For POST, send `company_name`, `position`, `start_date`, and `end_date`. Use `YYYY-MM-DD` for the dates.