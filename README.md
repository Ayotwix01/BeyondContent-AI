# BeyondContent AI

BeyondContent AI is a personal content-generation dashboard for developers and Web3 creators. Phase 1 turns a creator's real activity into editable, platform-specific drafts for LinkedIn, X/Twitter, YouTube Shorts, and TikTok. Publishing and video rendering are intentionally out of scope.

## Architecture

- `backend/`: Django + Django REST Framework API, PostgreSQL-ready models, authentication, lifecycle rules, and an `ai/` service layer.
- `frontend/`: React + Vite + TypeScript + Tailwind dashboard.
- AI prompts are platform-specific and receive only the saved creator profile and activity. Generated copy is stored as JSON so rich platform fields remain editable.

## Setup

1. Copy `.env.example` to `.env` and set a secret key, database credentials, and optional OpenAI key.
2. Start PostgreSQL, then run the backend:

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

3. Start the frontend in another terminal:

```bash
cd frontend
npm install
npm run dev
```

For local development without PostgreSQL, set `DB_ENGINE=sqlite3` in `.env`.

## Environment variables

See `.env.example`. `OPENAI_API_KEY` is optional: when absent, generation returns deterministic reviewable drafts so the dashboard remains usable in development. Never commit `.env`.

## API

- `GET/PATCH /api/profile/`
- `GET/POST /api/activities/`
- `GET/PATCH/DELETE /api/content/` and `/api/content/:id/`
- `POST /api/generation/` with `{ "activity_id": 1 }`
- `POST /api/content/:id/approve/` and `/reject/`
- `POST /api/content/:id/regenerate/`

The API uses token authentication. Create a user with `python manage.py createsuperuser`; obtain a token at `/api/auth/token/`.
For the Vite dashboard, save the returned token in browser storage under `beyondcontent_token` (or add a login screen in the next iteration).

## Tests

```bash
cd backend
python manage.py test
```

## Phase 2 scheduling and publishing

Phase 2 adds `SocialAccount`, `Schedule`, and `Notification` models plus token-authenticated account, schedule, retry, cancel, and notification endpoints. Run a worker with `celery -A config.celery.app worker -l info` and beat with `celery -A config.celery.app beat -l info`; use Redis from `REDIS_URL`. The publishing task refuses non-approved content, disconnected accounts, cancelled schedules, and duplicate publication attempts.

Provider adapters exist for LinkedIn, X, YouTube, and TikTok. LinkedIn and X text publishing paths are implemented behind the provider boundary; YouTube upload and TikTok direct publishing remain capability-gated until the relevant OAuth application is approved and credentials are configured. OAuth code exchange/account callbacks are intentionally not faked. No real social credentials are included or required by tests.

The dashboard now shows connected-account state, upcoming schedules, and an approval-gated schedule action. Connect buttons remain configuration notices until OAuth callback routes and production credentials are supplied.

## Later-phase foundations

`backend/video/` contains replaceable voice, visual-plan, caption, renderer, storage, and pipeline interfaces. Analytics snapshots, GitHub content ideas, an activity significance filter, and an authenticity quality reviewer are available as backend foundations; real GitHub OAuth, platform analytics ingestion, FFmpeg execution, and external voice/video providers still require configuration and provider credentials.

## Production configuration

Set `DJANGO_ENVIRONMENT=production`, a strong `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`, explicit `DJANGO_ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, and `CSRF_TRUSTED_ORIGINS`. Use `DB_ENGINE=postgresql` with managed PostgreSQL credentials and a production `REDIS_URL`. Build the frontend with `VITE_API_URL` pointing at the public API, or use the included Nginx proxy in `frontend/Dockerfile`. Run `python manage.py collectstatic --noinput`, the API, Celery worker, and Celery Beat. No production provider or credentials are configured in this repository.
