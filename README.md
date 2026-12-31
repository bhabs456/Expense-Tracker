# Paisa — Personal Expense Tracker

A private local application built from the finalized 75 decisions, with subsequent user-requested refinements. Since 31 December 2026 subscriptions renew on the same date each month, replacing the fixed 30-day cycles. Next.js App Router, TypeScript, Tailwind CSS and Recharts; FastAPI and SQLAlchemy; PostgreSQL in Docker Compose. There is no login, bank integration, cloud service, external font, or runtime internet dependency.

## Start the complete application

Install Docker Desktop and start its engine. On a **new computer only**, create the database volume once (this computer already has it):

```sh
docker volume create expense-tracker_postgres_data
```

Then, from this project folder:

```sh
cd /Users/bhabanishankarpanda/Projects/Python/Expense-Tracker
docker compose up -d --build
```

The first build downloads open-source dependencies and container images. Later starts work offline with the installed images:

```sh
docker compose up -d
```

- App: http://localhost:3030
- Backend API documentation: http://localhost:8080/docs
- Database: `localhost:55432` (container port 5432)
- Health: http://localhost:8080/api/v1/health

The frontend can be exposed on the local network using `FRONTEND_BIND_ADDRESS`; backend and database ports remain bound to loopback. The database password in Compose is solely a local development value, not a financial credential.

This computer is currently configured to expose the frontend on the Wi-Fi network through `FRONTEND_BIND_ADDRESS=0.0.0.0`. Open `http://<this-computer-ip>:3030` on another device connected to the same Wi-Fi network. Do not use `0.0.0.0` as the address in a browser; it is the binding interface, not the address to open. The backend and PostgreSQL remain unavailable outside this computer.

```sh
docker compose ps
docker compose logs --tail=50 backend frontend
docker compose stop
```

Stopping preserves your records. `docker compose down` also preserves the database volume. The volume is declared external in `compose.yaml`, so Compose never creates, recreates or deletes it, even with `down -v`. **Never run `docker volume rm expense-tracker_postgres_data`: that erases your records.** Do not start a second copy with `docker compose -p <name>`: it would open the same live database. Use Settings → Backup now before maintenance.

Port 55432 avoids the existing PostgreSQL server on this laptop at port 5432. If a port is occupied, change its left-hand host port in `compose.yaml`; internal service addresses remain unchanged.

## First use

Tracking starts **1 November 2026**, with zero opening savings. As of 30 October 2026, expense entry is intentionally disabled because transactions cannot be dated before tracking starts or in the future. You can configure preferences, add the October stipend, and set up future subscriptions now. The restriction expires automatically using Asia/Kolkata time.

1. Open Stipends → Add stipend. Select earning month October 2026, enter the expected amount, then enter the actual amount and received date and confirm only when received.
2. That confirmed October receipt funds November, even if received late. Pending receipts contribute ₹0.
3. From November 1, enter one or more expenses through Add Expense → Add another → Save all expenses.
4. For savings-funded purchases, check Paid from savings or use Savings Transactions → Add transaction → Debit. Add bonuses or gifts as credits there.
5. Add a subscription and choose its next payment date. Not paid yet records the first charge when that date arrives, then on the same date each month. Already paid lets you choose the actual payment date (default today) and an editable next payment date (default: the same date one month later). Matching paid expenses require explicit selection to avoid duplicates.
6. Create a manual backup in Settings regularly.

There is no seeded personal financial data. Category and payment choices are predefined; see `backend/app/catalog.py`. The precise category taxonomy was not specified in the requirements, so the implementation supplies common categories with subcategories, plus Bonus/Gift/Other credit sources.

## Financial behavior

