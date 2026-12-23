# TeamBoard | Knowledge Base REST API

TeamBoard is a Django REST Framework backend for a B2B technical knowledge base. Companies can register, receive an automatically generated API key,
log in with JWT authentication, and search curated technical questions and answers. Each valid search is logged so TeamBoard administrators can review usage statistics.

> **Scope:** This implementation uses case-insensitive keyword matching. It does not integrate a generative AI model.

## Features

- Company registration with automatic `Company` profile creation using a Django `post_save` signal
- Unique API key generation with `secrets.token_urlsafe(32)`
- JWT-based login and protected API access
- Search across knowledge base questions and answers using Django `Q` objects
- Atomic query logging, including searches returning zero results
- Admin-only usage summary with total queries, active companies, and top five search terms

## Technology Stack

- Python, Django, Django REST Framework
- SimpleJWT for authentication
- **SQLite3** for local database storage (Project demands Docker and Postgres, But used default db because of docker installation issues)
- `python-dotenv` for environment configuration
- Postman for API testing

## Project Structure

```text
TeamBoard/
├── api/
│   ├── management/
│   │   └── commands/
│   │       └── seed_kb.py
│   ├── migrations/
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── permissions.py
│   ├── serializers.py
│   ├── signals.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── teamboard/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── screenshots/                #freshly made
├── .gitignore
├── .env                        # not committed
├── db.sqlite3                  # never commit
├── manage.py
├── requirements.txt
└── README.md
```

## Database

This project currently uses **SQLite3**, Django's built-in default database, because Docker installation issues prevented setting up PostgreSQL locally. SQLite3 supports the implemented APIs and local testing without a separate database server.


### Models (As mentioned):

| Model | Purpose |
| --- | --- |
| `Company` | Stores the registered company, linked Django user, API key, role, and creation timestamp |
| `KBEntry` | Stores technical questions, answers, categories, and creation timestamps |
| `QueryLog` | Records the company, search term, result count, and query timestamp |

## Local Setup (Windows + VS Code)

```powershell
git clone https://github.com/Priyanka-Bolleddu/TeamBoard.git
cd TeamBoard
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create a local `.env` file beside `manage.py` containing your own secret key (do not commit it):

```env
DJANGO_SECRET_KEY=replace_with_a_private_django_secret_key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
```

Generate a fresh key if needed with `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"` and paste it into your local `.env`.

Run database migrations, seed the knowledge base, and start the server:

```powershell
python manage.py migrate
python manage.py seed_kb
python manage.py runserver
```

The local server runs at `http://127.0.0.1:8000/`. To use Django Admin, create an account with `python manage.py createsuperuser`.

## API Endpoints (Two public and two private):

**Base URL:** `http://127.0.0.1:8000`

| Method | Endpoint | Access | Description |
| --- | --- | --- | --- |
| POST | `/api/auth/register/` | Public | Register a company and return its API key and JWT access token |
| POST | `/api/auth/login/` | Public | Authenticate credentials and return an access token and company details |
| POST | `/api/kb/query/` | JWT required | Search the knowledge base and log the query |
| GET | `/api/admin/usage-summary/` | JWT + TeamBoard admin role | Return platform usage statistics |

### Register

`POST /api/auth/register/`

```json
{
  "username": "examplecompany",
  "password": "example-password-only",
  "company_name": "Example Company",
  "email": "dev@example.com"
}
```

Returns **201 Created** with `username`, `company_name`, `api_key`, and `access`. Duplicate usernames return **400 Bad Request**.

### Login

`POST /api/auth/login/`

```json
{
  "username": "examplecompany",
  "password": "example-password-only"
}
```

Returns **200 OK** with `access`, `company_name`, and `api_key`. Invalid credentials return **401 Unauthorized**.

### Knowledge Base Search

`POST /api/kb/query/`

Use Postman's **Authorization > Bearer Token** with the JWT access token from login.

```json
{
  "search": "Django"
}
```

Returns **200 OK** with `search`, `count`, and `results`. Each result contains `id`, `question`, `answer`, and `category`. An unmatched search returns `count: 0` and `results: []` and is still logged. Missing or blank search terms return **400 Bad Request**; missing JWT returns **401 Unauthorized**.

### Admin Usage Summary

`GET /api/admin/usage-summary/`

Requires a JWT belonging to a company whose `role` is `admin` (not merely a Django superuser). Returns **200 OK** with:

