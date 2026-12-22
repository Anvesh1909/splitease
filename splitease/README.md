# SplitEase

## Run locally
    cp .example.env .env    # then change the passwords
    docker compose up --build

## Deploy on Render
1. Push to GitHub (never commit `.env`).
2. New > Postgres, in the same region as the web service. Free databases expire after 30 days.
3. New > Web Service > your repo, language Docker, paid instance.
4. Add a disk at `/var/data` (photos are lost on redeploy without it).
5. Environment: `SECRET_KEY` (Generate), `DATA_DIR=/var/data`, `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` from the database's internal connection details, and `DJANGO_SUPERUSER_USERNAME`, `_EMAIL`, `_PASSWORD`.
6. Health check path: `/healthz/`. Deploy, log in, then remove the superuser password.

To use the Render database from your computer, put its external hostname in `DB_HOST` and set `DB_SSLMODE=require`.

## WebSockets
They work on Render without Redis because the app uses an in-memory channel layer. Run exactly one instance and one process. If you ever need more, switch to Redis (channels-redis).
