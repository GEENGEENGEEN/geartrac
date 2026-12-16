# GearTRAC — Full Redesign Plan (layout, brand, performance)

| | |
|---|---|
| **Date** | 2026-11-28 |
| **Status** | Proposal. Decided so far: Desk is the first screen (2026-11-28). Logo concepts sketched in `brand/concepts/`; direction still to pick |
| **Builds on** | `Logs.MD` §3 (code review) and §6 (first design pass) |
| **Scope** | Information architecture and layout, logo and brand kit, every screen, frontend and API performance |

---

## 1. Goal in one sentence

Turn GearTRAC from "an admin panel with three tabs" into **the gear desk of The Gold Panicles**.
Each person opens it and immediately sees the three things that matter to them:
- **What can I take right now?**
- **What do I have, and when is it due?**
- **What needs my signature?**

Everything in this plan serves those three questions, or it gets cut.

## 2. Where we are now (baseline, measured 2026-11-28)

| Area | Today | Problem |
|---|---|---|
| Navigation | `/dashboard` swaps three views with in-memory tabs; `/gears`, `/slips`, `/logs` also exist as separate pages | No real URLs per screen: the back button leaves the app, a notification can't link to a slip, refresh resets the tab. Two copies of every screen |
| First screen after sign-in | The Gear list | Nobody's first question is "show me all gear, 5 at a time". Approvers have to dig for "To Sign"; borrowers have to dig for their due dates |
| Lists | 5 gear / 6 slips / 5 logs per page | Constant paging. Items selected for borrowing are lost when you change page |
| Details | Opened in modal sheets | Can't be linked, bookmarked or opened in a new tab. No per-gear history |
| Logo | `geartrac_logo.png`, 49 KB raster, gold gear-"G" with a tiny "TRAC" | Blurry when scaled; "TRAC" unreadable under 64 px; no SVG, no dark-background or one-color version, no app icon / favicon set; wordmark spelled differently in places ("G·TRAC" vs "GearTRAC") |
| Icons | Material Icons font, **174 KB** woff2 for ~35 icons | Largest single download; icon names flash as text until the font loads |
| JavaScript | One bundle, **205 KB (72 KB gzip)**, no lazy loading | The Home page downloads the whole app |
| CSS | 81 KB (15 KB gzip); daisyUI is now used only for dialogs | Two style systems for one app |
| Requests on load | 4–5 auth calls in a row (`guest`, `validate`, `guest`, `details`, `permission`) before any data | Slow first screen on campus Wi-Fi or mobile data |
| Backend lists | N+1 queries (Logs.MD P1), small fixed page sizes | Gets slower as the inventory grows |
| Roles | Promoted only through Django admin | New members wait for someone who knows `/admin` |

## 3. Design principles for the redesign

1. **Role-first.** The first screen is different for a staff borrower, an editor and the Circulations Manager, because their jobs differ.
2. **Every screen has a URL.** Back, refresh, share and deep links from notifications all work.
3. **List + detail side by side on wide screens; push to a full page on phones** (the Mail / Finder pattern).
4. **One primary action per screen, in gold.** Everything else is quiet. (This continues the token system from Logs.MD §6.3.)
5. **The slip is the hero object.** The signature chain stays the signature element, now with its own page and a printable version.
6. **Ship less.** No icon fonts, no unused libraries, lazy-loaded screens, one auth call.
7. **Accessible by default.** It keeps everything from the first pass: contrast ≥ 4.5:1, 44 px targets, keyboard access, reduced motion and contrast settings, light and dark.

## 4. New information architecture

### 4.1 Sitemap

```
Public
  /                 Landing (what GearTRAC is, sign in)
  /sign-in          Google sign-in (CARSU only)

Signed in (app shell)
  /desk             ★ new — personal "today" screen (default after sign-in)
  /gear             Catalog: search, filter by category / status
  /gear/:id         Gear page: status, condition, holder, full history
  /bag              ★ new — "Borrow bag": items picked for a slip, survives paging
  /slips            Slips: Mine · To Sign · Active · Archived
  /slips/:id        Slip page: signature chain, items, timeline, actions, print
  /activity         Activity log (editorial and up), CSV export
  /members          ★ new — members and roles (CM / ME / EIC only)
  /account          Profile, sign out
```

