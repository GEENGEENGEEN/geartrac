# GearTRAC

Gear tracking and borrower’s slips for **The Gold Panicles**, the student publication of Caraga State University.

GearTRAC replaces the paper borrower’s slip. Staff can see what is on the shelf, check gear out for the day, or file a slip that collects three signatures: Circulations Manager, Managing Editor, then Editor-in-Chief. Due-date reminders go to the borrower and the Circulations Manager. Every use, slip, and return is logged and can be exported.

A first-time Google sign-in creates a **guest** account. An administrator then assigns a section and designation in Django admin before that person can borrow gear.

GROUP MEMBERS:

<div>Jules Leo Reserva - Lead Developer</div>
<div>Geen Caille Malagueña - System Testing and Maintenance</div>
<div>Christoper Isiderio - UI/UX & HCI</div>
<div>John Carlo Tecson - Systems Analysis</div>
<div>Benjamin Pariñas - Documentation</div>

---

## Contents

- [Features](#features)
- [Tech stack](#tech-stack)
- [Repository layout](#repository-layout)
- [Prerequisites](#prerequisites)
- [Quick start](#quick-start)
- [Configuration](#configuration)
- [Demo sign-in](#demo-sign-in)
- [Google sign-in](#google-sign-in)
- [Running the services](#running-the-services)
- [Roles and permissions](#roles-and-permissions)
- [How borrowing works](#how-borrowing-works)
- [Frontend routes](#frontend-routes)
- [API](#api)
- [Data model](#data-model)
- [Background jobs](#background-jobs)
- [Tests](#tests)
- [Brand](#brand)
- [Troubleshooting](#troubleshooting)

---

## Features

- **Live availability.** See what is free, in use, or out on a slip, and who has it.
- **Same-day use.** Mark gear as in use and release it later, without a slip.
- **Borrower’s slips.** File a slip with purpose, condition, and expected return date. Gear is marked borrowed as soon as the slip is created.
- **Three signatures.** The Circulations Manager, Managing Editor, and Editor-in-Chief approve in turn. Editorial staff and above can decline a slip.
- **Returns.** The borrower requests a return; the Circulations Manager confirms it and records the condition afterward.
- **Audit log.** Editorial, managerial, and executive users can filter the log and export it as CSV.
- **Notifications.** In-app bell with live updates over WebSocket. Celery sends due-date reminders and overdue alerts.
- **Search.** Gear, log, and slip search uses PostgreSQL trigram similarity (`pg_trgm`).
- **Light and dark theme.** The UI follows the system color scheme and can be switched in the app.

---

## Tech stack

| Layer | Stack |
|---|---|
| Backend | Django 5.2, Django REST Framework, dj-rest-auth + django-allauth (Google), DRF token in an httpOnly `access_token` cookie |
| Real-time | Django Channels + Daphne, WebSocket at `/ws/notifications/` |
| Background jobs | Celery 5 + Redis, django-celery-beat (database scheduler) |
| Database | PostgreSQL when `DB_NAME` is set in `.env`; otherwise a local SQLite file |
| Frontend | Vue 3, Vite 6, Vue Router 4, Axios, Tailwind CSS v4, daisyUI 5 |
| Auth UI | Google Identity Services (`vue3-google-login`), plus demo email sign-in for local development |

Default local URLs:

| Service | URL |
|---|---|
| Frontend (Vite) | http://localhost:5173 |
| Backend (Django / Daphne) | http://localhost:8000 |
| Django admin | http://localhost:8000/admin/ |
| Notifications WebSocket | `ws://localhost:8000/ws/notifications/` |

The frontend Axios clients and the notification socket are hardcoded to `localhost:8000`.

---

## Repository layout

```
geartrac/
├── README.md                 ← this file
├── START.txt                 # commands to start each process by hand
├── START.sh                  # tmux launcher (Linux / WSL)
├── requirements.txt          # pinned Python dependencies
├── .gitignore
│
├── brand/                    # logo kit, colors, and usage rules
│
├── geartrac_backend/         # Django project
│   ├── manage.py
│   ├── requirements.txt      # unpinned backend deps (prefer the root file)
│   ├── geartrac_site/        # settings, URLs, ASGI/WSGI, Celery
│   ├── geartrac_auth/        # login, logout, roles (Position)
│   └── geartrac_app/         # gear, slips, logs, notifications
│       └── management/commands/seed_demo.py
│
├── geartrac_frontend/        # Vue 3 SPA
│   ├── src/views/            # Home, Login, Dashboard, Gears, Slips, Logs
│   ├── src/auth.js           # cookie auth + Google / demo sign-in
│   └── src/api.js            # Axios client for /api/
│
└── log/                      # review notes and UI backups
```

---

## Prerequisites

Install these before the first run:

- **Python 3.10 or 3.11** (the project has been run on both)
- **Node.js 20+** and npm
- **Git**

Optional, depending on how you want to run it:

| Need | Why |
|---|---|
| **PostgreSQL** | Full search. Create the database and enable `pg_trgm` (`CREATE EXTENSION IF NOT EXISTS pg_trgm;`). |
| **Redis** on `localhost:6379` | Celery broker for return reminders and database backups. |
| **Google Cloud OAuth client** | Real `@carsu.edu.ph` Google sign-in. Demo sign-in works without it. |

SQLite is enough to browse the UI, seed demo data, and walk through slips. Fuzzy search on gear names, usernames, and slip IDs needs PostgreSQL.

---

## Quick start

These steps use SQLite and demo sign-in, which is the fastest way to open the app locally.

### 1. Clone and enter the repo

```bash
git clone https://github.com/GEENGEENGEEN/geartrac.git
cd geartrac
```

### 2. Create a Python virtual environment and install backend packages

**Windows (PowerShell)**

```powershell
python -m venv pyvenv
.\pyvenv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Linux / macOS / WSL**

```bash
python3 -m venv pyvenv
source pyvenv/bin/activate
pip install -r requirements.txt
```

`START.sh` expects the environment to live at `pyvenv/` in the repo root.

### 3. Create the database tables

The backend apps do not ship `migrations/` folders yet. Generate them once, then apply:

```bash
cd geartrac_backend
python manage.py makemigrations geartrac_auth geartrac_app
python manage.py migrate
python manage.py createsuperuser
```

Use a `@carsu.edu.ph` email for the superuser if you also want that account to sign in through the app. After creating it, open Django admin and set that user’s **Position** (section and designation). New users start as guests.

### 4. Seed demo inventory (optional)

```bash
python manage.py seed_demo
```

This command is safe to re-run. It loads sample TGP gear (`TGP-*` property numbers), borrowers, slips in several states, and matching log rows. It also creates the Circulations Manager demo account used by demo sign-in.

### 5. Install frontend packages

From the repo root:

```bash
cd geartrac_frontend
npm install
```

### 6. Start the app

Open two terminals.

**Backend**

```bash
cd geartrac_backend
python manage.py runserver
```

**Frontend**

```bash
cd geartrac_frontend
npm run dev
```

Then open http://localhost:5173, go to **Sign In**, and use a [demo account](#demo-sign-in).

For return reminders, also start Redis, a Celery worker, and Celery beat. See [Running the services](#running-the-services).

---

## Configuration

### Database (`.env` in the repo root)

`geartrac_backend/geartrac_site/settings.py` loads `../.env` (the repo root). If `DB_NAME` is missing, Django uses `geartrac_backend/db.sqlite3`.

Create `.env` when you want PostgreSQL:

```env
DB_NAME=geartrac
DB_USER=postgres
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=5432
```

`.env` is gitignored. After switching databases, run `migrate` again.

### Demo login flag

Demo sign-in is on while `DEBUG` is `True`. To turn it off:

```env
DEMO_LOGIN_ENABLED=false
```

### Frontend environment

Google sign-in reads the client ID from Vite:

```env
# geartrac_frontend/.env
VITE_GOOGLE_CLIENT_ID=your-google-oauth-client-id.apps.googleusercontent.com
```

To keep demo sign-in in a production build:

```env
VITE_DEMO_LOGIN=true
```

In `npm run dev`, demo sign-in is already enabled.

### Django settings worth knowing

| Setting | Current local value | Notes |
|---|---|---|
| `DEBUG` | `True` | Turn off before any public deploy. |
| `ALLOWED_HOSTS` | `[]` | Fine for localhost with `DEBUG`. |
| `TIME_ZONE` | `UTC` | Log and slip date filters use `Asia/Manila`. |
| `SITE_ID` | `2` | Must match the Site row used by django-allauth. |
| Channel layer | in-memory | Live notifications work in a single process. Celery reminders need a shared layer (for example Redis) to reach the browser. |
| CORS | all origins while `DEBUG` | Credentials are allowed so the auth cookie is sent. |

Change `SECRET_KEY` before deploying.

---

## Demo sign-in

This school-project path signs in with email only. The backend accepts **only** the addresses listed in `DEMO_LOGIN_ACCOUNTS`:

| Email | Role after sign-in |
|---|---|
| `geencaille.malaguena@carsu.edu.ph` | Circulations Manager (managerial) |
| `maria.santos@carsu.edu.ph` | Photojournalist (staff) |

On the sign-in page, **Continue with Google** opens the email form while demo login is enabled. Enter one of the emails above. The backend creates or updates that user, assigns the demo role, and sets the `access_token` cookie.

`seed_demo` also creates other `@carsu.edu.ph` borrowers (`juan.delacruz`, `ana.reyes`, and others). Those accounts appear on slips and in the log. They are not on the demo-login allow list.

Turn demo login off with `DEMO_LOGIN_ENABLED=false` when you no longer need it.

---

## Google sign-in

Production sign-in is Google OAuth, limited to `@carsu.edu.ph`.

1. In [Google Cloud Console](https://console.cloud.google.com/), create an OAuth 2.0 **Web** client.
2. Add authorized JavaScript origins, for local work: `http://localhost:5173`.
3. Put the client ID in `geartrac_frontend/.env` as `VITE_GOOGLE_CLIENT_ID`.
4. In Django admin (`/admin/`), add a **Social Application**:
   - Provider: Google
   - Client id and secret from Google Cloud
   - Sites: the Site whose id matches `SITE_ID` (currently `2`)
5. Restart the frontend so Vite picks up the env file.

Flow:

1. The sign-in page starts the Google code client.
2. The frontend POSTs `{ "code": "..." }` to `/auth/google/`.
3. dj-rest-auth exchanges the code with Google.
4. Django sets an httpOnly `access_token` cookie.
5. Later API calls send that cookie. `CookieTokenAuthentication` reads it.

A `post_save` signal on `User` rejects emails that do not end with `@carsu.edu.ph` and creates a **guest** `Position` for everyone else. Promote the user in admin:

1. Open **Positions**.
2. Set **section** (`staff`, `editorial`, `managerial`, or `executive`).
3. Set **designation** (for example `photojournalist` or `circulations_manager`).
4. Save. `permission_level` is derived from the section.

Guests can sign in and see the home page. They cannot open the dashboard or call the gear API until their permission level is at least 1.

---

## Running the services

### By hand

Use a separate terminal for each process. Activate `pyvenv` before the Python commands.

```bash
# API + WebSockets
cd geartrac_backend
python manage.py runserver

# Vue dev server
cd geartrac_frontend
npm run dev

# Background jobs (Redis must already be running)
cd geartrac_backend
celery -A geartrac_site worker --loglevel=info -E
celery -A geartrac_site beat -l INFO --scheduler django_celery_beat.schedulers:DatabaseScheduler
```

The same commands are listed in `START.txt`.

### Linux / WSL with tmux

```bash
bash START.sh
tmux attach -t geartrac
```

`START.sh` opens four windows: Backend, Frontend, Celery worker, and Celery beat.

### Production build of the frontend

```bash
cd geartrac_frontend
npm run build
npm run preview
```

`npm run lint` runs ESLint. `npm run format` runs Prettier on `src/`.

---

## Roles and permissions

Each user has one `Position`: a **section** and a **designation**. Saving a position sets `permission_level` from the section.

| Section | Level | Typical access |
|---|---|---|
| Guest | 0 | Signed in, waiting for a role. No dashboard. |
| Staff | 1 | Gear list, own slips, use / borrow / return. |
| Editorial | 2 | Staff access, plus the audit log. Senior roles see their team’s slips. Decline slips. |
| Managerial | 3 | All slips. Circulations Manager and Managing Editor sign slips. |
| Executive | 3 | All slips. Editor-in-Chief gives the last signature. |

### Who sees which slips

| Role | Visible slips |
|---|---|
| Staff | Their own slips |
| Senior Videojournalist | Videojournalist and senior videojournalist slips |
| Senior Photojournalist | Photojournalist and senior photojournalist slips |
| Graphics Design Director | Layout artist and graphics design director slips |
| Senior Illustrator | Illustrator and senior illustrator slips |
| Managerial / executive | All slips, plus an approvals queue for their designation |

### Who can do what

| Action | Who |
|---|---|
| Use, unuse, borrow gear | Permission level ≥ 1 |
| Update gear condition | Circulations Manager, Managing Editor, Editor-in-Chief |
| Sign a slip | The matching designation, in order |
| Decline a slip | Permission level ≥ 2 |
| Request a return | The borrower on that slip |
| Confirm a return | Circulations Manager (records `condition_after`) |
| View / export logs | Editorial, managerial, executive (`log_access`) |
| Add or edit gear records | Django admin |

Gear conditions: `great`, `good`, `bad`, `broken`. Broken gear cannot be used or borrowed.

---

## How borrowing works

There are two ways to take gear.

**Use (same day, no slip)**
Staff select available items and mark them in use. The items stay unavailable until someone marks them unused. Both actions are written to the log.

**Borrow (slip)**

1. A staff member selects available gear, sets the expected return date, condition, and purpose, then files a slip. The slip gets a `custom_id` such as `2026-001`. Gear is marked borrowed immediately. The Circulations Manager is notified.
2. The Circulations Manager accepts. The Managing Editor and the borrower are notified.
3. The Managing Editor accepts. The Editor-in-Chief and the borrower are notified.
4. The Editor-in-Chief accepts. The borrower is notified. The slip is fully signed.
5. At any point, an editorial-level user or higher can decline. The slip becomes inactive and the gear is released.
6. The borrower requests a return. The slip is marked for return, the gear is released, and the Circulations Manager is notified.
7. The Circulations Manager confirms the return and records the condition afterward. The slip is archived as returned.

Returned and declined slips appear in the archive. Active slips stay on the open list. Managerial and executive users also have an approvals queue for slips waiting on their signature, and the Circulations Manager sees returns waiting for confirmation.

---

## Frontend routes

| Path | Screen | Guard |
|---|---|---|
| `/` | Landing page | Public |
| `/login` | Sign in, account, sign out | Public |
| `/signup` | Redirects to `/login` | — |
| `/dashboard` | Sidebar (or mobile tabs) with Gears, Slips, and Logs | Signed in, not a guest |
| `/gears` | Gear list on its own | Signed in |
| `/slips` | Slips list on its own | Signed in |
| `/logs` | Audit log on its own | Signed in |

The dashboard is the main workspace. The Logs tab appears when `permission_level` is 2 or higher.

---

## API

Authenticated routes expect the `access_token` cookie (`withCredentials: true` on the frontend). Gear, slip, log, and notification APIs also require permission level ≥ 1.

### Auth — `/auth/`

| Method | Path | Auth | Purpose |
|---|---|---|---|
| GET | `/auth/csrf/` | Public | Sets the CSRF cookie |
| POST | `/auth/google/` | Public | Body: `{ "code": "..." }`. Google sign-in |
| POST | `/auth/demo-login/` | Public | Body: `{ "email": "..." }`. Demo sign-in. `404` when demo login is off |
| POST | `/auth/logout/` | Signed in | Deletes the token and cookie |
| GET | `/auth/validate/` | Signed in | `200` if permission level ≥ 1, otherwise `403` |
| GET | `/auth/guest/` | Signed in | `200` if the user is a guest |
| GET | `/auth/details/` | Signed in | Username, email, names, section, designation |
| GET | `/auth/permission/` | Signed in | `{ "level": 0–3 }` |

### Gear — `/api/gear/`

| Method | Query / body | Purpose |
|---|---|---|
| GET | `page`, `search`, `available`, `request_user_owner` | Paginated gear list (5 per page) |
| POST | `action=use` or `borrow`, `gear_id[]`. Borrow also needs `expected_return_date`, `condition_before`, `purpose` | Mark in use, or create a slip |
| PUT | `action=unuse`, `gear_id[]` | Release gear that was in use |
| PUT | `action=update_condition`, `gear_id`, `condition` | Change condition (CM / ME / EIC) |

### Slips — `/api/slip/`

| Method | Query / body | Purpose |
|---|---|---|
| GET | `archived`, `active`, `approvals`, `search`, `date`, `month`, `year` | Slips visible to the caller (6 per page) |
| PUT | `action=accept`, `slip_id` (`custom_id`) | Add the caller’s signature |
| PUT | `action=declined`, `slip_id` | Decline and release gear |
| PUT | `action=for_return`, `slip_id` | Borrower requests a return |
| PUT | `action=confirm_return`, `slip_id`, `condition_after` | Confirm return |

### Logs — `/api/log/`

| Method | Query | Purpose |
|---|---|---|
| GET | `search`, `action`, `date`, `month`, `year`, `page` | Paginated log (5 per page) |
| GET | `no_pagination=true` plus the same filters | Full result set for CSV export |

Log actions: `use`, `unuse`, `borrow`, `slip_confirmed`, `for_return`, `confirm_return`, `declined`.

### Notifications — `/api/notification/`

| Method | Body | Purpose |
|---|---|---|
| POST | `action=mark_as_read`, `notification_id` | Mark one notification read |
| POST | `action=mark_all_as_read` | Mark all of the caller’s notifications read |
| POST | `action=delete_notification`, `notification_id` | Delete a notification |

### WebSocket — `/ws/notifications/`

The browser connects with the auth cookie. On connect, the server sends the latest 20 notifications. After that, each new `CustomNotification` is pushed to the group `user_<id>`.

---

## Data model

| Model | Role |
|---|---|
| `User` | Django user. Email login. Domain check on create. |
| `Position` | One-to-one with `User`. Section, designation, derived permission level. |
| `Gear` | Inventory item: name, description, unique property number, condition, owner, `used_by`, `borrowed_by`. |
| `Slip` | Borrow request: `custom_id`, borrower, gear (many-to-many), dates, purpose, conditions, workflow flags, three signature booleans. |
| `Log` | Audit row: user, gear, optional slip, action, timestamp. |
| `CustomNotification` | In-app message for one recipient, with a read flag. |

While a slip is active, saving it marks its gear as borrowed by the slip’s author. When the slip is inactive or deleted, that gear is released.

---

## Background jobs

Celery tasks live in `geartrac_backend/geartrac_app/tasks.py`. The beat schedule is stored in the database (`django_celery_beat`).

| Task | What it does |
|---|---|
| `notify_upcoming_returns` | For active slips, notifies the borrower and the Circulations Manager at 24 h, 12 h, 6 h, and 1 h before the due time, then sends an overdue alert. |
| `backup_database` | Writes a timestamped dump into `geartrac_backend/backups/`. Uses a file copy on SQLite and `pg_dump` on PostgreSQL. |

Add periodic tasks in Django admin under **Periodic tasks** after migrate. Redis must be running at `redis://localhost:6379/0`.

The day-to-day UI (sign-in, gear, slips, logs) runs without Celery. Reminders and scheduled backups need the worker, beat, and Redis.

---

## Tests

Backend tests live in `geartrac_backend/geartrac_app/tests.py` and cover models, the gear/slip/notification APIs, auth, the Celery reminder task, and WebSockets.

```bash
cd geartrac_backend
python manage.py test
```

SQLite is enough for the test suite. Search tests that depend on trigram similarity need PostgreSQL.

Auth-specific tests in `geartrac_auth/tests.py` are currently empty.

---

## Brand

The mark is a gear whose ring opens into a **G**, in gold (`#E3A72F`). Files and usage rules are in [`brand/README.md`](brand/README.md). In the Vue app the mark is `src/components/BrandMark.vue`.

Web icons (favicon, Apple touch icon, Android icons, Open Graph image) live in `geartrac_frontend/public/`.

---

## Troubleshooting

**The frontend says it cannot reach `localhost:8000`.**
Start the Django server first. Confirm http://localhost:8000/admin/ loads.

**Demo sign-in returns 403.**
Only the two emails in [Demo sign-in](#demo-sign-in) are accepted. Check spelling, including `@carsu.edu.ph`.

**Demo sign-in returns 404.**
`DEMO_LOGIN_ENABLED` is off. With `DEBUG = True` it defaults to on.

**Google sign-in does nothing, or the popup fails.**
Set `VITE_GOOGLE_CLIENT_ID`, restart Vite, and add the Social Application in Django admin. Confirm the Google client allows `http://localhost:5173`.

**Sign-in works, but the dashboard redirects home.**
The account is still a guest. In Django admin, set the user’s Position section to `staff` or higher.

**`no such table` or missing-relation errors.**
Run `makemigrations` for `geartrac_auth` and `geartrac_app`, then `migrate`. Also migrate `django_celery_beat` if you use beat (`python manage.py migrate` covers installed apps).

**Search errors, or search returns nothing useful.**
Trigram search needs PostgreSQL and the `pg_trgm` extension. On SQLite, leave the search box empty and use the filters.

**Notifications never update live.**
The bell opens `ws://localhost:8000/ws/notifications/`. The backend must be running, and you must be signed in so the cookie is sent. Reminders created by Celery also need a channel layer that both Django and Celery can share.

**Celery cannot connect.**
Start Redis on port 6379. On Windows, run Redis in WSL or Docker if you do not have a native install.

**`createsuperuser` rejects the email.**
New users must use `@carsu.edu.ph`, unless the address is on the demo allow list and demo login is enabled.

**Port 5173 or 8000 is already in use.**
Stop the other process, or start Vite / Django on another port. If you change the backend port, update the hardcoded URLs in `geartrac_frontend/src/api.js`, `auth.js`, and `NotificationButton.vue`.

---

## License

No license file is included in this repository. Treat the code as unpublished coursework unless the authors say otherwise.
