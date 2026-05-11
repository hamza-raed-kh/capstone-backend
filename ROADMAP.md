# capstone-backend — build roadmap

## 1. topics ✅
- [x] model: Topic (name, slug)
- [x] serializer, viewset, router
- [x] API: `GET/POST /api/topics/`, `GET/PUT/PATCH/DELETE /api/topics/{id}/`
- [x] Swagger docs at `/api/docs/`

## 2. accounts ✅
- [x] model: User (AbstractBaseUser, email as USERNAME_FIELD, auto id PK)
- [x] model: UserInterest (through User ↔ Topic)
- [x] model: UserBlock (blocker + blocked, auto-unfollows)
- [x] model: UserFollower (followed + follower, unique_together)
- [x] serializer + views + URLs
- [x] auth: `POST /api/auth/register/`, `POST /api/auth/login/` (JWT), `POST /api/auth/token/refresh/`
- [x] profile: `GET/PATCH/DELETE /api/users/me/`
- [x] follow: `POST/DELETE /api/users/{pk}/follow/`, `GET /api/users/{pk}/followers/`, `GET /api/users/{pk}/following/`
- [x] block: `POST/DELETE /api/users/{pk}/block/`, `GET /api/users/blocked/`

## 3. events ✅
- [x] model: EventType (name, slug)
- [x] model: Event (organizer, title, status, visibility, capacity, team sizes, dates, event_type FK, topics M2M)
- [x] model: EventTopic (through Event ↔ Topic)
- [x] model: EventEditRequest (explicit proposed field columns: title, description, start_date, end_date, location, event_type)
- [x] model: EventInvitation (user FK, event FK, status, created_at)
- [x] model: FAQQuestion (event FK, question_text, answer_text, position)
- [x] serializer + viewset + router (flat CRUD)
- [x] action endpoints: `POST .../approve/`, `POST .../reject/` (is_staff), `POST .../accept/`, `POST .../decline/` (invitation)

## 4. teams ✅
- [x] model: Team (event FK, name, picture, status, ranking, computed members_count)
- [x] model: TeamParticipant (user FK, team FK, status, leader bool — unique_team_leader constraint)
- [x] serializer + viewset + router
- [x] API: `GET/POST /api/teams/`, `GET/PUT/PATCH/DELETE /api/teams/{id}/`
- [x] API: `GET/POST /api/team-participants/`, `GET/PUT/PATCH/DELETE /api/team-participants/{id}/`

## 5. submissions ✅
- [x] model: TextQuestion (event FK, content, required, position)
- [x] model: NumericQuestion (event FK, content, required, position, min, max, step)
- [x] model: MultipleChoiceQuestion (event FK, content, required, position, max_choices, min_choices)
- [x] model: Choice (question FK, content)
- [x] model: TextAnswer (team FK, text_question FK, answer_text)
- [x] model: NumericAnswer (team FK, numeric_question FK, answer_num)
- [x] model: ChoiceAnswer (team FK, choice FK)
- [x] serializer + viewset + router + URL wiring

## 6. notifications ✅
- [x] model: Notification (type choices, actor FK, content, link, event FK, created_at)
- [x] model: NotificationRecipient (notification FK, recipient FK, is_read, read_at)
- [x] serializer + viewset + router + URL wiring

## 7. chat ✅
- [x] model: Channel (event FK, team FK nullable+unique, name, visibility, type)
- [x] model: Message (channel FK, user FK, content, created_at)
- [x] serializer + viewset + router (REST endpoints for history)
- [x] WebSocket: `ws://.../ws/chat/<channel_id>/?token=<jwt>` with JWT auth
- [x] Access control: team-only channels, announcement send restriction (organizer/leaders)
- [x] Messages saved to DB and broadcast live to all group members

## Extras ✅
- [x] drf-spectacular schema at `/api/schema/`, Swagger UI at `/api/docs/`
- [x] schema 406 fix: fallback JSON + BrowsableAPI renderers for browser access
- [x] URL wiring for all 7 apps
- [x] Daphne ASGI server + Channels InMemoryChannelLayer for WebSocket chat
- [x] JWT auth via query-string token for WebSocket connections
- [x] Permission enforcement across all endpoints

## Permission Model

| App | Public (no auth) | Authenticated | Event Organizer | Admin/Staff |
|---|---|---|---|---|
| topics | list, retrieve | — | — | create, update, delete |
| accounts | register, login, token-refresh, followers, following | me (get/patch/delete), follow, block, blocked-list | — | — |
| events | list, retrieve event-types, events, faq | create event | update, delete, manage faq | event-types CRUD, topics CRUD, edit-requests |
| teams | list, retrieve | create team | — | — |
| submissions | list, retrieve questions & choices | submit answers | create/update/delete questions & choices | — |
| notifications | — | read own notifications | — | create/update/delete |
| chat | list, retrieve channels, read messages | send messages | create/update/delete channels | — |
| schema/docs | full access | — | — | — |