- Money is calculated with Python Decimal and stored as PostgreSQL NUMERIC(14,2). API input rejects more than two decimal places. JSON backups preserve money as exact strings.
- A confirmed stipend's **earning month + one month** determines the funded budget. Receipt date never changes allocation.
- **Month-end purchases:** the stipend usually arrives on the last working day and funds the next month. From that day until the month ends, an expense can be marked **Paid from** next month's budget. It keeps its real date in History, Calendar, weekly totals and Trips, but counts in next month's spending and savings. The default is the current month's budget. See `docs/savings-rules.md`.
- Net regular spending is original expense minus all linked refunds. A later refund recalculates the original expense's month.
- Completed monthly savings are budget minus net regular spending. They become available on the first day of the next month.
- Accumulated savings are all completed monthly savings since November 2026, plus ledger credits minus ledger debits. Current-month projected savings are separate.
- Savings ledger running balances include only completed monthly savings available by the transaction date. Same-day entries are ordered by record ID. Filters retain each entry's full historical running balance.
- Backdated edits, deletions, stipend changes and refunds recalculate from source records; there are no cached manual balances to become stale.
- Regular overspending is allowed, with warnings at 80% and 100%. Savings changes that produce negative historical balances require explicit confirmation and are allowed after confirmation.
- Savings-funded purchases and credits never appear in regular history, calendar, recent expenses or regular spending analytics.
- Every expense batch is atomic. Possible duplicates use date, amount, category and payment method; a warning allows explicit override.
- Expense deletion asks for confirmation and explicitly warns about deleting linked refunds.

## Subscriptions

Adding a subscription does not itself create an expense. With **Not paid yet**, choose the first upcoming payment date. For example, add YouTube Premium on 1 November with its next payment on 22 November: no expense on 1 November, then charges on 22 November, 22 December and 22 January, on the same date each month. A plan paid on the 31st uses the last day of shorter months, then returns to the 31st.

With **Already paid**, choose the actual payment date (defaults to today). The next payment defaults to the same date one month later (or 3, 6, 9 or 12 months for longer cycles) and can be edited during setup to match an existing provider's schedule. The initial expense uses the selected actual payment date, not the date the subscription is entered into the app. Future paid dates are blocked. Upcoming unpaid dates must be today or later. A charge due today is recorded immediately, once.

The backend catches up due charges at startup/every 60 seconds, and the frontend also requests processing when opened. There is no charge while the app is stopped; due occurrences are dated correctly when processing resumes. Unique occurrences and deletion tombstones prevent duplicates. Pause/resume skips paused occurrences and retains the schedule anchor. Price changes affect future charges only; deleting a subscription preserves historical expenses.

A one-cycle subscription shows as **Inactive** once its payment is recorded, with the date it is paid until. Turn off One billing cycle in Edit to renew it. A subscription first paid from next month's budget keeps doing so when a renewal falls on or after that month's stipend date.

Migration `0002` adds the explicit first scheduled charge date. Existing subscriptions retain their prior start-date + 30-day schedule and recorded history. The old billing_day field remains for compatibility and does not drive billing. That upgrade introduced backup format version 2; version-1 backups remain restorable with their original schedules. No existing financial records are deleted or reset by this upgrade. Migration `0008` moves default 30-day renewals that have not been charged yet to the calendar date; past charges are unchanged.

## Backup and restore

Settings → Backup now downloads a versioned JSON snapshot and saves a local copy in `backups/`. The optional backup metadata table is omitted; the local files themselves form the backup list.

The backend saves an automatic JSON backup every Sunday at 5:00 PM India time while it is running. If the app was off, the backend makes one backup for the most recent missed Sunday when it starts. The date in `auto-YYYY-MM-DD.json` identifies the scheduled Sunday, and the file records the actual creation time. Automatic files are kept alongside manual and safety copies and are downloadable in Settings → Local backup files. Backups stay on the same device unless you copy them elsewhere.

Restore requires selecting a JSON file, typing `RESTORE`, and accepting a replacement warning. Before changing any live records, the backend:

1. Validates the format, schema version, complete table set, fields, monetary precision, dates, categories, references, refund limits, occurrence links, uniqueness and constraints in a disposable database.
2. Writes a safety snapshot of the current records to `backups/safety-*.json`, flushes it to disk, and confirms that write succeeded.
3. Replaces the records in one PostgreSQL transaction and repairs ID sequences.

