# capstone-backend — Agent Guide

## Stack
- Python 3.14+, Django 6.x, Django REST Framework, PostgreSQL (dev: SQLite)
- JWT auth via djangorestframework-simplejwt
- WebSocket chat via Django Channels + Daphne + InMemoryChannelLayer (dev only — no Redis)
- API docs via drf-spectacular (Swagger UI at `/api/docs/`, schema at `/api/schema/`)
- Dev-only settings in `config/settings.py`: `DEBUG=True`, `CORS_ALLOW_ALL_ORIGINS=True`

## Commands
```bash
# Setup
source .venv/bin/activate
# or rebuild venv: python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt

# Run dev server (ASGI Daphne/Channels — supports WebSocket)
python manage.py runserver

# Run tests (per app or all)
python manage.py test accounts
python manage.py test  # all 7 apps

# Rebuild migrations from scratch (SQLite dev only)
rm db.sqlite3 && for app in accounts topics events teams submissions notifications chat; do
  rm -f $app/migrations/*.py
done
python manage.py makemigrations && python manage.py migrate

# Create admin
python manage.py createsuperuser
```

## Architecture
- **7 apps**: accounts, topics, events, teams, submissions, notifications, chat
- **All apps wired** in `config/urls.py` under `/api/`
- **Permissions** are set per-view in each `views.py` via `get_permissions()`
- **Global default** is `IsAuthenticated` — only endpoints with explicit `AllowAny` are public

## When making changes
1. Always run `python manage.py makemigrations && python manage.py migrate` after model changes
2. Run `python manage.py runserver` and test endpoints with curl
3. Update ROADMAP.md with completed tasks
4. Follow existing patterns: ModelViewSet + ModelSerializer + DefaultRouter
5. Don't add comments to code unless asked
6. Permission classes go in `accounts/permissions.py` for shared, or inline via `get_permissions()`

## Permission model

| App | Public | Authenticated | Event Organizer | Admin/Staff |
|---|---|---|---|---|
| topics | list, retrieve | — | — | create, update, delete |
| accounts | register, login, token-refresh, followers, following | me, follow, block, blocked-list | — | — |
| events | list, retrieve event-types, events, faq | create event | update, delete, manage faq | event-types CRUD, topics CRUD, edit-requests |
| teams | list, retrieve | create team | — | — |
| submissions | list, retrieve questions & choices | submit answers | manage questions & choices | — |
| notifications | — | read own | — | create/update/delete |
| chat | list, retrieve channels, read messages | send messages | manage channels | — |
| schema/docs | full access | — | — | — |

## Key endpoints
- `POST /api/auth/register/` — public
- `POST /api/auth/login/` — public, returns `{access, refresh}`
- `GET/PATCH/DELETE /api/users/me/` — authenticated
- `POST/DELETE /api/users/{pk}/follow/` — authenticated
- `POST/DELETE /api/users/{pk}/block/` — authenticated
- WebSocket: `ws://host/ws/chat/{channel_id}/?token={jwt}`
