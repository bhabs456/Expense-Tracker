# Verification record — 30 October 2026

## Executed and passed

| Check | Result |
| --- | --- |
| Frontend production build, host Node 24 | Pass; all ten explicit page routes generated |
| Frontend TypeScript strict check | Pass |
| Frontend Prettier check | Pass |
| Docker frontend production build | Pass |
| Docker backend image build and startup | Pass |
| Docker PostgreSQL health | Healthy |
| Docker FastAPI health | Healthy |
| Backend suite using isolated SQLite databases | 31 passed |
| Same backend suite using PostgreSQL `tracker_test` | 31 passed |
| Tests repeated inside the final backend container | 31 passed against SQLite; 31 passed against PostgreSQL |
| Fresh Alembic migration to `tracker_migration_test` | Pass |
| Alembic metadata comparison after migration | No new upgrade operations detected |
| HTTP checks for all ten pages | All returned 200 |
| Unknown page | Returned 404 |
| Twelve proxied read API endpoints | All returned valid JSON with 200 |
| Live personal database after verification | Zero expenses, stipends, savings transactions, subscriptions |
| Dependency audit during npm install/build | Zero reported vulnerabilities at installation time |

The test runner emits one Starlette deprecation warning about its httpx adapter. It does not affect test results or application runtime.

## Automated backend coverage

The 31 tests exercise financial results, validation, rollback and historical behavior. They include late stipend allocation, pending receipts, exact money/refunds, excessive refund rejection, linked-refund deletion, atomic batch validation and rollback, duplicate overrides, savings isolation, historical running balances, month completion, negative balance edits/deletions, ledger filters, future/pretracking dates, month-end/leap-year billing, tombstones, pause/resume, future-only price changes, explicit initial-payment matching, cancellation, backup validation, fsynced safety-backup failure, restore sequences, concurrent catch-up, warning thresholds and edited subscription charges.

Tests use disposable databases; none seeds the personal `tracker` database. Temporary preview servers on ports 3001/8001 were stopped. Only the three main Docker services remain running.

## Browser verification limit

The in-app browser rendered the dashboard, its navigation, pre-start notice, empty state, ₹0 values and Stipend Pending status. Browser input and screenshot requests repeatedly timed out, including the available alternative locator API. No successful visual/responsive or interactive browser sign-off is claimed. A screenshot could not be captured.

HTTP page responses and successful builds do not establish that every interactive UI flow works. Complete these manual checks before entering important records:

- Visit all ten sidebar pages; collapse/expand navigation.
- Toggle light/dark theme and reload to verify persistence.
- On/after November 1: type a multirow expense batch, change each row’s date independently, save and verify history/dashboard refresh.
- Try one invalid row and verify no other row saves; repeat a matching expense and test both duplicate confirmation choices.
- Try leaving an unsaved batch by sidebar, tab close, and browser back/forward. The latter depends on Navigation API support.
- Edit/delete a regular expense from history and calendar; add/remove partial refunds; check original/refunded/net amounts.
- Add a savings credit and debit, test negative-balance confirmation, search/filter and backdated balance changes. Confirm savings entries are absent from regular pages.
- Create/confirm an October stipend and verify November allocation.
- Add a subscription, exercise first-payment matching, pause/resume/cancel, edit an individual charge, and delete a generated charge.
- Download a backup, restore with the required text and warning, and verify a downloadable safety backup exists.
- Inspect charts with records present and inspect desktop, tablet and mobile widths.

Before November 1, regular and savings expense dates have no valid day yet by design. The API tests use a controlled clock to cover those future workflows without changing the real app date.

## Lightweight navy/purple design revision

The earlier browser-automation limitation above is superseded for the following checks, successfully executed against the updated Docker frontend:

- Navigated all ten pages in both light and dark themes at widths 1440, 768 and 390 pixels: 60 page/viewport/theme checks, all with the expected visible page heading and no document-level horizontal overflow.
- Visually inspected desktop dark and mobile light dashboards; saved desktop light and dark previews.
- Clicked the sidebar toggle through collapsed and expanded states and verified its accessible expanded state.
- Switched light/dark using the UI and verified dark preference persistence after reload. Returned to the original dark preference.
- Docker production build, strict TypeScript check, formatting check and all 31 PostgreSQL financial regression tests passed.
- No financial records were created or changed. Business rules, API contracts, database schema and separation of ledgers were untouched.

Design implementation uses centralized navy/purple theme tokens, local system typography, subtle static gradients, shared card treatments, Tailwind interaction transitions, a single-entry savings progress transition, and short Recharts transitions. Reduced-motion preferences disable CSS and chart animations. No dependencies or decorative assets were added.

A pre-existing `collapse` class conflicted with Tailwind's visibility utility and hid the sidebar toggle; it was renamed `sidebar-toggle`. The sidebar navigation can scroll on short screens, and icon-only links retain explicit accessible names.

