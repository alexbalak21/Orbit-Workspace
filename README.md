# Orbit

A team and project management app. A Flask API and a Vue 3 frontend run as one application backed by PostgreSQL.

## Features
- Workspaces with Admin, Manager and Member roles
- Projects with their own members, and teams
- Tasks on a board or list, with priorities, due dates, claiming and comments
- Task Pool for unassigned work, and a monthly calendar
- In-app notifications, activity feed, task search and dark theme
- Invitation and password reset links, sign-in rate limiting
- Demo mode with sample data and one-click sign-in

## Tech stack
**Backend:** Python, Flask, SQLAlchemy, Alembic (Flask-Migrate), Argon2, PostgreSQL
**Frontend:** Vue 3, TypeScript, Vite, Vue Router, Pinia, Tailwind CSS, Lucide icons

## Project structure
```
backend/
  app.py  wsgi.py  config.py  errors.py  extensions.py  demo.py
  controllers/    HTTP routes
  services/       business rules and transactions
  repositories/   database queries
  models/         database tables
  dto/            input validation and response shapes
  security/       passwords, sessions, roles, CSRF and request guards
  migrations/     database migrations
  static/         built frontend (generated)
  tests/
frontend/src/     views/  components/  stores/  router.ts  api.ts
```

## Getting started
You need Python 3.11+, Node.js 20+ and PostgreSQL (or Docker).

### 1. Database
With Docker (database, user and password are all `orbit`):
```bash
docker compose up -d db
```
Or create a database named `orbit` in your own PostgreSQL.

### 2. Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env           # then edit it
flask --app app db upgrade
flask --app app run
```

### 3. Frontend (development)
In a second terminal:
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173 and choose **Create a new workspace**. Whoever creates a workspace is its Admin.

## Configuration (`backend/.env`)
| Variable | Purpose | Default |
|---|---|---|
| `SECRET_KEY` | Signs sessions. Use a long random value | required |
| `DB_URL` | Database host name or IP | required |
| `DB_PORT` | Database port | `5432` |
| `DB_NAME`, `DB_USER` | Database name and user | required |
| `DB_PASSWORD` | Database password | empty |
| `SESSION_COOKIE_SECURE` | Set `false` only for local HTTP | `true` |
| `APP_ENV` | `development` prints email links in the log when SMTP is unset | `production` |
| `FRONTEND_ORIGIN` | Base address used in invite and reset links | `http://localhost:5000` |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `MAIL_FROM` | Outgoing email (STARTTLS) | port `587` |
| `DEMO_MODE` | Turns on demo mode | `false` |
| `TRUST_PROXY` | `true` when behind exactly one reverse proxy (`wsgi.py` only) | off |

While developing with Vite, set `FRONTEND_ORIGIN=http://localhost:5173`.

## Roles
| Action | Admin | Manager | Member |
|---|---|---|---|
| Invite people | Yes | No | No |
| See projects | All | Own | Own |
| Create projects and teams | Yes | Yes | No |
| Manage project members | All | Own projects | No |
| Create, edit, delete tasks | Yes | Own projects | No |
| Claim and comment | Yes | Own projects | Own projects |
| Update status and description | Any task | Own projects | Assigned tasks |

## Production
The frontend builds into `backend/static`, and Flask serves it at `/`, including Vue Router URLs.
```bash
cd frontend && npm install && npm run build
cd ../backend
pip install -r requirements.txt
flask --app app db upgrade
gunicorn wsgi:app                              # Linux
waitress-serve --listen=0.0.0.0:8000 wsgi:app  # Windows
```
Serve it over HTTPS and back up the database.

## Demo mode
Use a **separate database**. Set `DEMO_MODE=true`, then from `backend/`:
```bash
flask --app app db upgrade
flask --app app seed-demo
```
Visitors sign in as Alex (Admin), Jordan (Manager), Sam or Taylor (Member). Registration, invitations and password reset are disabled.

`seed-demo` **erases all data** and reloads the samples. It refuses to run if any account doesn't end in `@orbit.demo`. Schedule it daily.

## Tests
```bash
cd backend
python -m pytest
```
Tests use in-memory SQLite. To use PostgreSQL, set `TEST_DATABASE_URL` to a throwaway database, because **the tests drop its tables**.

`npm run build` in `frontend/` also type-checks the code. There are no frontend tests yet.

## Database changes
```bash
flask --app app db migrate -m "describe the change"
flask --app app db upgrade
```
Review the generated migration before applying it.

## API
All routes start with `/api/v1`. Sessions use cookies, and every request other than GET needs the header `X-Orbit: 1`.

| Method | Route |
|---|---|
| GET | `/health`, `/bootstrap`, `/feed`, `/demo` |
| POST | `/register`, `/login`, `/logout`, `/demo/login` |
| POST | `/invites`, `/invites/accept`, `/password/forgot`, `/password/reset` |
| POST | `/projects`, `/teams`, `/tasks`, `/notifications/read` |
| PUT | `/projects/{id}/members`, `/teams/{id}/members` |
| PATCH, DELETE | `/tasks/{id}` |
| POST | `/tasks/{id}/claim` |
| GET, POST | `/tasks/{id}/comments` |

## Not yet built
Chat, attachments, task tags and effort, project descriptions and due dates, settings pages, changing a user's role, email notifications and CI.
