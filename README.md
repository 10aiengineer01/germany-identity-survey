# QuizWebseite

Germany-focused quiz/survey built with Django.

## Overview
- Single-page, no-login flow; responses are submitted only after completion.
- Minimal, responsive UI with progressive disclosure and a single final submit.
- Required demographics (gender, migration background, age).
- Admin dashboard with charts and a word cloud.

## Tech stack
- Backend: Django 5.x (Python 3.12) + Django REST Framework.
- Database: SQLite for development, PostgreSQL for production.
- Frontend: Django templates + vanilla JS (fetch) for API calls.
- Styling: CSS (Flex/Grid).

## Data model
- QuizQuestion
  - Fields: id (UUID), order, slug, text, type (open_text/single_choice/multi_choice/scale), choices (JSON), is_required, min_value, max_value, allow_not_applicable.
  - Source of truth for the 10 questions and their answer options.
- QuizAttempt
  - Fields: id (UUID), created_at, submitted_at, gender, migration_background, age_category, user_agent, language.
  - Created only on successful submission.
- QuizAnswer
  - Fields: id, attempt_id (FK), question_id (FK), answer_text, answer_value, answer_list, raw_payload.
  - Validated server-side based on the question type.

## Question catalog (German)
1. 'Was fällt dir spontan ein, wenn du an "Deutschland" denkst? (Stereotype, Geschichtsfakten, ...)'
2. 'Zeigst du im Ausland offen, dass du aus Deutschland kommst?'
3. 'Wie wohl fühlst du dich bei der Aussage: "Ich bin stolz deutsch zu sein / aus Deutschland zu kommen." (1-10)'
4. 'Auf was kann man in Deutschland stolz sein? (Mehrfachauswahl)'
5. 'Darf man in Deutschland stolz auf das Land sein? (allgemein)'
6. 'Was prägt deiner Meinung nach die deutsche Identität am meisten? (Mehrfachauswahl)'
7. 'Wie unterscheidet sich Deutschland im Thema Nationalstolz zu anderen Ländern?'
8. 'Wie wichtig ist es für dich persönlich, eine nationale Identität zu haben? (1-10)'
9. 'Was bedeutet für dich Heimat? (Mehrfachauswahl)'
10. '"Nur wenn wir uns selbst lieben, können wir auch anderen Kulturen mit Wertschätzung begegnen!" Wie denkst du darüber?'

Answer options remain German and are defined in `survey/management/commands/seed_questions.py`.

## API
- `GET /api/questions` -> list of all questions with types and options.
- `POST /api/attempts` -> submit demographics and answers; returns `attempt_id`.

## Local development
1. `python3 -m venv .venv && source .venv/bin/activate`
2. `python -m pip install -r requirements.txt`
3. `python manage.py migrate`
4. `python manage.py seed_questions`
5. `python manage.py runserver` -> open `http://127.0.0.1:8000`

## Environment variables
Copy `.env.example` to `.env` for local development.
- `SECRET_KEY` (required in production)
- `DEBUG` (True/False)
- `ALLOWED_HOSTS`
- `CSRF_TRUSTED_ORIGINS`
- `DATABASE_URL` (PostgreSQL in production)
- `DB_CONN_MAX_AGE`
- `SESSION_COOKIE_SECURE`
- `CSRF_COOKIE_SECURE`
- `SECURE_SSL_REDIRECT`
- `SECURE_HSTS_SECONDS`
- `SECURE_HSTS_INCLUDE_SUBDOMAINS`
- `SECURE_HSTS_PRELOAD`
- `USE_MANIFEST_STATIC`

## Admin dashboard
- `/dashboard/` requires staff/superuser login.
- Create an admin user with `python manage.py createsuperuser`.

## Tests
- `python manage.py test`

## Deployment (Vercel + Neon)
1. Create a Neon database and copy the connection string (`DATABASE_URL=...sslmode=require`).
2. Create a Vercel project and set env vars: `SECRET_KEY`, `DATABASE_URL`, `ALLOWED_HOSTS=localhost,127.0.0.1,.vercel.app`, `CSRF_TRUSTED_ORIGINS=https://*.vercel.app`, and optional `DB_CONN_MAX_AGE=300`.
3. Run `python manage.py migrate` against Neon and create a superuser.
4. Deploy via `vercel` or Git push. `vercel.json` routes requests to `api/index.py` (Django WSGI) and serves `/static/` from `staticfiles/`.

## License
MIT. See `LICENSE`.
