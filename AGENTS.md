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

# Run tests (142 tests across all 7 apps)
python manage.py test accounts
python manage.py test -v 2  # verbose, all apps

# Rebuild migrations from scratch (SQLite dev only)
rm db.sqlite3 && for app in accounts topics events teams submissions notifications chat; do
  rm -f $app/migrations/*.py
done
python manage.py makemigrations && python manage.py migrate

# Create admin
python manage.py createsuperuser

# Seed example data (7 users, 12 topics, 7 events, 4 teams, etc.)
python manage.py seed_data
python manage.py seed_data --force  # clear and re-seed
```

## Architecture
- **7 apps**: accounts, topics, events, teams, submissions, notifications, chat
- **All apps wired** in `config/urls.py` under `/api/`
- **Permissions** are set per-view in each `views.py` via `get_permissions()`
- **Global default** is `IsAuthenticated` — only endpoints with explicit `AllowAny` are public

## When making changes
1. Always run `python manage.py makemigrations && python manage.py migrate` after model changes
2. Run `python manage.py test` to verify nothing broke — 142 tests across all 7 apps
3. Follow existing patterns: ModelViewSet + ModelSerializer + DefaultRouter
4. Don't add comments to code unless asked
5. Permission classes go in `accounts/permissions.py` for shared, or inline via `get_permissions()`
6. **Authorization must be explicit** — use `perform_create` to gate writes on event-organizer/team-leader/ownership checks since DRF's object-level permissions don't fire on create
7. For list/retrieve views that should be user-scoped, override `get_queryset()` to filter by `request.user`

## Tests

- **142 tests** across all 7 apps, all passing
- Run `python manage.py test` (all) or `python manage.py test <app>` (per app) — 142 tests total
- Verbose: `python manage.py test -v 2`
- Tests use `rest_framework.test.APITestCase` — no running server needed
- **Pagination note**: paginated responses return `{"count": N, "results": [...]}` — always assert on `results`
- Test files mirror app structure: each `app/tests.py` covers that app's endpoints
- Key coverage: auth guards, CRUD, permission boundaries (organizer/leader/admin), follow/block, event edit request workflow, invitation accept/decline, chat channels + messages, edge cases (duplicates, nonexistent IDs, self-operations)

## Permission model

| App | Public | Authenticated | Event Organizer | Admin/Staff |
|---|---|---|---|---|
| topics | list, retrieve | — | — | create, update, delete |
| accounts | register, login, token-refresh, followers, following | me, follow, block, blocked-list | — | — |
| events | list, retrieve event-types, events, faq | create event | update, delete, manage faq | event-types CRUD, topics CRUD, edit-requests |
| teams | list, retrieve | create team, manage own participants | manage team | — |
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
- `GET /api/users/me/interests/` — authenticated, returns `[{id, topic: {id, name, slug}}]`
- `PUT /api/users/me/interests/` — authenticated, body `{topic_ids: [1,2,3]}` replaces all interests
- WebSocket: `ws://host/ws/chat/{channel_id}/?token={jwt}`