Populated chart tooltips and every financial form submission were not individually exercised in the browser during this design pass. Core financial workflows are covered by the 31 regression tests; the original manual financial-flow checklist remains useful before entering important records.

## Colorful/playful design and sliding-motion revision

Added lilac/coral/mint/amber statistic cards, feature-tinted headers, multicolor sidebar icons, lightweight CSS/icon empty-state illustrations and friendlier dashboard copy. Added finite page/header slides, staggered card entrances, panel fades, new expense-row entrances, dialog slides, toast entrances, and a Tailwind transition for sidebar width/labels. Reduced-motion rules disable these effects. No packages or external assets were added; no API, schema or financial rule changed.

Executed: Docker production build, TypeScript and formatting checks passed. The existing 31 PostgreSQL financial tests passed after the colorful styling changes. All ten pages were navigated at 1440, 768 and 390 pixels in light mode with no document-level overflow; all ten navigation icons remained visible at every width. Computed styles confirmed page-arrive animation, grid-template-columns sidebar transitions, and dialog-arrive for the stipend editor. The editor was opened and dismissed without saving records. Dark styling was visually inspected on desktop. Mobile sidebar icon visibility was corrected when adding the icon wrappers.

Final dark-theme pass: all ten pages at 1440, 768 and 390 pixels also completed with zero overflow failures, bringing this revision to 60 page/theme/viewport checks. The original dark preference was restored and the temporary viewport override reset.

## Numeric placeholders and shared calendar inputs

All numeric form fields now use placeholder `0`. New stipend received amounts start empty; an unconfirmed blank receipt is normalized to zero only when preparing its API request, while confirmed receipts still require a positive amount. Existing nonzero records and saved settings remain visible.

All native date/month fields now use a shared DatePicker wrapper with a styled, portaled calendar. The full field opens on click or mouse hover; touch uses click. Native date/month values and validation remain in place. The picker supports month/year navigation, today/clear actions where appropriate, bounds, arrow-key navigation and Escape. Popups are positioned within the viewport and modal focus trapping includes portaled calendars.

Executed: Docker production build, TypeScript, formatting and all 31 PostgreSQL financial regression tests passed. Browser checks confirmed blank numeric values with `0` placeholders; month selection updating the native field; October 31 disabled when the latest allowed receipt date is October 30; Escape closing only the calendar; mobile popup fitting within 390×844; February 2028 containing 29 selectable days and selecting February 29; dashboard month selector allowing only November 2026 before tracking starts. Unsaved test forms were discarded; no financial records were saved or modified. Hover opening is implemented through mouse pointer-entry handling; click opening was exercised directly.

## Click-only calendar refinement

Removed mouse-entry opening and mouse-leave dismissal from the shared DatePicker. All date/month fields now open only on click or Alt+Down and close on selection, outside click, close button or Escape. Hover styling remains. No date validation or financial logic changed.

## 31 October 2026 — 30-day billing, money entry, glass layout and mobile drawer

This user-requested refinement supersedes earlier calendar-month subscription billing. Renewal dates now follow tracking start +30/+60/+90 days, with a visible first-payment paid/not-recorded choice and a pre-save renewal preview. Historical processed occurrences are retained; the new schedule does not insert charges into an already processed historical period. A local backup was created before updating the running backend. The database schema and exact-decimal financial calculations remain unchanged.

Executed checks:

- 33 backend tests passed against isolated SQLite and PostgreSQL, including new tracking-anchor/unpaid-initial-payment and legacy-history preservation cases. Month-end tests now verify exact 30-day intervals, including leap-year boundaries.
- Two focused frontend amount-formatting/validation tests passed. Browser entry of `125000.50` displayed `1,25,000.50`; editing/pasting grouped values retained correct formatting. Inputs send raw numeric strings and retain min/max and decimal validation.
- Docker production builds, strict TypeScript and source formatting checks passed.
- All ten pages were checked at 320, 390, 768 and 1440 CSS pixels in both themes: 80 final page/theme/viewport checks, with no document-level horizontal overflow.
- At mobile widths, the permanent sidebar is removed from the layout. The hamburger opens a left drawer containing all ten links. Each tested page selection closed it. Escape and outside-backdrop dismissal worked; Shift+Tab wrapped focus to Settings, and focus returned to the menu button after dismissal. Background content is inert and body scrolling is locked while open.
- The glass navbar/sidebar and filter spacing were inspected. Only navigation surfaces use backdrop blur, with opaque fallbacks.
- A theme-change notification appeared and was subsequently absent; its dismissal timer and progress duration are set to 5000 ms. Inline info/warning/error notices use the same auto-dismiss component; required field validation and confirmation dialogs remain interactive. Retry actions remain after an error notice expires.

The temporary subscription form used for formatting checks was discarded without saving. The pre-update snapshot and live database had zero financial records during this pass. The original dark appearance was restored after theme tests; no bank credentials or cloud services were introduced.