All the old paths keep working as redirects:
- `/dashboard` → `/desk`
- `/gears` → `/gear`
- `/logs` → `/activity`
- `/login` → `/sign-in`
- `/signup` → `/sign-in`

### 4.2 What each role sees on Desk

| Section on Desk | Staff | Editorial head | CM | ME / EIC |
|---|---|---|---|---|
| **Needs your signature** (oldest first, sign in one tap from the card) | — | — | ✓ | ✓ |
| **Returns to inspect** (return requested, pick the condition, confirm) | — | — | ✓ | — |
| **You have** (items in use or borrowed, due dates, "Request Return") | ✓ | ✓ | ✓ | ✓ |
| **Your slips in progress** (signature chain) | ✓ | ✓ | ✓ | ✓ |
| **Overdue and due today** (everyone's) | — | team only | ✓ | ✓ |
| **Available now** (shortcut chips by category, "Borrow…" button) | ✓ | ✓ | ✓ | ✓ |
| **Guests:** a single card, "Ask the Circulations Manager to give you a role", with their email to share | | | | |

### 4.3 The new borrow flow ("Borrow bag")

```
Gear list ──[+ Add to bag]──► Bag (badge count in nav, kept in localStorage)
                                │
                                ▼
                     /bag: review items · return date · condition (per item) · purpose
                                │
                     [Submit Slip] ──► /slips/:id (signature chain starts: CM next)
```

- The selection survives paging, searching and reloading. (Today it's lost when you change page.)
- Condition is recorded **per item**, not one condition for the whole slip. This needs a backend change; see §7.
- "Use" (borrowing gear inside the office without a slip) becomes a single button on the gear page and in the gear row menu, separate from the bag.

## 5. Layout system

### 5.1 Breakpoints and shell

| Width | Shell | Detail screens |
|---|---|---|
| ≥ 1280 px | Sidebar (232 px) + list + **inspector pane** (420 px) | The detail opens in the inspector; the URL still changes (`/gear/12`) |
| 768–1279 px | Collapsible sidebar (icons only by default) + content | Detail is a full page with a back button |
| < 768 px | Top bar + **bottom tab bar**: Desk · Gear · Slips · More | Full page; actions in a bottom bar within thumb reach |

Content width is capped at 1120 px (text lines ≤ 75 characters). The spacing scale is 4 / 8 / 12 / 16 / 24 / 32 / 48.

### 5.2 Wireframes

**Desk, desktop (CM signed in)**
```
┌──────────────┬──────────────────────────────────────────────────────────────┐
│ ◆ GearTRAC   │  Good morning, Andrea                         🔍  🔔 2   (AD) │
│              │                                                               │
│ ▣ Desk       │  NEEDS YOUR SIGNATURE (2)                                     │
│ ▤ Gear       │  ┌─────────────────────────┐ ┌─────────────────────────┐      │
│ ▥ Slips    2 │  │ No. 2026-149  Bea V.    │ │ No. 2026-151  Joshua T. │      │
│ ↺ Activity   │  │ Zoom H5 · due Sat       │ │ DJI Mini 4 · due Tue    │      │
│ ☺ Members    │  │ ●──○──○   [Decline] [Sign]│ │ ●──○──○   [Decline] [Sign]│    │
│              │  └─────────────────────────┘ └─────────────────────────┘      │
│ 👜 Bag    3  │  RETURNS TO INSPECT (1)              OVERDUE & DUE TODAY (2)  │
│              │  ┌───────────────────────────┐       ┌──────────────────────┐ │
│              │  │ No. 2026-145 · Carlo R.   │       │ ⚠ Godox SL60W  Carlo │ │
│              │  │ Godox SL60W +2  [Inspect…]│       │ ◷ Zoom H5      Bea   │ │
│              │  └───────────────────────────┘       └──────────────────────┘ │
│              │  YOU HAVE                                                     │
│              │  Rode VideoMic Pro+ · in use since 9:12 AM        [Stop Using]│
│ (AD) Andrea  │                                                               │
│ Circ. Mgr.   │  AVAILABLE NOW   [Cameras 4] [Lenses 6] [Audio 3] [Lights 2]  │
└──────────────┴──────────────────────────────────────────────────────────────┘
```

**Gear, wide screen with inspector**
```
┌──────────┬────────────────────────────────────┬──────────────────────────────┐
│ sidebar  │ Gear              🔍 Search         │ TGP-CAM-002                  │
│          │ [All][Cameras][Lenses][Audio][…]    │ Sony A7 IV                   │
│          │ [Any status ▾]                      │ ● Borrowed · Miguel Santos   │
│          │ ─────────────────────────────────── │ Due Mon, Nov 30 · Slip 148 › │
│          │ ▸ Canon EOS R6 II   ● Available  [+]│ Condition  Good              │
│          │ ▸ Sony A7 IV        ● Miguel S.     │ ──────────────────────────── │
│          │ ▸ Rode VideoMic+    ● You           │ HISTORY                      │
│          │ ▸ DJI RS 3          ⚠ Bad    [+]   │ Nov 27  Borrowed · Miguel    │
│          │ … 20 per page, "Load more"          │ Nov 20  Returned · Good      │
│          │                                     │ Nov 18  Borrowed · Bea       │
└──────────┴────────────────────────────────────┴──────────────────────────────┘
```

**Phone (390 px)**
```
┌──────────────────────────┐   ┌──────────────────────────┐
│ ◆ GearTRAC        🔔 (AD)│   │ ‹ Slips          ⋯       │
│ Good morning, Bea        │   │ No. 2026-149             │
│ ┌──────────────────────┐ │   │ ● Awaiting signatures    │
│ │ YOU HAVE             │ │   │ ●──○──○  CM next         │
│ │ Zoom H5 · due Sat    │ │   │ Items · Zoom H5          │
│ │      [Request Return]│ │   │ Due Sat, Nov 29, 11:59 PM│
│ └──────────────────────┘ │   │ Timeline …               │
│ YOUR SLIPS               │   │                          │
│ No. 2026-149  ●──○──○    │   │                          │
│ AVAILABLE NOW  [Cameras] │   ├──────────────────────────┤
├──────────────────────────┤   │ [ Print ]  [ Request … ] │
│  ▣Desk ▤Gear ▥Slips ⋯More│   └──────────────────────────┘
└──────────────────────────┘
```

### 5.3 Components to build (one shared kit, replacing daisyUI)

AppShell, Sidebar, TabBar, TopBar, InspectorPane, PageHeader (large title + actions), SearchField, SegmentedControl, FilterChips, ListRow, Card, StatusPill, SignatureChain, Timeline, Sheet (native `<dialog>`), ActionBar (bottom on phones), Toast, EmptyState, Skeleton (loading), Avatar, BagButton.
Each component is documented in one `src/components/kit/README.md` with props and do/don't notes.

## 6. Logo and brand kit

### 6.1 What's wrong with the current logo

- It's a raster PNG (49 KB) with wide empty margins, so it renders soft and small everywhere.
- The "TRAC" inside the mark is about 6 px tall in the nav, which is unreadable. The mark and the wordmark compete.
- There's only one color version: nothing for one-color printing (slips, stickers), dark backgrounds, or the favicon at 16 px.
- There's no app icon, so the app can't be added to a phone's home screen properly.

### 6.2 Three directions (we pick one; see §9)

| | **A. Refined Gear-G** (recommended) | **B. Property Tag** | **C. Panicle** |
|---|---|---|---|
| Idea | Keep the gear-"G" people already know, redrawn as a clean geometric SVG: 8 teeth, even stroke, an open counter that reads as "G" at 16 px. "TRAC" is removed from the mark and lives only in the wordmark | A gear tag (the sticker with the property number) with a gear-tooth notch and the "G" punched out. It's literally what's taped to every camera | A "G" built from a rice-panicle curve with grain-shaped teeth, for The Gold Panicles |
| Strength | Keeps the existing brand; most legible small; quickest to adopt | Very specific to what the app does; works as a physical sticker design too | Strong tie to the publication |
| Risk | Least novel | A tag shape can look like a "price tag" / shopping app | Detail is lost at 16–32 px; needs a simplified small version |

**Wordmark:** "GearTRAC", one word, system font weight 700, "TRAC" not recolored (one color per lockup). There's a horizontal lockup (mark + wordmark) and a stacked lockup for the landing page and print.

### 6.3 Brand kit deliverables (Phase 1)

| Asset | Format | Where it's used |
|---|---|---|
| Mark, full color | `logo-mark.svg` | Nav, sign-in, slip print header |
| Mark, one color (gold / black / white) | `logo-mark-mono-*.svg` | Print, stickers, dark backgrounds |
| Horizontal and stacked lockups | `logo-horizontal.svg`, `logo-stacked.svg` | Landing page, documents |
| Favicon | `favicon.svg` (adapts to light/dark) + `favicon.ico` 16/32/48 | Browser tab |
| App icons | 180 (`apple-touch-icon`), 192, 512, 512 maskable PNG | Home-screen install (PWA) |
| Social card | 1200 × 630 PNG | Link previews in Messenger / FB / Slack |
| Usage sheet | `brand/README.md`: clear space = height of one tooth, minimum size 16 px mark / 96 px lockup, don'ts | The team |

### 6.4 Rest of the visual language

- **Color:** keep the token set from Logs.MD §6.3 (logo gold #E3A72F, system grays, green / orange / red as signals only). Add a **category tint** only as a small icon background, never as text color.
- **Type:** keep the system font (zero download), with monospace for property numbers and slip numbers. Optionally, one display weight for the landing-page headline only.
- **Icons:** replace the 174 KB icon font with **individually imported SVG icons** (`lucide-vue-next`, already installed and visually close to SF Symbols). Only the ~35 icons used get shipped, roughly 8–12 KB. No text flash while loading.
- **Illustration:** none, except the example slip on the landing page. Empty states use one icon plus a sentence that tells you what to do.
- **Print:** a printable slip (`/slips/:id/print`) in black and white, with the mono logo and the three signature lines. TGP can keep a paper copy if the office wants one.

## 7. Optimization plan

### 7.1 Frontend performance budgets

| Metric | Now | Target |
|---|---|---|
| Initial JavaScript (gzip) | 72 KB, all screens | **≤ 45 KB** for the shell + current route |
| Icons | 174 KB font | **≤ 12 KB** SVG, in the JS chunks |
| CSS (gzip) | 15 KB | **≤ 10 KB** after dropping daisyUI |
| Requests before the first data | 4–5 sequential | **1** (`/auth/me`) + 1 for the screen, in parallel |
| Largest Contentful Paint, mid-range phone on 4G | not measured | **< 1.8 s** |
| Lighthouse (Performance / Accessibility / Best practices) | not measured | **≥ 90 / 100 / 100** |

### 7.2 Frontend work

1. **Routes:** lazy-load each route (`() => import(...)`). The Landing page no longer ships the app.
2. **State:** add Pinia stores for session, bag, notifications and gear cache. Lists are cached by query and refreshed in the background (stale-while-revalidate), so going back to a list is instant.
3. **Requests:** debounce search (300 ms), cancel stale requests (`AbortController`), and use `VITE_API_URL` / `VITE_WS_URL` instead of the hard-coded `localhost:8000`.
4. **Loading:** skeleton rows instead of blank space; keep the old data on screen while a filter reloads.
5. **Dependencies:** remove `daisyui`, `reka-ui`, `class-variance-authority`, `clsx`, `tailwind-merge`, `tailwindcss-animate`, `vue-google-oauth2`, `cally`, `webpack`, `material-icons`; delete `components/ui/*`, `lib/utils.js`, `tailwind.config.js`, `components.json`, `SignupView`, `Authenticate`, `useTheme`.
6. **PWA (optional, see §9):** manifest + app icons + service worker that caches the app shell, so phones can install GearTRAC and open it instantly. Data still needs the network.
7. **Quality gates in `npm run check`:**
   - ESLint at 0 errors.
   - `vite build` with a size budget that fails if a chunk grows past its target.
   - The Playwright screenshot harness from this session, saved as `tests/visual/`: light, dark, 390 px and 1440 px for every route.
   - axe accessibility checks.

### 7.3 Backend work needed by the new layout

| Change | Why | Size |
|---|---|---|
| `GET /auth/me`: user, role, level, guest flag in one call | Replaces 4–5 calls on every load | S |
| `GET /api/desk/`: counts and the top items for each Desk section, role-aware | One request for the whole Desk | M |
| `GET /api/gear/:id/` with history (logs for that gear) | Gear page / inspector | S |
| `GET /api/slips/:id/` with a timeline built from its logs | Slip page, deep links from notifications | S |
| `Gear.category` (choices: Camera, Lens, Audio, Lighting, Support, Drone, Computer, Other) + data migration | Category filters and the "Available now" chips | M (someone has to tag existing gear) |
| Per-item condition on slips (`SlipItem` through-model: gear, condition before, condition after) | The bag records each item's condition | M |
| Members API: list users, set section/designation (CM / ME / EIC only) | `/members` replaces Django admin for role assignment | M |
| `select_related` / `prefetch_related` on every list (Logs.MD P1); page size 20; GIN trigram index on `Gear.name` | Speed as data grows | S |
| Notification payloads include `link` (e.g. `/slips/2026-149`) | Tapping a notification opens the right page | S |
| `channels-redis` (Logs.MD B2) | Live updates from Celery actually arrive | S |

**Prerequisite:** the security fixes in Logs.MD §4 Phase 1 (S1 login bypass, S3, S4, S5, S2) come **before** any of this. A nicer UI on top of a login anyone can bypass isn't an improvement.

## 8. Roadmap

Sizes: S ≈ half a day, M ≈ 1–2 days, L ≈ 3–5 days of focused work.

| Phase | What | Deliverable you can check | Size |
|---|---|---|---|
| **0. Foundations** | `git init` + `.gitignore`; backend security fixes S1–S5 and S2; `.env` settings | Login can't be forged; every later change is a reviewable commit | M |
| **1. Brand** | 3 logo concept boards → you pick one → brand kit (§6.3) | `brand/` folder with SVGs and icons; usage sheet | M |
| **2. Shell and routing** | AppShell, sidebar, tab bar, inspector; real URLs; redirects; `/auth/me`; Pinia; lazy routes; SVG icons; daisyUI removed | Navigate the app with back, refresh and deep links; bundle budgets met | L |
| **3. Core screens** | Desk; Gear catalog + gear page with history; Bag; Slip page with timeline and print view | The three questions are answered on the first screen for each role | L |
| **4. Admin screens** | Activity redesign (filters as chips, export); Members and roles | Promote a guest without Django admin | M |
| **5. Backend support** | Endpoints and model changes in §7.3 (developed alongside 2–4) | API tests for each endpoint, including permission tests | L |
| **6. Polish and launch** | PWA (if chosen); visual and a11y test suite; Lighthouse pass; update `Logs.MD` | Scores ≥ targets in §7.1; screenshot suite green | M |

Order: 0 → 1 → 2 → 3, with 5 in parallel → 4 → 6. Phases 1 and 2 can overlap; the shell can use a placeholder mark until the logo is chosen.

## 9. Decisions needed from the team

1. **Logo direction:** A (refined Gear-G, recommended), B (Property Tag) or C (Panicle)? *Concepts sketched 2026-11-28: see `brand/concepts/logo-concepts-board.png`.*
2. ~~**Desk as the first screen** after sign-in~~ **Decided: yes** (2026-11-28).
3. **Gear categories:** OK to add them? Someone needs to tag the existing gear (I can pre-fill guesses from the names for review).
4. **Per-item condition** on slips instead of one condition per slip?
5. **Members page:** may the CM / ME / EIC assign roles in the app (instead of Django admin)?
6. **Install on phones (PWA):** wanted?
7. **Printable slip:** does the office still want a paper copy?
8. **One-tap Sign from Desk** for approvers, or always open the slip first?

## 10. Risks and how we handle them

| Risk | Mitigation |
|---|---|
| A big redesign without version control | Phase 0 sets up git first; each phase is its own commit / branch |
| Backend changes (category, per-item condition) need data migration | Migrations are reversible; dry-run on a copy of the DB first; old slips keep the slip-level condition |
| URL changes break bookmarks | Redirects from all old paths (§4.1) |
| The team prefers the current look | Phase 1 concept boards and Phase 2 shell screenshots go to the team before screens are built |
| Scope creep | Anything that doesn't answer one of the three questions in §1 waits for a later version |