An invalid file or failed safety-backup write leaves live records unchanged. Safety files are downloadable from Settings. They include the prior settings, refunds and subscription tombstones. Backups contain private financial data; store them appropriately. New backups use format version 7, which includes the budget choice. Versions 1 to 6 remain restorable, with a 20 MB restore limit. This is a logical application backup, not a replacement for an independently stored copy.

## Frontend structure

```text
frontend/
  src/
    app/
      (workspace)/      # lightweight routes + shared layout/error/loading
      api/v1/[...path]/ # server-only local API proxy
      layout.tsx
      page.tsx          # redirects to /dashboard
      not-found.tsx
      globals.css       # Tailwind and shared design tokens
    modules/
      dashboard/
      expenses/         # batch entry + regular history + refund editors
      calendar/
      analytics/
      savings/
      savings-transactions/
      subscriptions/
      stipends/
      trips/
      settings/
    components/
      ui/               # fields, dialogs, cards, empty/error/loading states
      shared/           # forms, charts, filters and pagination
      layouts/          # shell, sidebar and workspace context
    hooks/              # resources, confirmations, unsaved-change protection
    services/           # typed API client
    types/              # shared financial/API contracts
    constants/
    utils/
```

Each feature has focused components, API services and a public `index.ts`. Shared financial contracts intentionally live in `src/types` to avoid duplicating types across pages. No placeholder auth, notification, user management or empty module folders are included. Route files and layouts are Server Components; interactive feature components are Client Components. Imports use `@/` aliases. No explicit `any` types are used. Dependencies are pinned and locked.

Unsaved expense batches warn on sidebar navigation and tab closure. Browser back/forward is additionally protected where the browser supports the Navigation API; browsers without it still have the sidebar and tab-close protections.

## Local development without containerizing the application servers

The default setup runs **frontend, backend and database in Docker** with your live records. For source editing, run both application servers locally against a **disposable database**. This can run beside the live app:

```sh
docker run -d --rm --name paisa-scratch-db -e POSTGRES_USER=tracker -e POSTGRES_PASSWORD=tracker -e POSTGRES_DB=tracker -p 127.0.0.1:55440:5432 postgres:17-alpine
python3 -m venv .venv
.venv/bin/pip install -r backend/requirements.txt
cd backend
export DATABASE_URL=postgresql+psycopg://tracker:tracker@localhost:55440/tracker
../.venv/bin/alembic upgrade head
../.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

**Always set `DATABASE_URL`.** Without it the backend uses `localhost:55432`, which is the live database. `docker stop paisa-scratch-db` deletes the disposable database.

In a second terminal:

```sh
cd /Users/bhabanishankarpanda/Projects/Python/Expense-Tracker/frontend
npm ci
cp .env.example .env.local
npm run dev
```

Verified with Node 24 and Python 3.14. `BACKUP_DIR` defaults to the backend's `backups/` folder in this development mode. The Docker backend always uses the project's mounted `backups/` directory. `API_URL` is server-only and defaults to http://127.0.0.1:8000; Compose sets http://backend:8000. The local production command `npm start` also binds only to loopback. Docker uses `npm run start:container` inside its isolated network.

If macOS file watching fails in Turbopack, use `npm run dev -- --webpack`, or run `npm run build` followed by `npm start` without file watching.

## Tests and validation

From the project root. These use throwaway containers and never touch the running app or its database:

```sh
docker build -t paisa-checks backend
docker run --rm --network none -e DATABASE_URL=sqlite:////tmp/unused.db paisa-checks python -m pytest -q
```

GitHub runs the same suite again on a temporary PostgreSQL database, and also applies every migration to an empty one.

The test suite refuses a PostgreSQL test URL unless its database name ends in `_test`. Each test creates and removes tables there. The real `tracker` database is never a test target.

Frontend checks:

```sh
cd frontend
npm ci
npm run typecheck
npm run build
npm run format:check
```

Backend tests cover stipend allocation, pending receipts, exact-decimal refunds, excessive refunds, deletion confirmation, atomic batches, duplicates, savings separation, backdated balances, current-month exclusion, negative-balance confirmation, filters, future dates, month-end/leap-year billing, pause/resume, price changes, first-payment matching, cancellation, restore validation/safety failure/ID sequences, tombstone preservation, pagination, concurrency, budget thresholds and origin/host protection.

See `docs/verification.md` for executed checks and the browser-testing limitation, and `docs/requirements-matrix.md` for the decision-to-implementation map.

## Git workflow: trunk-based

`main` is the only permanent branch and the only environment. There are no `dev` or `test` branches.

1. Start a small branch from an up-to-date `main`:

   ```sh
   git switch main && git pull
   git switch -c fix/short-description
   ```

2. Commit, push and open a pull request into `main`. GitHub runs the `backend`, `frontend` and `compose` checks from `.github/workflows/ci.yml`.
3. Merge when they pass, ideally within a day or two. GitHub deletes the merged branch.
4. Back up in Settings, then update the live app:

   ```sh
   git switch main && git pull
   docker compose up -d --build
   ```

The repository is public. Never commit `.env`, `backups/` or database dumps.

## Archived environments

The former development, test and QA databases were archived in `backups/archive/2026-12-31/` before removal. That folder is on this computer only and is not in Git. `databases/*.dump` are complete PostgreSQL dumps. To look inside one without touching live data:

```sh
docker run -d --rm --name paisa-scratch-db -e POSTGRES_USER=tracker -e POSTGRES_PASSWORD=tracker -e POSTGRES_DB=tracker -p 127.0.0.1:55440:5432 postgres:17-alpine
sleep 5
docker exec -i paisa-scratch-db pg_restore -U tracker -d tracker < backups/archive/2026-12-31/databases/test.dump
```

`git/expense-tracker-all.bundle` holds every old branch; open it with `git clone backups/archive/2026-12-31/git/expense-tracker-all.bundle`.

## Updating the schema

Alembic owns schema changes. The initial migration is self-contained. Add a new revision for future changes; do not edit an already applied revision. The backend container runs `alembic upgrade head` before starting FastAPI. Backup format versioning is independent of Alembic and must be updated if exported records change.

## V2 exclusions

CSV/Excel export, notifications, bank synchronization, cloud sync, authentication, multiple users and advanced forecasting are deliberately excluded from V1.

## Lightweight UI design

All ten pages share navy and purple light/dark design tokens, rounded cards, subtle shadows and static gradients. Tailwind supplies hover, pressed and focus transitions. Savings progress and Recharts use short transitions and respect reduced-motion preferences. Navigation remains collapsible with accessible icon-only labels and scroll support on short displays. Typography uses local system fonts; no decorative downloads or animation libraries are required. Both themes were checked across all ten pages at desktop (1440px), tablet (768px) and mobile (390px) widths.

The latest playful design adds feature-colored headers, multicolor cards and small CSS/Lucide illustrations. Brief sliding entrances, staggered cards, sidebar transitions and dialog reveals live in `frontend/src/styles/motion.css`. They run only on entry or interaction and are disabled for reduced-motion preferences.

Numeric entry fields use `0` placeholders instead of inserting a new zero. Date/month inputs share a styled calendar that opens from anywhere in the field on click, fits within the screen, and preserves the original date validation. Alt+Down opens keyboard selection; arrow keys navigate options and Escape dismisses the picker.

Calendar fields now open only on click or keyboard activation. Hover provides visual highlighting without opening or closing the popup.

## Money entry, notifications and floating navigation

Amount fields group digits using the Indian system as you type: `125000.50` displays `1,25,000.50`. Decimal digits are preserved exactly, and the API receives unformatted numeric strings. Custom validation retains minimum/maximum limits after changing from native number inputs. `npm test` in the frontend runs the two focused grouping and validation tests.

INR means Indian rupee; the top bar now displays **₹ Rupees** with an explanatory title. The floating top bar contains the current page, quick-add action, expense history, currency, theme toggle and avatar. All ten pages remain in the collapsible sidebar. Only the navbar and sidebar use backdrop blur, with opaque fallbacks and reduced-transparency support.

Transient success/error/info/warning notifications dismiss after five seconds and can be closed manually. Required field validation and explicit destructive/financial confirmations still require user action. Notifications have icons, accessible status/alert roles and a five-second progress indicator. Error-state retry buttons remain available after the alert disappears.

On mobile (760px and below), navigation uses a hamburger-triggered sliding drawer rather than a permanent sidebar rail. It closes on page selection, outside tap or Escape, traps keyboard focus while open, and restores focus when closed. Desktop/tablet retain the collapsible sidebar. Final responsive checks covered all ten pages in both themes at 320, 390, 768 and 1440 pixels.

## Frontend quality audit

See [FRONTEND_TEST_REPORT.md](FRONTEND_TEST_REPORT.md) for the 31 October 2026 audit, fixes, regression results and remaining verification gaps. Testing used an isolated database; the live database fingerprint was unchanged.

## Month-end savings and category update — 1 November 2026

Savings goals are guidance, not upfront deductions. The entire monthly stipend budget remaining after net regular spending becomes available savings after month-end (on the first day of the following month). This includes amounts above the savings aim and is counted once. Available savings never increases the next month's spending budget. Savings-funded purchases affect only the separate savings balance; backdated changes and refunds recalculate the original month.

The Savings page distinguishes the current projection from available savings and shows the breakdown: completed monthly savings + direct savings credits − savings-funded purchases. The balance is derived from source records, avoiding duplicate automatic transfer entries.

Transport now includes Metro. Food & Drinks offers Groceries and Food & Drinks. Older Meals/Snacks/Drinks values are mapped to Food & Drinks when saved or restored; existing stored history is not bulk-rewritten.

The Calendar page can browse future months from November 2026 onward. Future-dated expense entry remains blocked. Dashboard and Analytics reporting month selectors retain their current-month limit.

Side-income allocation into the regular budget has not been finalized or implemented. Existing direct credits to the savings ledger are unchanged.

Validation for this update: 38 backend tests and four frontend tests passed, plus TypeScript checking, formatting and Docker production builds. Browser checks verified a saved Metro record, older food-entry editing, future-month/day browsing, and 36 responsive/theme samples across the updated pages. Financial UI tests used an isolated QA database.

## Backend host-port conflict

The Docker backend host port defaults to 8080. It can be overridden with `BACKEND_PORT` in the project-root `.env` file without changing the container's internal API port 8000. This computer is configured with `BACKEND_PORT=8080`, so API documentation is at http://127.0.0.1:8080/docs. After changing it, run `docker compose up -d backend frontend` to recreate the saved port mapping. The frontend remains at http://localhost:3030, and PostgreSQL remains at port 55432. The local `.env` file is not committed. Native development instructions above still use a separate backend on port 8000.

## Frontend host port

The Docker frontend defaults to host port 3030. Set `FRONTEND_PORT` in the project-root `.env` file to override it, then run `docker compose up -d frontend`. Set `FRONTEND_BIND_ADDRESS=0.0.0.0` to make the frontend reachable from other devices on the local network, or `127.0.0.1` to keep it local to this computer. On this computer `FRONTEND_PORT=3030` and `FRONTEND_BIND_ADDRESS=0.0.0.0` are saved. Open http://localhost:3030 locally or `http://<this-computer-ip>:3030` from another device on the same network. Its backend remains on port 8080 and PostgreSQL on port 55432. Inside Docker, the frontend still listens on 3000 and the backend on 8000. Native `npm run dev` uses Next.js's default port 3000 unless explicitly overridden. The app uses its same-origin API proxy, so changing the Docker frontend host port does not require exposing the backend more broadly.