```json
{
  "total_queries": 8,
  "active_companies": 1,
  "top_search_terms": [
    {"search_term": "Django", "count": 3}
  ]
}
```

Here, Regular clients receive **403 Forbidden**; unauthenticated requests receive **401 Unauthorized**.

## Postman Test Scenarios (11) (Success):

The project implements **four endpoints**, tested through the following eleven scenarios:

| # | Scenario | Expected HTTP status |
| --- | --- | --- |
| 1 | Register a new company | 201 |
| 2 | Register with an existing username | 400 |
| 3 | Log in with valid credentials | 200 |
| 4 | Log in with invalid credentials | 401 |
| 5 | Search without a JWT | 401 |
| 6 | Search with a valid JWT and matching entries | 200 |
| 7 | Search with a valid JWT and no matches | 200 |
| 8 | Submit a blank search term | 400 |
| 9 | Verify a successful search creates a `QueryLog` record | 200 for the search; verify log in Django Admin |
| 10 | Access usage summary as a client | 403 |
| 11 | Access usage summary as a TeamBoard admin | 200 |

### Postman Screenshots

<!-- Screenshot placeholder: registration success -->
**1. Registration success (201)**  

<img width="1622" height="1045" alt="Company-registration" src="https://github.com/user-attachments/assets/0377ab83-4396-40dc-b066-ea5ccad5ccc7" />



<!-- Screenshot placeholder: duplicate registration -->
**2. Duplicate registration (400)**  

<img width="1641" height="993" alt="Duplicate-registration" src="https://github.com/user-attachments/assets/85450914-3db8-4573-b287-960f9d6835a4" />



<!-- Screenshot placeholder: login success -->
**3. Login success (200)**  

<img width="1640" height="1002" alt="Successful-Login" src="https://github.com/user-attachments/assets/9457eaa4-9cde-43f5-b0d5-8cf4bf4e95db" />



<!-- Screenshot placeholder: invalid login -->
**4. Invalid login (401)**  

<img width="1646" height="1003" alt="Invalid-login" src="https://github.com/user-attachments/assets/e45a4929-2dee-45e4-aced-7314474bcd48" />



<!-- Screenshot placeholder: query without JWT -->
**5. Query without JWT (401)**  

<img width="1600" height="1007" alt="Invalid-Token" src="https://github.com/user-attachments/assets/3323af9c-b6ac-44c0-b436-575572aa6248" />



<!-- Screenshot placeholder: matching query -->
**6. Matching knowledge base search (200)**  

<img width="1627" height="962" alt="Knowledge-based-search" src="https://github.com/user-attachments/assets/b71a663a-2570-466a-92c7-ed7abb894977" />



<!-- Screenshot placeholder: zero results -->
**7. Search with zero results (200)**  

<img width="1628" height="988" alt="search-with-zero-results" src="https://github.com/user-attachments/assets/9e5723ad-b365-4806-8c6a-f6cc1c9be552" />



<!-- Screenshot placeholder: blank search -->
**8. Blank search (400)**  

<img width="1630" height="995" alt="empty-search" src="https://github.com/user-attachments/assets/80a519b4-881c-4560-b2f9-aaf17ac8f3fd" />



<!-- Screenshot placeholder: query log -->
**9. Query log verification**  

<img width="1827" height="911" alt="Screenshot 2026-12-22 164807" src="https://github.com/user-attachments/assets/40388df3-d857-4cf2-a82e-b00015d3a572" />



<!-- Screenshot placeholder: client forbidden -->
**10. Client access denied (403)**  

<img width="1640" height="977" alt="Client-acsing-admin" src="https://github.com/user-attachments/assets/1b638da0-1f95-4357-9f0f-a50a5c6b9587" />



<!-- Screenshot placeholder: admin usage -->
**11. Admin usage summary (200)**  

<img width="1623" height="987" alt="Admin-usage-summary" src="https://github.com/user-attachments/assets/27f9075d-8341-42dd-9ac7-e18828998bb9" />


## Automated Tests

Run the Django test suite:

```powershell
python manage.py test api
```

Django creates a separate test database for this command, so local application data is preserved.

## Security Notes

- Never commit `.env`, `db.sqlite3`, or your virtual environment.
- Keep real passwords, JWT access tokens, and API keys out of screenshots and logs.

## Repository

[Priyanka-Bolleddu / TeamBoard](https://github.com/Priyanka-Bolleddu/TeamBoard)
