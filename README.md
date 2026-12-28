# Orbit (step 5)
From step 4: run `flask --app app seed` once to add the new tables.
From step 3: run `flask --app app seed` once to add the new table.
From step 2: run `flask --app app seed` once to add the new tables.
Tests: `pip install pytest && pytest`

Upgrading from step 1: run `docker compose down -v` first. This deletes the old database.

    docker compose up -d
    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    flask --app app seed
    flask --app app run --debug
Open http://127.0.0.1:5000. Demo users (password `orbit-demo`):
alex@example.com (admin), maya@example.com (manager), sam@example.com (member).
Development only: set SECRET_KEY, serve over HTTPS and load Tailwind/Vue from a build before deploying.
