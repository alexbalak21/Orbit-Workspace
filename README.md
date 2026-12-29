# Orbit

Needs Python 3.11+, Node 20+, and Docker (or your own PostgreSQL).

    docker compose up -d db
    cd backend
    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env        # set SECRET_KEY to a long random value
    flask --app app db upgrade
    flask --app app run

In a second terminal:

    cd frontend && npm install && npm run dev

For development, open http://localhost:5173 and choose "Create a new workspace".
Tests: `cd backend && python -m pytest`

## Included
Sign-up/in, Admin/Manager/Member roles, people, projects, tasks, board and list,
atomic task claim, comments, dashboard counts, task search, dark theme.

Teams, and project membership (only members and admins see a project).
Upgrading: run `flask --app app db upgrade`; existing members keep access to existing projects.

Invitation and password reset links. With `APP_ENV=development` and no `SMTP_HOST`,
they are printed in the Flask log. Add both new settings from `.env.example` to your `.env`.

In-app notifications, activity feed, and rate limits on sign-in and reset requests.
Behind a reverse proxy, configure Werkzeug's ProxyFix so limits see the real client address.

## Not yet built (from the plan)
email notifications, full audit log, preferences, chat, attachments,
calendar, CI, production deployment.

Simplifications: JavaScript instead of TypeScript, no Router/Pinia, one backend module.

## Backend layout
`controllers` (routes) → `services` (business rules, transactions) → `repositories` (queries) → `models`.
`dto` validates input and shapes output, `security` holds passwords, sessions, roles and request guards.
`app.py` only wires these together.

## Run as one app
    cd frontend && npm install && npm run build   # outputs to backend/static
    cd ../backend && flask --app app run          # open http://localhost:5000
Set `FRONTEND_ORIGIN` in `.env` to the address people use, so invite and reset links point there
(use http://localhost:5173 while developing with Vite).

## Portfolio demo
Use a separate database. In `backend/.env`: `DEMO_MODE=true`, `SESSION_COOKIE_SECURE=true` (HTTPS),
a long random `SECRET_KEY`, and the `DB_*` settings.

    cd frontend && npm install && npm run build
    cd ../backend && pip install -r requirements.txt
    flask --app app db upgrade
    flask --app app seed-demo
    gunicorn wsgi:app                              # Linux
    waitress-serve --listen=0.0.0.0:8000 wsgi:app  # Windows

Schedule `flask --app app seed-demo` (from `backend/`) daily to reset the data.
