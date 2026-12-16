# GearTRAC — Codebase Review Log

| | |
|---|---|
| **Project** | GearTRAC — gear / equipment tracker for TGP (CARSU, `@carsu.edu.ph` accounts) |
| **Review date** | 2026-11-28 |
| **Reviewed by** | Claude (AI code review) |
| **Scope** | Whole folder: `geartrac_backend/` (Django), `geartrac_frontend/` (Vue), root scripts |
| **Source files changed** | Review (§0–5): none. Apple-design redesign (§6): 20 frontend files, with originals backed up. Backend unchanged. |

---

## 0. TL;DR — the five things to fix first

1. **CRITICAL — anyone can log in as any user** (e.g. the Editor-in-Chief) by sending a self-made Google `id_token` to `/auth/google/`. Reproduced. → [S1](#s1)
2. **HIGH — slip approvals and returns have no authorization or state checks.** A staff member can confirm the return of their own slip before any approval; the Managing Editor can sign before the Circulations Manager. Reproduced. → [S4](#s4)
3. **HIGH — any user can read-mark or delete anyone's notifications, and "unuse" anyone's gear.** Reproduced. → [S3](#s3), [S5](#s5)
4. **HIGH — real-time notifications are mostly broken.** Celery reminders never reach browsers (in-memory channel layer), and the bell's WebSocket usually never connects on page load. → [B2](#b2), [B3](#b3)
5. **HIGH — Graphics Design Director and Senior Illustrator see zero slips** (a variable is never set). Reproduced. → [B1](#b1)

There is also **no git repo and no `migrations/` folders** in this copy, so put the project under version control before changing anything. → [D1](#d1), [W4](#w4)

---

## 1. How this review was done

| Check | Result |
|---|---|
| Read every source file (backend ~2,000 lines of Python excluding tests, frontend ~4,600 lines of Vue/JS/CSS) | — |
| `python -m py_compile` on all backend files | OK |
| Fresh venv + `pip install -r requirements.txt` (Python 3.10) | OK |
| `manage.py check` | No issues |
| `manage.py check --deploy` | 7 warnings: W004, W008, W009 (insecure SECRET_KEY), W012, W016, W018 (DEBUG), W020 (ALLOWED_HOSTS) |
| Existing test suite (`geartrac_app/tests.py`), run on SQLite | **56 / 56 pass** (48.7 s) |
| 11 extra "probe" tests written to reproduce suspected bugs (scratch copy only, **not** added to the project) | Results quoted below as **[verified]** |
| `makemigrations geartrac_auth geartrac_app --dry-run` | Would create `0001_initial` for both apps, so no migrations exist in this folder |
| Frontend `npm ci` + `eslint .` | **35 errors** |
| Frontend `vite build` (using a placeholder `google_keys.json`, since the real one isn't in the folder) | Builds: 238 KB JS / 150 KB CSS |

Everything except the syntax check ran on a scratch copy outside your folder. The only side effect inside your folder is the `__pycache__/` folders left by the `py_compile` syntax check. They're normal Python bytecode cache (running the server creates the same ones) and are safe to delete.

Labels used below:
- **[verified]** = reproduced with a test.
- **[code]** = found by reading the code (not executed).

---

## 2. Current structure of the codebase

### 2.1 Tech stack

| Layer | Tech |
|---|---|
| Backend | Django 5.2.6, Django REST Framework 3.16, dj-rest-auth 7.0.1 + django-allauth 65 (Google login), DRF Token auth stored in an httpOnly cookie |
| Real-time | Django Channels 4.3 + Daphne (WebSocket `/ws/notifications/`), **InMemoryChannelLayer** |
| Background jobs | Celery 5.5 + Redis broker, django-celery-beat (DatabaseScheduler) |
| Database | PostgreSQL (psycopg), using the `pg_trgm` trigram similarity for search |
| Frontend | Vue 3.5 + Vite 6, Vue Router 4, axios, Tailwind CSS v4 + daisyUI 5, Google Identity Services (`vue3-google-login`), `cally` date picker, Material Icons |

### 2.2 Directory tree (annotated)

```
geartrac/
├── START.sh                     # tmux launcher: Django, Vite, Celery worker, Celery beat (Linux/WSL only)
├── START.txt                    # same commands, written out by hand
├── requirements.txt             # pinned Python deps
├── .claude/skills/apple-design/ # Apple HIG design-review skill (installed 2026-11-28, see §6)
├── log/
│   ├── Logs.MD                  # ← this file
│   └── backup_2026-11-28_before-apple-design/  # frontend files as they were before the redesign
│
├── geartrac_backend/            # Django project
│   ├── manage.py
│   ├── geartrac_site/           # project config
│   │   ├── settings.py          # Postgres via ../.env, DRF, allauth, CORS, Channels, Celery
│   │   ├── urls.py              # /admin/, /auth/ → geartrac_auth, /api/ → geartrac_app
│   │   ├── asgi.py              # ProtocolTypeRouter: http + websocket
│   │   ├── wsgi.py
│   │   └── celery_app.py        # Celery app, autodiscovers tasks
│   │
│   ├── geartrac_auth/           # login + roles
│   │   ├── models.py            # Position (1:1 User): section, designation, permission_level
│   │   ├── views.py             # csrf, google, logout, validate, guest, details, permission
│   │   │                        #  + post_save signal: only @carsu.edu.ph, auto-create guest Position
│   │   ├── serializers.py       # UserSerializer
│   │   ├── urls.py / admin.py
│   │   └── tests.py             # empty
│   │
│   └── geartrac_app/            # inventory domain
│       ├── models.py            # Gear, Slip, Log, CustomNotification (+ User.log_access monkey-patch)
│       ├── views.py             # GearsView, LogsView, SlipsView, NotifyView (565 lines)
│       ├── serializers.py       # Gear/Log/Slip/Notification serializers
│       ├── authentication.py    # CookieTokenAuthentication (reads DRF token from `access_token` cookie)
│       ├── consumers.py         # NotificationConsumer (WebSocket)
│       ├── routing.py           # ws/notifications/
│       ├── signals.py           # post_save CustomNotification → push to WebSocket group user_<id>
│       ├── tasks.py             # Celery: notify_upcoming_returns, backup_database
│       ├── utils.py             # create_and_send_notification (broken, unused, see B6)
│       ├── urls.py / admin.py / apps.py
│       └── tests.py             # 56 tests: models, API, Celery task, WebSockets (1,286 lines)
│
└── geartrac_frontend/           # Vue 3 SPA
    ├── index.html, vite.config.js, package.json, eslint.config.js, jsconfig.json
    ├── tailwind.config.js, components.json      # shadcn-vue scaffolding (not used, see P4)
    ├── public/                  # favicon.ico, geartrac_logo.png
    └── src/
        ├── main.js              # createApp + router
        ├── api.js               # axios → http://localhost:8000/api/
        ├── auth.js              # axios → http://localhost:8000/auth/, Google code flow, global auth refs
        ├── router/index.js      # routes + beforeEach auth guard
        ├── composables/useTheme.js
        ├── lib/utils.js         # cn() helper (unused)
        ├── assets/              # base.css, main.css (Tailwind + daisyUI), theme.css
        ├── components/
        │   ├── NotificationButton.vue   # bell, dropdown, modal, WebSocket client
        │   ├── Notify.vue               # toast stack
        │   ├── Pagination.vue
        │   ├── Authenticate.vue         # email/password form (not wired to anything)
        │   └── ui/{alert,button,card,dialog}/  # shadcn-vue components (unused)
        └── views/
            ├── HomeView.vue      # landing page
            ├── LoginView.vue     # Google sign-in / profile / logout
            ├── SignupView.vue    # uses Authenticate.vue (dead)
            ├── GearsView.vue     # list/search/filter; use, unuse, borrow, update condition (844 lines)
            ├── SlipsView.vue     # slips list; accept, decline, for-return, confirm-return (800 lines)
            ├── LogsView.vue      # audit log, filters, CSV export (597 lines)
            └── DashboardView.vue # sidebar shell embedding Gears/Slips/Logs as tabs
```

**Expected but missing from this folder:** `migrations/` (both apps), `.env`, `google_keys.json` (imported by `src/auth.js`), a root `README`, a root `.gitignore`, and `.git`.

### 2.3 Data model

| Model | Key fields | Notes |
|---|---|---|
| `geartrac_auth.Position` | `user` (1:1, **related_name='user'**), `section`, `designation`, `permission_level` | `permission_level` is derived on save: guest 0, staff 1, editorial 2, managerial 3, executive 3 |
| `Gear` | `name`, `property_number` (unique), `condition` (great/good/bad/broken), `owner` FK, `used_by` FK, `borrowed_by` FK, `used`/`borrowed` bools | The `used`/`borrowed` booleans are recomputed from the FKs on every save |
| `Slip` | `custom_id` ("YYYY-NNN"), `slipped_by`, `gear_borrowed` M2M, dates, `purpose`, `condition_before/after`, flags `currently_active`, `for_return`, `returned`, `declined`, signatures `circulations_manager_signature`, `managing_editor_signature`, `editor_in_chief_signature` | `save()` marks gear borrowed while active and releases it when inactive |
| `Log` | `user`, `gear` M2M, `slip` FK, `action` (use, unuse, borrow, slip_confirmed, for_return, confirm_return, declined), `timestamp` | Audit trail |
| `CustomNotification` | `recipient`, `message` (100 chars), `read`, `timestamp` | Pushed live via signal → Channels |

### 2.4 API surface

| Method | Path | Input | Who can call it | What it does |
|---|---|---|---|---|
| GET | `/auth/csrf/` | — | anyone | Sets the CSRF cookie |
| POST | `/auth/google/` | `{code}` | anyone | Exchanges the Google code, creates a DRF token, sets the `access_token` cookie |
| POST | `/auth/logout/` | — | logged in | Deletes the token and the cookie |
| GET | `/auth/validate/` | — | logged in | 200 if level ≥ 1, else 403 |
| GET | `/auth/guest/` | — | logged in | 200 if level 0 |
| GET | `/auth/details/` | — | logged in | username, email, names, section, designation |
| GET | `/auth/permission/` | — | logged in | `{level}` |
| GET | `/api/gear/` | `page, search, available, request_user_owner` | level ≥ 1 | Gear list (5 per page) |
| POST | `/api/gear/` | `action=use\|borrow, gear_id[]` (+ `expected_return_date, condition_before, purpose`) | level ≥ 1 | Use gear, or borrow it (creates a Slip) |
| PUT | `/api/gear/` | `action=unuse\|update_condition` | level ≥ 1 (condition: CM/ME/EIC) | Release gear / change condition |
| GET | `/api/log/` | `search, action, date, month, year, no_pagination` | editorial and up | Audit log (5 per page, or all for CSV) |
| GET | `/api/slip/` | `archived, active, approvals, search, date, month, year` | level ≥ 1 | Slips visible to the caller's role (6 per page) |
| PUT | `/api/slip/` | `action=accept\|declined\|for_return\|confirm_return, slip_id (custom_id), condition_after` | level ≥ 1 | Slip workflow transitions |
| POST | `/api/notification/` | `action=mark_as_read\|mark_all_as_read\|delete_notification, notification_id` | level ≥ 1 | Notification management |
| WS | `/ws/notifications/` | `access_token` cookie | logged in | Last 20 notifications on connect, then live updates |

### 2.5 Main flows

**Login**
1. The frontend opens the Google code client popup.
2. It POSTs `code` to `/auth/google/`.
3. dj-rest-auth exchanges the code with Google (`callback_url='postmessage'`).
4. A DRF Token is created and returned as the httpOnly `access_token` cookie.
5. Every API call is authenticated by `CookieTokenAuthentication`; the WebSocket consumer parses the same cookie.

New users are created as `guest` (level 0) by a `post_save` signal, which also rejects non-`@carsu.edu.ph` emails. An admin promotes them in Django admin.

**Borrowing workflow (as implemented)**
1. A staff member picks gear and clicks Borrow. A Slip is created and the gear is marked borrowed immediately. Log `borrow`; the Circulations Manager (CM) is notified.
2. The CM accepts: `circulations_manager_signature`. The Managing Editor (ME) and the borrower are notified.
3. The ME accepts: `managing_editor_signature`. The Editor-in-Chief (EIC) and the borrower are notified.
4. The EIC accepts: `editor_in_chief_signature`. The borrower is notified.
   - At any point, an editorial-level user or higher can **decline**: the slip becomes inactive and the gear is released.
5. The borrower clicks Return (`for_return`). The slip becomes inactive, **the gear is released right away**, and the CM is notified.
6. The CM confirms the return and records `condition_after`. The slip is marked `returned` and the borrower is notified.

**Who sees which slips (`GET /api/slip/`)**
- **staff:** their own slips.
- **editorial:** their team's slips. Only Senior Video/Photojournalist work today; see B1.
- **managerial / executive:** all slips, plus an "approvals" queue per designation.

**Notifications:** a `CustomNotification` is saved → `signals.py` → `channel_layer.group_send("user_<id>")` → `NotificationConsumer` → `NotificationButton.vue`.

**Celery beat** (schedule stored in the DB through django-celery-beat):
- `notify_upcoming_returns`: reminders 24 h, 12 h, 6 h and 1 h before the due time, plus an overdue alert, sent to the borrower and the CM.
- `backup_database`: `pg_dump` into `geartrac_backend/backups/`.

### 2.6 Frontend routes

| Route | View | Guard |
|---|---|---|
| `/` | HomeView | — |
| `/login` | LoginView | — |
| `/signup` | SignupView (dead form) | — |
| `/gears`, `/slips`, `/logs` | standalone views | requiresAuth |
| `/dashboard` | DashboardView (tabs embedding the same three views) | requiresAuth + non-guest |

---

## 3. Findings

Severity: **CRITICAL** › **HIGH** › **MEDIUM** › **LOW**. IDs are stable, so you can refer to them in commits ("fix S1").

### 3.1 Security

<a id="s1"></a>
#### S1 — CRITICAL [verified] Login bypass: forged Google `id_token` is accepted
- **Where:** `geartrac_auth/views.py` lines 84–101 (`CustomGoogleOAuth2Adapter`), together with how dj-rest-auth's `SocialLoginView` works.
- **What:**
  - The custom adapter decodes the `id_token` with `verify_signature: False`.
  - dj-rest-auth also accepts `{"access_token": ..., "id_token": ...}` **straight from the client** (not only a `code`). It passes the client's `id_token` into `complete_login`.
  - `SOCIALACCOUNT_EMAIL_AUTHENTICATION(_AUTO_CONNECT) = True` links the result to whatever existing account has that email.
- **Proof:** I POSTed `access_token: "anything"` plus a JWT signed with a random key, claiming `email = <EIC's email>`, to `/auth/google/`. Result: **200 OK**, `access_token` cookie set, and the token belongs to the Editor-in-Chief.
- **Fix:**
  1. In `GoogleLogin.post`, reject any request that has no `code` (the frontend only sends `code`).
  2. Delete `CustomGoogleOAuth2Adapter` and use allauth's stock `GoogleOAuth2Adapter`, which verifies the signature. Keep `CustomGoogleOAuth2Client`: it's still needed for the dj-rest-auth 7.0.1 ↔ allauth 65 `scope` argument mismatch. Re-test login afterwards.
  3. After deploying, delete all rows in `authtoken_token` so any token issued through this hole stops working.

<a id="s2"></a>
#### S2 — HIGH [verified] CSRF isn't enforced on the cookie-authenticated API
- **Where:** `geartrac_app/authentication.py`.
- **What:**
  - The browser sends the `access_token` cookie automatically, but DRF only checks CSRF inside `SessionAuthentication`, and this class skips that check.
  - The frontend fetches `/auth/csrf/` but never sends the token: axios defaults to the `XSRF-TOKEN` / `X-XSRF-TOKEN` names, while Django uses `csrftoken` / `X-CSRFToken`.
- **Proof:** a client with CSRF checks on, holding only the cookie, POSTed `use` on a gear → **200**.
- **Mitigation today:** `SameSite=Lax` stops most cross-*site* POSTs in modern browsers. Treat that as a safety net, not the control.
- **Fix:**
  - In `CookieTokenAuthentication.authenticate`, call DRF's `enforce_csrf` (copy it from `SessionAuthentication`).
  - In axios, set `xsrfCookieName: 'csrftoken'`, `xsrfHeaderName: 'X-CSRFToken'` and `withXSRFToken: true`.
  - Fill in `CSRF_TRUSTED_ORIGINS`.

<a id="s3"></a>
#### S3 — HIGH [verified] Notifications IDOR
- **Where:** `views.py` `NotifyView`, lines 538–563.
- **What:** `mark_as_read` and `delete_notification` look the notification up by id only. User B marked as read, then deleted, user A's notification (both reproduced).
- **Fix:** `CustomNotification.objects.filter(id=..., recipient=request.user)` in every branch.

<a id="s4"></a>
#### S4 — HIGH [verified] Slip actions don't check the caller's role or the slip's state
- **Where:** `views.py` `SlipsView.put`, lines 404–530.
- **What:**
  - `confirm_return` has **no permission check**. A staff member confirmed the return of their *own, just-created, unapproved* slip, with `condition_after = "whatever"` → 200.
  - `accept` doesn't enforce order. The ME signed while the CM signature was still `False` → 200. The EIC can sign first too.
  - `declined` lets any editorial-level user or higher decline *any* slip, even a returned one.
  - `for_return` works on declined or returned slips.
  - An unknown `action` returns nothing, so DRF raises an `AssertionError` → **500**.
- **Fix:** validate the input (serializer with a `ChoiceField` for `action` and the conditions), then check role **and** current state for each action. See W1 for the cleanest way to do this.

<a id="s5"></a>
#### S5 — MEDIUM [verified] Anyone can "unuse" someone else's gear
- **Where:** `views.py` `GearsView.put`, `unuse`, lines 156–171.
- **Fix:** `Gear.objects.filter(id__in=gear_id, used_by=request.user)`. Add an explicit manager override if one is wanted.

<a id="s6"></a>
#### S6 — MEDIUM [code] The WebSocket has no Origin check
- **Where:** `geartrac_site/asgi.py`.
- **What:** auth is cookie-based and the handshake origin isn't validated (cross-site WebSocket hijacking). `SameSite=Lax` mostly mitigates it, but this is cheap defence in depth.
- **Fix:** wrap the websocket router in `AllowedHostsOriginValidator(...)`.

<a id="s7"></a>
#### S7 — MEDIUM [verified] Insecure settings are hard-coded
- **Where:** `settings.py`.
- **What:**
  - The `SECRET_KEY` is committed in source.
  - `DEBUG = True` and `ALLOWED_HOSTS = []`.
  - `CORS_ALLOW_ALL_ORIGINS` is on together with credentials while DEBUG.
  - `CSRF_COOKIE_SECURE = False`.
  - `check --deploy` gives 7 warnings.
- **Fix:** read `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS` and `CSRF_TRUSTED_ORIGINS` from `.env`, and rotate the key.

<a id="s8"></a>
#### S8 — MEDIUM [code] The login response leaks the token, and tokens never expire
- **Where:** `geartrac_auth/views.py` `GoogleLogin.post`, lines 108–122.
- **What:** the token is set as an httpOnly cookie, but it's *also* returned in the JSON body (`key`), which cancels out the point of httpOnly. DRF tokens never expire.
- **Fix:** `response.data.pop('key', None)`. Rotate the token on every login, and consider an expiring token later.

<a id="s9"></a>
#### S9 — LOW [verified] The Google OAuth client file is imported into the frontend
- **Where:** `src/auth.js` line 5 imports `../../google_keys.json` (the whole Google client file, which normally contains `client_secret`).
- **What:**
  - The production build tree-shakes the secret out (verified with a placeholder file).
  - `npm run dev`, which is how START.sh runs the app, serves the whole JSON module to the browser.
  - The file isn't in the folder, so a fresh copy doesn't build.
- **Fix:** `VITE_GOOGLE_CLIENT_ID=...` in `geartrac_frontend/.env`, read with `import.meta.env`.

<a id="s10"></a>
#### S10 — LOW [code] The email-domain rule is enforced by "create, then delete and raise"
- **Where:** `geartrac_auth/views.py` lines 40–47.
- **What:**
  - A non-CARSU sign-in creates the user, deletes it, and raises inside a signal → **HTTP 500**.
  - The frontend handler then crashes too (see B17), so the person sees nothing.
  - The check is also case-sensitive.
- **Fix:** a custom allauth `SocialAccountAdapter` (`is_open_for_signup` / `pre_social_login`) that rejects cleanly with a message. Compare in lowercase, and pass `hd=carsu.edu.ph` to Google.

### 3.2 Bugs

<a id="b1"></a>
#### B1 — HIGH [verified] Graphics Design Director and Senior Illustrator see no slips
- **Where:** `views.py` lines 304–311.
- **What:** those branches build `staff_positions` but never set `staff_users`. Reproduced: both roles get `count = 0` while their team has a slip. Every other editorial designation (news_editor, sports_editor…) also gets an empty list.
- **Fix:** add `staff_users = [p.user for p in staff_positions]`, and decide what the other editors should see (see open questions).

<a id="b2"></a>
#### B2 — HIGH [code] Celery-generated notifications never arrive live
- **Where:** `settings.py` `CHANNEL_LAYERS` uses `InMemoryChannelLayer`.
- **What:** the in-memory layer only works inside one process. Reminders are created in the **Celery worker** process, so the signal's `group_send` stays in the worker's memory and never reaches Daphne. Users only see reminders after reconnecting.
- **Fix:** `pip install channels-redis` and switch to `channels_redis.core.RedisChannelLayer` (Redis is already running for Celery).

<a id="b3"></a>
#### B3 — HIGH [code] The notification bell's WebSocket usually never connects — **FIXED 2026-11-28 (frontend)**
- **Where:** `NotificationButton.vue` lines 44–47.
- **What:**
  - `onMounted` returns early when `isAuthenticated` is false.
  - In the top nav, the button mounts *before* `initAuth()` finishes, so on a fresh load (and right after login, which does a full reload) the socket is never opened.
  - It only works where the button mounts later (inside `/dashboard`).
  - There's no reconnect logic either.
- **Fix:** `await waitForAuthInit()` (or `watch(isAuthenticated)`) before connecting, plus a reconnect with backoff.

<a id="b4"></a>
#### B4 — MEDIUM [verified] Condition values are saved in the wrong case — **FIXED in the frontend 2026-11-28** (backend validation still to do)
- **Where:** `GearsView.vue` line 164 and `SlipsView.vue` line 202 use `innerText` ("Great"). The backend saves it unvalidated.
- **Proof:** `condition_before` stored in the DB as `'Great'` instead of `'great'`.
- **Fix:** send the value from the code (`'great'`), and validate against the choices on the backend.

<a id="b5"></a>
#### B5 — MEDIUM [code] Some error toasts never show — **FIXED in the frontend 2026-11-28** (`errorMessage()` reads `error`, `message`, `detail`)
- **Where:** `views.py` lines 98–103 return `{"message": ...}` (broken / already borrowed / in use), but the frontend reads `error.response.data.error` (GearsView 134, 157, 227; SlipsView 131…195).
- **What:** the message is `undefined`, `Notify.vue` ignores it, and the user gets no feedback.
- **Fix:** use one error key everywhere (DRF's `detail` is conventional) plus a shared frontend helper (see Q7).

<a id="b6"></a>
#### B6 — MEDIUM [verified] `utils.create_and_send_notification` is broken
- **What:** it uses `user=` (the field is `recipient`) → `TypeError`. It would also double-send, because the signal already pushes, and its payload lacks `created`, which the consumer reads.
- It isn't used anywhere. **Delete it.**

<a id="b7"></a>
#### B7 — MEDIUM [verified] The reminder task crashes on ordinary data
- **Where:** `tasks.py` `notify_upcoming_returns`.
- **What:**
  - With no Circulations Manager → `DoesNotExist`; with two → `MultipleObjectsReturned`. Either way the whole run is aborted.
  - Any active slip with `expected_return_date = NULL` → `AttributeError` (reproduced).
  - The borrower's overdue alert is deleted and re-created on **every** beat run, so it re-notifies forever. The CM's isn't.
- **Fix:** filter `expected_return_date__isnull=False`, handle the CM lookup gracefully, catch errors per slip, and store "last reminder sent" on the Slip.

<a id="b8"></a>
#### B8 — MEDIUM [verified] `asgi.py` can't be loaded by a real ASGI server
- **What:** it imports `geartrac_app.routing` (and therefore models) before Django is set up → `AppRegistryNotReady` (reproduced). It only works through `manage.py runserver`, so `daphne geartrac_site.asgi:application` in production will fail.
- **Fix:** set `DJANGO_SETTINGS_MODULE`, call `get_asgi_application()` first, *then* import the routing.

<a id="b9"></a>
#### B9 — MEDIUM [verified] New users get `section = "Guest"` (capital G)
- **Where:** `geartrac_auth/views.py` line 47.
- **What:** the valid choice is `'guest'`. The level still works out to 0, but the admin dropdown shows an invalid value and any `== 'guest'` check fails.
- **Fix:** use `section='guest'`, plus a one-line data fix for existing rows.

<a id="b10"></a>
#### B10 — LOW [code] `Slip.custom_id` is only persisted because the view saves twice
- **What:** `Slip.save()` generates the ID *after* `super().save()` and doesn't save again. A `Slip.objects.create(...)` on its own leaves `custom_id = ''`.
- **Fix:** save again with `update_fields=['custom_id']` right after generating it.

<a id="b11"></a>
#### B11 — LOW [code] Slips are sorted by `custom_id` as text
- **Where:** `views.py` line 393.
- **What:** "2026-1000" sorts *below* "2026-999".
- **Fix:** order by `-id` or `-borrowed_date`.

<a id="b12"></a>
#### B12 — LOW [code] Bad query params cause 500s
- **What:** `int(month)` / `int(year)` on bad input, and in LogsView an invalid `date` (`parse_date` returns None).
- **Fix:** validate the params and return 400.

<a id="b13"></a>
#### B13 — LOW [code] Null crashes when `slipped_by` is NULL (the field allows it)
- **Where:** `Slip.__str__`, `SlipSerializer.get_slipped_by` (the `elif` dereferences None), `LogSerializer.get_slipped_by`.

<a id="b14"></a>
#### B14 — LOW [code] Log search returns duplicate rows
- **Where:** `views.py` lines 243–247.
- **What:** annotating `TrigramSimilarity('gear__name', …)` over an M2M produces one row per gear, so a log with 3 gears can appear 3 times and pagination counts are off.
- **Fix:** score with a `Subquery` / `Max`, or search gear separately and use `filter(id__in=...)`.

<a id="b15"></a>
#### B15 — LOW [code] `NotifyView` details
- `filter()` never raises `DoesNotExist`, so that `except` is dead code.
- Unknown actions return 200.
- `mark_all_as_read` saves one row at a time, sending one WebSocket push per notification.
- "Clear all" in the UI sends one HTTP request per notification. Add a `delete_all` action.

<a id="b16"></a>
#### B16 — LOW [code] `main.js`: `app.use(router, GAuth)` — **FIXED 2026-11-28** (package still listed in package.json)
- **What:** `GAuth` is passed as router *options* and never installed. It's also a Vue 2 plugin (old `gapi.auth2`), yet its code still ends up in the bundle.
- **Fix:** remove `vue-google-oauth2`.

<a id="b17"></a>
#### B17 — LOW [code] `auth.js` details
- Logout redirects to the relative path `'login'`; use `'/login'`.
- `redirect_uri` points to a URL that doesn't exist (`/api/v1/auth/google/callback/`). It's ignored in popup mode; remove it.
- `sendCodeToBackend` reads `error.response.data.error[0]`, which doesn't exist in dj-rest-auth errors, so the catch block itself throws.
- `authTest()` is dead code.

<a id="b18"></a>
#### B18 — LOW [code] `index.html` details — **FIXED 2026-11-28**
- `lang="eng"` should be `en`.
- The favicon points at `/GearTRAC LOGO.png`, which doesn't exist (`public/` has `favicon.ico` and `geartrac_logo.png`).
- The hard-coded `class="dark"` fights with `useTheme`.

<a id="b19"></a>
#### B19 — LOW [code] CSV export — **FIXED 2026-11-28**
- **Where:** `LogsView.vue` line 183.
- **What:** quotes inside cells aren't escaped, cells aren't protected against spreadsheet formula injection (`=`, `+`, `-`, `@`), and the object URL is never revoked.
- **Fix:** escape `"` as `""` and prefix risky cells with `'`.

### 3.3 Workflow and data integrity

<a id="w1"></a>
#### W1 — HIGH [code] Slip state is 7 independent booleans
- **What:** `currently_active`, `for_return`, `returned`, `declined` plus 3 signatures allow contradictory combinations (e.g. returned *and* declined). The rules are scattered across `SlipsView.get` and `put`.
- **Fix:** one `status` field with explicit transitions, and one function that checks "who may move a slip from X to Y":
  `pending_cm → pending_me → pending_eic → approved → return_requested → returned` (+ `declined`).
  This also fixes S4 almost for free.
- **Behaviour to confirm with the team:** gear is released at **for_return** (when the borrower clicks Return), *before* the CM inspects it. Someone else can grab it before `condition_after` is recorded.

<a id="w2"></a>
#### W2 — HIGH [code] Deleting a user wipes inventory and audit history
- **What:**
  - `Gear.owner` is CASCADE, so deleting a user **deletes their gear records**.
  - `Log.user` is CASCADE, `Slip.slipped_by` is CASCADE, and `Log.slip` is CASCADE, so the audit trail disappears with the user.
- **Fix:** use `PROTECT` or `SET_NULL` for audit and inventory relations, and deactivate users (`is_active=False`) instead of deleting them.

<a id="w3"></a>
#### W3 — MEDIUM [code] Race condition on borrow/use
- **What:** the availability check and the update aren't atomic, so two people can grab the same gear at the same moment.
- **Fix:** `transaction.atomic()` + `select_for_update()` on the gear rows.

<a id="w4"></a>
#### W4 — MEDIUM [verified] No migrations in the project, and `pg_trgm` is never enabled
- **What:**
  - Neither app has a `migrations/` folder here; a dry run creates `0001_initial` for both. If they exist only on someone's machine, the schema isn't reproducible.
  - Trigram search needs the `pg_trgm` extension, which nothing creates.
- **Fix:**
  - Find or regenerate the migrations and commit them.
  - Add `django.contrib.postgres` to `INSTALLED_APPS` and a migration with `TrigramExtension()`.
  - **Check first** whether the production DB already has tables; if it does, use `migrate --fake-initial`.

<a id="w5"></a>
#### W5 — MEDIUM [code] The code assumes exactly one holder per key role
- **What:** `Position.objects.get(designation='circulations_manager' | 'managing_editor' | 'editor_in_chief')` appears in 5 places, so a handover period with two holders → 500.
- **Fix:** either enforce uniqueness (conditional `UniqueConstraint`) or notify every holder via `filter()`.

<a id="w6"></a>
#### W6 — LOW [code] The beat schedule lives only in the database
- **What:** `DatabaseScheduler` with no schedule in code means a fresh environment sends no reminders and takes no backups until someone creates the periodic tasks in admin.
- **Fix:** a data migration or `CELERY_BEAT_SCHEDULE`.

<a id="w7"></a>
#### W7 — LOW [code] `backup_database` problems
- Writes into the code folder (`BASE_DIR/backups`) and never prunes old backups.
- Uses `cp`, which doesn't exist on Windows.
- The MySQL branch puts the password on the command line.
- A missing `DB_HOST` env var passes `None` → `TypeError`.

### 3.4 Performance

<a id="p1"></a>
#### P1 — MEDIUM [code] N+1 queries in every list endpoint
- **What:**
  - The serializers touch `owner`, `used_by`, `borrowed_by`, `slipped_by`, `slip.slipped_by` and the M2M gear with no `select_related` / `prefetch_related`.
  - `.exists()` followed by `.all()` doubles the queries.
  - The CSV export (`no_pagination=true`) can run thousands of queries.
- **Fix:**
  - `Gear`: `select_related('owner','used_by','borrowed_by')`
  - `Slip`: `select_related('slipped_by').prefetch_related('gear_borrowed')`
  - `Log`: `select_related('user','slip__slipped_by').prefetch_related('gear')`
  - Drop the `.exists()` checks.

<a id="p2"></a>
#### P2 — LOW [code] Search fires a request on every keystroke
- **What:** Gears, Slips and Logs search on every keystroke (only the year field is debounced), and responses can arrive out of order.
- **Fix:** a 300 ms debounce plus `AbortController`.

<a id="p3"></a>
#### P3 — LOW [code] Every page load makes 5 auth requests
- **What:** `guest/`, `validate/`, `guest/` again, `details/`, `permission/`.
- **Fix:** one `/auth/me/` returning `{authenticated, is_guest, level, details}`.

<a id="p4"></a>
#### P4 — LOW [verified] Unused dependencies and scaffolding
- No view uses these: `src/components/ui/*`, `src/lib/utils.js`, `components.json`, `tailwind.config.js` (Tailwind v4 doesn't read it without `@config`; it also uses `require` in an ES module), `reka-ui`, `lucide-vue-next`, `class-variance-authority`, `clsx`, `tailwind-merge`, `tailwindcss-animate`, `webpack`, `vue-google-oauth2`.
- Remove them, or start using them consistently (pick daisyUI **or** shadcn-vue, and Material Icons **or** lucide).

### 3.5 Code quality and maintainability

| ID | Finding | Suggestion |
|---|---|---|
| <a id="q1"></a>Q1 | The date-filter code (date / month / year, Manila time via `pytz`) is copy-pasted in LogsView and SlipsView (~25 lines each) | Set `TIME_ZONE = 'Asia/Manila'`, then use `timestamp__date=`, `__year=`, `__month=` lookups in one helper; replace `pytz` with `zoneinfo` |
| <a id="q2"></a>Q2 | "Action-dispatch" views: one POST/PUT handles 2–4 actions via an `action` field, with no input validation | DRF ViewSets with `@action` routes (`POST /api/slips/{id}/accept/`) and input serializers; each action gets its own permission class |
| <a id="q3"></a>Q3 | Confusing `related_name`s: `Position.user` uses `related_name='user'`, so `user.user` is a Position; Gear's `owner` / `used_by` / `borrowed_by` make `user.owner` a Gear queryset | Rename (`position`, `owned_gear`, `gear_in_use`, `gear_on_loan`, …); needs a migration |
| <a id="q4"></a>Q4 | Monkey-patching `User` (`add_to_class` for `log_access`, `section`, `designation`) | Small helper functions (`get_position(user)`) or a proper profile accessor |
| <a id="q5"></a>Q5 | Star imports; `Position` imported twice (views.py 16 & 18); mid-file imports in tasks.py; `print(slips)` left in views.py 391; `CustomIsAuthenticated` actually means "staff or above"; the domain signal lives in `views.py` | Clean up; rename to `IsStaffOrAbove`; move signals to `signals.py` |
| <a id="q6"></a>Q6 | The frontend decides "Used by You" by comparing **full-name strings** (GearsView 89, 252, 261), which breaks for two people with the same name or a user with no name | Have the API return `used_by_id` / `borrowed_by_id`, or `is_mine: true` |
| <a id="q7"></a>Q7 | ~15 copies of the same `.then/.catch → notify` code; modals opened with `document.querySelector('#id')`; `http://localhost:8000` / `ws://localhost:8000` hard-coded in 3 files | A `useApi()` composable that handles toasts; template refs for modals; `VITE_API_URL` / `VITE_WS_URL` env vars |
| <a id="q8"></a>Q8 | ESLint: **35 errors** (unused imports and vars, prop mutation in `Notify.vue`, `require` in ESM, `<Transition>` without `v-if` in DashboardView so the tab animation never runs); `main.css` mixes Tailwind v3 `@tailwind` directives with the v4 `@import` | Run `npm run lint`, then fix the remaining errors by hand |
| <a id="q9"></a>Q9 | Duplicate UIs: `/gears`, `/slips`, `/logs` exist both as pages and as Dashboard tabs; `/signup` + `Authenticate.vue` is a dead email/password form (login is Google-only); the Home page advertises "low stock, maintenance reminders" and "laboratory equipment", which the app doesn't do | Pick one navigation model; remove the signup route; update the copy |
| <a id="q10"></a>Q10 | `settings.py` details: `AUTHENTICATION_BACKEND` is a typo (must be `AUTHENTICATION_BACKENDS`, a list), so allauth's backend is never registered; `CorsMiddleware` is listed **last**, but django-cors-headers requires it before `CommonMiddleware`; `PAGE_SIZE: 1` is a leftover; `load_dotenv('../.env')` depends on the *current directory*, so starting from elsewhere leaves the DB settings as `None` | Fix the typo; move CORS up; set a real `PAGE_SIZE`; `load_dotenv(BASE_DIR.parent / '.env')` |
| <a id="q11"></a>Q11 | dj-rest-auth 7.0.1 emits deprecation warnings against allauth 65 | Upgrade dj-rest-auth when convenient, then re-test login |
| <a id="q12"></a>Q12 | Tests: `geartrac_auth/tests.py` is empty; no tests cover **authorization** (who may do what), which is where most bugs above live; no frontend tests | Turn the probe scenarios from this review into permanent tests |

### 3.6 Setup and DevOps

<a id="d1"></a>
#### D1 — HIGH No version control
- **What:** the folder has no `.git` and no root `.gitignore`, so any edit (by you or by me) can't be reviewed or undone.
- **Fix:** `git init`, add a root `.gitignore` (`.env`, `google_keys.json`, `pyvenv/`, `__pycache__/`, `backups/`, `node_modules/`, `dist/`), and commit the current state *before* fixing anything.

<a id="d2"></a>
#### D2 — MEDIUM No setup docs
- **What:** no root README and no `.env.example`. The backend needs `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` and `DB_PORT`, plus a Google SocialApp in admin and `SITE_ID = 2`. The frontend README is the Vite template.

<a id="d3"></a>
#### D3 — MEDIUM Start scripts don't match Windows
- **What:**
  - `START.sh` needs tmux and `pyvenv/bin/activate` (Linux/WSL). On Windows the venv lives in `pyvenv\Scripts\activate`.
  - The Celery worker on Windows normally needs `--pool=solo`.
  - `START.txt` and `START.sh` disagree on worker flags (`-E`).
- **Fix:** add a `START.ps1`, or one Procfile run with `honcho`.

<a id="d4"></a>
#### D4 — LOW `requirements.txt` cleanup
- Both `dotenv` and `python-dotenv` are listed; keep `python-dotenv`.
- Both `psycopg` and `psycopg2-binary` are listed; keep `psycopg`.
- `PyJWT` is only needed by the adapter S1 removes.
- `pytz` can go after Q1.
- Add `channels-redis` (B2).

---

## 4. Recommended fix order

**Phase 0 — prep (≈15 min)**
- D1: `git init`, `.gitignore`, commit the current state.

**Phase 1 — security (do before anyone else uses the system)**
- S1: require `code`, use the stock Google adapter, then wipe tokens.
- S3, S5: scope notification and unuse queries to `request.user`.
- S4: role + state checks on every slip action (or go straight to W1).
- S2: enforce CSRF, plus the axios CSRF config.
- S8: stop returning `key`.
- S7: env-driven settings.

**Phase 2 — broken features**
- B1, B2 (channels-redis), B3, B4, B5, B7, B8, B9.
- W4 (migrations + `pg_trgm`).
- W2 (`on_delete`).
- Q10 (settings typos).

**Phase 3 — clean-up and refactor**
- W1 (slip `status` state machine), Q2 (ViewSets + serializers), P1 (query optimisation).
- Q1 (timezone helper), Q6 / Q7 (frontend API helper, ids instead of names).
- P4 (remove unused deps), Q8 (lint).
- Q12 (permission tests).
- D2 / D3 (docs and start scripts).

## 5. Open questions for the team

1. Should gear become available when the borrower clicks **Return**, or only after the Circulations Manager **confirms** it (W1)?
2. Can more than one person hold Circulations Manager, Managing Editor or Editor-in-Chief at the same time (W5)?
3. Which editorial heads should see which teams' slips? Today only Senior Video/Photojournalist work, and News/Sports/Feature/etc. editors see nothing (B1).
4. Do `migrations/` folders exist somewhere (another machine or a gitignored folder)? Is `pg_trgm` enabled on the real database (W4)?
5. Where will this be deployed: a Windows PC or a Linux server? That decides D3, B8 and the Celery pool.

---

## 6. Apple design skill: review and redesign (2026-11-28)

### 6.1 What was installed

- **Skill:** [dickwu/apple-design-skill](https://github.com/dickwu/apple-design-skill) at commit `ab027f0`, MIT licence.
- **Location:** `.claude/skills/apple-design/`, containing `SKILL.md`, 124 pages of Apple's Human Interface Guidelines in `references/hig/`, and the curated guides.
- **How it loads:** Claude Code picks it up automatically for this project. It's a design-review method: five audit lenses, cited guidelines, and an "improvement mode".
- **Scope for GearTRAC:** this is a Vue **web** app, so the skill applies Apple's design *principles and foundations* (accessibility, color, type, layout, writing). It doesn't apply native iOS/macOS conventions.

### 6.2 Design review (skill report format)

**Summary — rating before: Critical issues.**
- The app's job is "find free gear, file a borrower's slip, collect three signatures".
- The UI didn't express that job: every row had the same blue "View" button, and the slip's three-signature approval (the most characteristic thing about the product) was hidden inside a dialog.
- It broke on phones and in light appearance.

**Critical**
1. **Unusable at phone width.**
   - *What:* at 390 px the sidebar is fixed at 320 px, and the 12-column table squeezes item names into about 70 px.
   - *Why:* `layout.md › Size classes`: "Determine layout based on size classes, not device type or orientation."
   - *Fix:* a sidebar at ≥ 768 px; a top bar plus bottom tab bar below that; list rows reflow to a stacked layout.
2. **Light appearance broken.**
   - *What:* the shell was hard-coded dark while daisyUI followed the system. In light mode, checkboxes became invisible, dialogs showed blue text on white, and dark and light surfaces mixed.
   - *Why:* `dark-mode.md › Best practices`: "Ensure that your app looks good in both appearance modes."
   - *Fix:* one semantic token set for light and dark; daisyUI themes mapped onto it.
3. **Contrast failures.**
   - *What:* blue-600 text on dark surfaces measured 2.84:1 ("TRAC", acronym letters). The notification buttons measured 2.74:1 and 2.90:1.
   - *Why:* `accessibility.md › Vision`: text up to 17 pt needs 4.5:1.
   - *Fix:* every text token measured ≥ 4.5:1 in both appearances (values below).
4. **Icon ligatures read aloud.**
   - *What:* Material Icons are ligatures, so screen readers announced "visibility View", "chevron_left", "notifications". Icon-only buttons had no names.
   - *Why:* `accessibility.md › Describe your app's interface… for VoiceOver`.
   - *Fix:* `aria-hidden` on every icon; `aria-label` on every icon-only button.
5. **Status by color alone.**
   - *What:* the slip status was a 12 px colored dot with no label, and its logic let orange override the others.
   - *Why:* `color.md › Inclusive color`.
   - *Fix:* status pills with icon + text + color, plus the signature chain.

**Improvements**
- **High — one color, many meanings.** Blue meant filter, view, primary action, selected tab, "used by you", "Good" condition, and "For Return". *Why:* `color.md › Avoid using the same color to mean different things`. *Fix:* gold is reserved for the single primary action, the selected section and signatures. Green, orange and red are status signals only.
- **High — prominent buttons everywhere.** Two filled header buttons plus a filled "View" on every row. *Why:* `buttons.md › Style`: use the prominent style "for the most likely action in a view". *Fix:* rows open on click (with a chevron), and only the primary action is filled.
- **High — filters were cycling buttons whose label showed the current state, not the choice.** *Why:* `segmented-controls.md › Best practices`. *Fix:* segmented controls built from native radios, so arrow keys and labels work.
- **Medium — motion.** Infinite pulses, a shimmer on hover, hover-scale, and filter changes that remounted the whole view (losing keyboard focus); no reduced-motion handling. *Why:* `accessibility.md › Be cautious with fast-moving and blinking animations`. *Fix:* all removed; `prefers-reduced-motion` honoured.
- **Medium — toasts disappeared after 7 s, errors included.** *Why:* `accessibility.md › Minimize use of time-boxed interface elements`. *Fix:* errors stay until dismissed; confirmations leave after 5 s; `role="alert"` / `role="status"`.
- **Medium — Decline was irreversible with no warning.** *Why:* `feedback.md › Warn people when they initiate a task that can cause data loss…`. *Fix:* inline confirmation ("Keep Slip" / "Decline Slip").
- **Medium — writing.**
  - The Slips search said "Search slips by name…" but only accepts digits (`search-fields.md › Use placeholder text…`).
  - Labels mixed "gear(s)", "Unuse", "Slipped by", "Login with @carsu.edu.ph", and "You must login via carsu.edu.ph emails!".
  - The Home page advertised features the app doesn't have.
  - *Fix:* rewritten copy (§6.4).
- **Medium — the notification dropdown opened on keyboard focus** and trapped Tab inside it. *Fix:* it opens on click or Enter, closes on Escape or an outside click, and returns focus.
- **Low — system internals in the toolbar** ("Permission Level: Level 3", a pulsing "Online") and a "Back to Home" button. Removed.

**Craft notes**
- *Point of view (before):* none. It was a generic dark admin template.
- *Point of view (after):* "the gear desk of a student newsroom". GearTRAC's own logo is gold (#E3A72F), and the paper borrower's slip needs three signatures. Those two facts drive the design.
- *Signature element:* the **signature chain** (CM → ME → EIC). It's on every slip card and in the slip sheet, and each step fills gold as it's signed. It carries real information and has a text alternative ("2 of 3", plus a screen-reader summary).
- *Type:* system UI font for everything. Property numbers and slip numbers are set in a monospace font so they read like the tags on the gear itself.

**What works (kept)**
- The data model behind the screens.
- The multi-level approval flow.
- Native `<dialog>` modals.
- Date and month filters.
- CSV export.
- Live notifications over WebSocket.

### 6.3 Design tokens (`src/assets/base.css`)

| Token | Light | Dark | Use | Contrast |
|---|---|---|---|---|
| `--gt-bg` / `--gt-raised` | #F2F2F7 / #FFFFFF | #000000 / #1C1C1E | grouped background / lists, cards, sheets | — |
| `--gt-label` | #1C1C1E | #F5F5F7 | text | 17.0:1 / 15.6:1 |
| `--gt-label-2` | #6C6C70 | #A1A1A6 | secondary text | 5.2:1 (4.7 on bg) / 6.6:1 |
| `--gt-accent` + `--gt-on-accent` | #E3A72F + #1F1600 | #F2B632 + #1F1600 | primary action fill | 8.4:1 / 9.8:1 |
| `--gt-accent-ink` | #8A5A00 | #F2B632 | gold as text/icon, focus ring | 5.9:1 / 9.3:1 |
| `--gt-green` | #1D7A33 | #4CD964 | available, approved, returned | 5.4:1 / 9.3:1 |
| `--gt-orange` | #A14A00 | #FFA94D | needs attention: awaiting signatures, return requested, due soon, bad condition | 6.0:1 / 8.9:1 |
| `--gt-red` | #C0262D | #FF6B62 | broken, declined, overdue | 5.9:1 / 6.1:1 |

Other rules:
- **Increase Contrast** (`prefers-contrast: more`): darker secondary text, opaque separators, field borders.
- **Reduce Transparency:** the glass becomes opaque.
- **Glass** is used only on the functional layer: the sidebar, the phone top bar and tab bar, and the site header (`liquid-glass.md › The two layers`).
- **Type scale** in rem, so it follows the browser's text-size setting: 32 / 22 / 17 / 16 / 15 / 14 / 13 / 12 px.
- **Touch targets:** 44 × 44 px on touch screens.

### 6.4 What changed, file by file (frontend only; backend untouched)

| File | Change |
|---|---|
| `src/assets/base.css` | Rewritten: design tokens (above). Old Vue-template palette removed |
| `src/assets/main.css` | Rewritten: Tailwind v4 + daisyUI with two custom themes mapped to the tokens (was `themes: all`); tokens exposed as utilities (`text-gt-label`, `bg-gt-raised`…); reduced-motion rule; visible focus ring. shadcn variables and v3 `@tailwind` directives removed |
| `src/assets/theme.css` | Rewritten: component classes: buttons, segmented control, search and fields, inset lists, status pills, signature chain, glass, sidebar, tab bar, sheets, toasts, empty states |
| `src/lib/ui.js` | **New.** Presentation helpers: `errorMessage()`, date formatting, `slipState()`, `signatureSteps()`, `nextSigner()`, `dueLabel()`, `actionMeta()`, `roleName()` |
| `src/components/SignatureChain.vue` | **New.** The signature element: compact (cards) and full (sheet) variants |
| `src/components/NotificationButton.vue` | Redesigned panel; unread count in the badge; inline expand instead of a modal; opens on click, Escape closes; **connects the WebSocket after auth loads (fixes B3)** |
| `src/components/Notify.vue` | Toasts: errors persist, confirmations auto-dismiss, `aria-live`; no longer mutates its prop directly |
| `src/components/Pagination.vue` | "Previous · Page 1 of 3 · Next" under the list |
| `src/views/DashboardView.vue` | Glass sidebar (collapsible) at ≥ 768 px; top bar + bottom tab bar on phones; account row; removed permission-level/"Online" stats and the unused appearance toggle |
| `src/views/GearsView.vue` | Inset list with item / condition / status columns (stacked on phones); segmented filters; selection bar (inline on desktop, above the tab bar on phones); gear sheet; borrow sheet with a segmented condition picker that **sends lowercase values (fixes B4 in the UI)**; Submit stays disabled until the condition and date are set; the sheet closes on success |
| `src/views/SlipsView.vue` | Slip cards with status pill, item summary, due date (orange when soon, red when overdue) and signature chain; "Active / To Sign / Archived" segmented control; slip sheet with signatures, items and details; **"Sign as …" shown only to the next signer in the chain**; Decline confirmation; condition-at-return picker |
| `src/views/LogsView.vue` | Entries grouped by day ("Today", "Yesterday"…) and written as sentences ("Andrea Dela Cruz signed the slip for …"); action filter as a native select; Clear Filters; CSV export escapes quotes and formulas (**fixes B19**) |
| `src/views/HomeView.vue` | Honest hero copy, an example slip showing the signature chain, three real features; guest state explains how to get a role |
| `src/views/LoginView.vue` | "Sign In to GearTRAC" / "Continue with Google"; account card with role; Sign Out |
| `src/App.vue` | Glass header with mark, Dashboard link, bell, Sign In / Account; the non-working mobile menu button removed |
| `src/router/index.js` | `/signup` redirects to `/login` (sign-up happens through Google) |
| `src/main.js` | Self-hosted rounded icons; removed `app.use(router, GAuth)` (**fixes B16**) and the unused `cally` import |
| `index.html` | `lang="en"`, the real favicon, `color-scheme` / `theme-color`, no Google Fonts request, no hard-coded `dark` class (**fixes B18**) |
| `package.json` / `package-lock.json` | + `material-icons` (self-hosted Material Icons Round; replaces the Google Fonts link) |

Script logic in each view was kept. The edits were applied as exact, checked replacements: imports, the filter watchers no longer remount the view (which used to drop keyboard focus), the popover handlers were replaced by `v-model` radios, error toasts use `errorMessage()`, and the helpers listed above were added. `auth.js`, `api.js` and the whole backend are unchanged.

### 6.5 Verification

- `vite build` passes, both in the cloud copy and in a scratch copy of this folder on this PC. Bundle: CSS 150 → 84 KB, JS 238 → 204 KB.
- ESLint, outside the unused `components/ui`: 25 → 10 errors. All 10 are in files not touched (`auth.js`, `Authenticate.vue`) or are the multi-word-name rule on existing component names.
- Screenshots were taken with a mocked API: light and dark, 1440 px and 390 px, every view and sheet, keyboard focus, Increase Contrast.

### 6.6 To run it

```bash
cd geartrac_frontend
npm install      # pulls the new material-icons package
npm run dev
```

### 6.7 To undo

Copy the files from `log/backup_2026-11-28_before-apple-design/geartrac_frontend/` back over `geartrac_frontend/`. Then delete the two new files, `src/lib/ui.js` and `src/components/SignatureChain.vue`, and run `npm install`.

### 6.8 Not done (next steps)

- The backend still accepts any condition string and any slip action from any role (S4, B4 server side). The UI now hides wrong actions, but only the backend can enforce them.
- Unused files are still in the project: `components/ui/*`, `lib/utils.js`, `composables/useTheme.js`, `SignupView.vue`, `Authenticate.vue`, and the `vue-google-oauth2`, `cally`, `reka-ui`, `lucide-vue-next` and `webpack` dependencies (P4). Deleting them needs your go-ahead.
- `ws://localhost:8000` and `http://localhost:8000` are still hard-coded (Q7).

## 7. Change log

Add a line here every time something in the codebase changes.

| Date | Who | Change | Findings addressed |
|---|---|---|---|
| 2026-11-28 | Claude | Initial full review. Created `log/Logs.MD`. **No source files modified** (only Python `__pycache__/` folders were generated by the syntax check). | — |
| 2026-11-28 | Claude | Installed the apple-design skill in `.claude/skills/apple-design/`. Design review and frontend redesign (§6): 18 files changed, 2 added, originals backed up in `log/backup_2026-11-28_before-apple-design/`. Backend untouched. | B3, B4 (UI), B5 (UI), B16, B18, B19; part of P4, Q8, Q9 |
| 2026-11-28 | Claude | Wrote `log/Redesign-Plan.MD`: full redesign plan (new layout and navigation, logo and brand kit, performance budgets, backend support, roadmap). Plan only, no code changed. | — |
| 2026-11-28 | Claude | Logo concept sketches A/B/C in `brand/concepts/` (SVGs in gold and one-color versions + comparison board). Decision recorded: Desk is the first screen. No app code changed. | — |
