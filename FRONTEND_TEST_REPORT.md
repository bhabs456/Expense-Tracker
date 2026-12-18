# Personal Expense Tracker — Frontend Test Report

## Subscription billing update — 1 November 2026

Latest checks: 45 backend tests and four frontend tests passed. Both payment-date flows were exercised in the isolated browser app, with six responsive layout samples. Migration 0002 preserved existing fields; version-1 and version-2 backups validated. See [Subscription Billing Update.md](docs/subscription-billing.md). Earlier verification gaps remain unchanged.

## Savings/category implementation verification — 1 November 2026

Latest feature update: 38 backend tests and four frontend tests passed. An additional 36 page/theme layout samples passed. Month-end savings behavior, Metro, consolidated food subcategories, legacy compatibility and future Calendar browsing were verified. Personal database fingerprints matched before/after. See [Savings and Categories Update.md](docs/savings-rules.md) for the detailed rules and checks. Earlier audit gaps remain in effect.

## Follow-up verification — 1 November 2026

Background testing continued against the separate `paisa-qa` stack (3100/8100), with a controlled QA date and synthetic records. The main application and personal records were not used for mutation testing. The original 31 October results below remain historical; the health score remains a conditional 87/100 because major verification limits still apply.

### Newly verified

- **All five shared editor types**: subscription, stipend, savings transaction, expense and refund. Initial backward tab now wraps inside each editor; forward tab wraps from the final action to Close editor; Escape closes clean drafts and returns focus to the invoking control.
- Keyboard calendar: Alt+Down opens, ArrowRight moves focus between dates, first Escape closes only the calendar and restores input focus, second Escape closes the parent clean editor and returns focus to its opener. No date was saved during this check.
- **Three interactive analytics charts**: category, monthly spending and monthly savings. ArrowRight on each focused chart displayed a real tooltip with the correct formatted QA value. This adds keyboard interaction evidence; pointer hovering and every data point are not exhaustively tested.
- **20 additional editor layout checks**: five editor types at 320, 390, 768 and 1440 pixels. No page-level or modal-level horizontal overflow; modal bounds remained inside the viewport. Scrollable editors retained vertical scrolling. These were in the QA dark theme; the earlier 160 page/theme checks are separate. A 320px viewport is reflow evidence, not a substitute for real browser zoom testing.
- Final captured browser warning/error log: empty.
- Regression rerun: **33 PostgreSQL backend tests, four frontend tests, TypeScript check and formatting passed**. Production frontend build passed. No business logic was changed.
- Personal database fingerprints before/after this follow-up matched exactly. No personal records or preferences changed.

### FE-008 — Backward tab escapes immediately after opening an editor

- **Severity:** Medium. **Component:** Shared Dialog.
- **Reproduction:** Open Add subscription; do not focus a form field; press Shift+Tab.
- **Expected:** Focus stays inside the modal and wraps to its last enabled action.
- **Observed before fix:** The dialog container initially received focus, but the trap handled only the first/last form controls. Shift+Tab escaped to Delete subscription behind the modal.
- **Fix:** Treat the initially focused dialog container as a backward-tab boundary and recover keyboard focus that is outside the editor and its associated calendar portals.
- **Retest:** Passed on the patched QA build. Verified backward/forward wrapping, clean Escape and focus return across all five editor types. The fix was applied to the main local frontend.
- This does not verify dirty-form discard confirmation: that path still uses a native confirmation dialog, with the limitation below.

![Keyboard focus remains on Save subscription within the editor](docs/frontend-audit-followup.png)

### Checks still blocked or requiring manual coverage

| Area | Current result | Why / next step |
| --- | --- | --- |
| Native confirmations | Still blocked | Retried subscription cancellation using the documented click and dialog APIs. The click stalled, `getJsDialog` did not expose the popup, and the temporary tab was closed. No accept/cancel outcome is claimed. Linked-refund deletion, subscription deletion/cancellation, duplicates, negative balances and dirty-form discard still require a browser/manual pass that can operate these native dialogs. Confirmations were not bypassed or replaced for the test. |
| Friendly invalid-backup validation copy | Browser retest still pending | The source fix remains in place and type checks pass; reaching the server rejection requires the same unsupported native restore confirmation. |
| Safari/Firefox/Chrome cross-browser comparison | Not completed | Only the in-app browser is connected to the background browser automation interface. Installed native apps do not establish an independently verified browser test session. No foreground app switching was used because background testing was requested. |
| Real screen reader | Not completed | No VoiceOver/NVDA session was exercised. Accessibility-tree and keyboard results do not prove spoken announcements or full WCAG conformance. |
| Render/performance profiling | Not completed | No supported browser profiling API was available for Core Web Vitals, heap, layout-shift or React render measurements. Earlier local HTTP timings remain server-only observations. |
| FE-006 / FE-007 | Still open | Persistent field-associated server errors and filter-refresh busy feedback remain recommended improvements from the original report. This follow-up did not change those flows. |

The original broad audit must still be read with those limitations. Available checks progressed, one reproduced accessibility defect was fixed, and unresolved branches remain explicitly unverified rather than being counted as passing. The GitHub repository was not updated as part of this testing request; the focus fix is in the running local application and refreshed source archive.

---

Audit completed: 31 October 2026 (Asia/Kolkata).

## Overall result

**Health score: 87/100 — conditional pass for local personal use.** This is an engineering assessment of the tested build, not an accessibility certification or proof that every possible interaction works. Core financial UI flows passed. Safe fixes were integrated into the existing implementation and deployed to the local frontend. The remaining verification gaps below prevent unconditional release sign-off.

Scoring rubric: functionality 27/30; responsive behavior 19/20; accessibility 16/20; visual consistency 14/15; reliability/performance evidence 11/15. Deductions reflect remaining feedback/accessibility weaknesses and incomplete confirmation-dialog, assistive-technology, cross-browser, and rendering-performance coverage.

## Environment, scope and data safety

- Existing Next.js/React/Tailwind/Lucide/Recharts frontend; FastAPI/SQLAlchemy/PostgreSQL backend. No architecture restart or financial-rule changes.
- Main application: localhost:3000 / backend:8000. Mutation testing used separate Docker project `paisa-qa`, frontend:3100 / backend:8100, database `tracker_qa_test`, separate backup folder and volume.
- Browser: ChatGPT in-app browser using real clicks, calendar selection, form entry, uploads and downloads. Responsive results are browser viewport emulation, not physical-device testing.
- QA date fixed to 15 March 2027 so historical budgets/subscriptions could be exercised despite the live tracking start date. Subscription worker disabled only in QA. This does not validate real-world scheduling latency.
- Empty-data inspection preceded realistic fixtures. Dataset reached 1,018 regular expenses, 31 savings ledger records, five stipends and three subscriptions after initial seeding; later UI actions and restore changed this fixture. Bulk fixtures used real APIs; workflow cases used the UI.
- Live database fingerprint before/after was identical: `9402c61bc8d2f4ea70065e837d2ef50e783a6c97d93c5a1631b1a877c50ffc59`. All seven tables were included. No personal financial records were changed.
- No real financial credentials, banking connections or cloud service were required.

## Coverage and counts

- **10 product pages**, plus root redirect and unknown-route recovery.
- **63 recorded scenario checks:** 59 pass, three initial failures, one blocked. Two initial failures have passing browser retests; the third has a source fix with browser retest still outstanding. Original failures remain in the evidence to preserve the audit history.
- **160 populated responsive/theme checks:** 10 pages × eight widths × two themes; separate from the 63 scenarios.
- Automated regression: **33 PostgreSQL backend tests and four frontend tests passed**. TypeScript check and source formatting check passed. Production frontend build completed and was deployed.
- These counts represent recorded scenarios and layout samples, not a census of every rendered row button or all possible input combinations. Some components and confirmation branches remain partially tested.

| Page / route | Inspection and exercised behavior |
| --- | --- |
| Dashboard `/dashboard` | Empty/populated cards, stipend-funded month, charts, loading/failure recovery, themes/layout |
| Add Expense `/add-expense` | Zero validation, mixed regular/savings batch, successful reset, default payment, date controls |
| Calendar `/calendar` | Empty/populated calendar, date selection and regular-expense drilldown |
| Analytics `/analytics` | Empty/populated charts, labels, theme and responsive presentation |
| Savings `/savings` | Separate ledger summary, gift credit create/edit, goals presentation |
| Savings Transactions `/savings-transactions` | Pagination, last-page controls, credit/source filtering and page reset |
| Subscriptions `/subscriptions` | Create, first-payment choices, 30-day preview, next occurrence, pause/resume, price edit |
| Stipends `/stipends` | Create confirmed receipt, actual amount and next-month allocation |
| Expense History `/history` | Search, combined filters, empty results, clear, pagination, edit, partial refund and invalid amounts |
| Settings `/settings` | Goal validation, preferences persistence, theme/payment defaults, backup download, restore and safety backup |

## Responsive and visual results

| Width | Light theme | Dark theme | Page-level overflow |
| --- | --- | --- | --- |
| 375px | 10/10 | 10/10 | None observed |
| 390px | 10/10 | 10/10 | None observed |
| 430px | 10/10 | 10/10 | None observed |
| 768px | 10/10 | 10/10 | None observed |
| 1024px | 10/10 | 10/10 | None observed |
| 1280px | 10/10 | 10/10 | None observed |
| 1440px | 10/10 | 10/10 | None observed |
| 1920px | 10/10 | 10/10 | None observed |

Mobile uses the sliding drawer; desktop collapse worked. Floating navigation, glass cards, form spacing, typography, icons and chart containers were visually inspected across the route sweep. Tables may intentionally scroll inside their own containers. No broken images, missing icons, overlapping page chrome or clipped page containers were observed in the inspected states. Theme switching persisted through reopening Settings. This is not exhaustive screenshot pixel-diff coverage of every open modal at every width.

![Populated analytics in the isolated QA workspace](docs/frontend-audit-analytics.png)

## Financial workflow observations

1. An October stipend with expected ₹25,000 and actual receipt ₹21,774 funded November using the actual amount.
2. A batch containing a ₹125.50 regular expense and ₹500 savings-funded purchase saved successfully. Regular history excluded the savings purchase; the separate ledger showed its debit and balance.
3. A ₹25.50 partial refund reduced the ₹125.50 expense to ₹100 net. A ₹101 refund with ₹100 remaining was blocked. Editing the expense below refunds was rejected; changing its original amount to ₹200 succeeded.
4. Search found a specific expense among 1,018 records. Transport returned 201 records; adding Cash returned 67; adding the December date interval returned 16 matching dated records. Clear reset the filters.
5. Ledger pagination disabled Next on the last page; Credit/Bonus returned ten records and reset pagination. A ₹1,000 gift credit was created and changed to ₹1,200.
6. Subscription tracking on 31 January previewed 2 March (30 elapsed days). With the controlled current date, the next occurrence was 1 April. Paid/not-recorded choices, pause/resume and future-price editing responded correctly. Full occurrence-tombstone UI deletion/cancellation branches remain unverified; backend regression coverage is not a substitute for that missing browser check.
7. Backup downloaded a real JSON file. Valid restore completed and produced a safety backup. Invalid schema was rejected without another safety snapshot. After the file-reset fix, both the actual file input value and typed confirmation were empty.

## Authentication and realistic user journeys

This is an intentionally local, single-user application without registration, login, logout, forgot/reset password, accounts, roles or authenticated sessions. Those requested generic audit cases are **not applicable**, not passing authentication tests. No claims are made about multi-user access control. The profile initials are decorative identity chrome, not an account menu.

First-time empty states, returning preferences, a large fixture dataset, invalid amounts, invalid goals, excessive refunds, failed connection, malformed backup, quick route switching, browser back/forward and 404 recovery were exercised. An incomplete account profile has no corresponding product feature. User-controlled column sorting is not present; pagination/filtering were tested instead. No unused login or sorting mock was added.

## Issues discovered and disposition

### FE-001 — Shared workspace does not recover after startup connection failure

- **Severity:** High. **Component:** WorkspaceProvider / WorkspaceShell.
- **Reproduce:** Stop QA backend; reload; restart backend; use page-level Try again; navigate to Add Expense.
- **Expected:** Settings and shared workspace initialize; forms and theme controls become usable without reload.
- **Actual before fix:** Page retry did not restore shared settings; dependent form remained loading.
- **Fix:** Explicit initialization error state and shared Reconnect workspace action; retry reruns bootstrap with stale-request cancellation.
- **Verification:** R01/R02 passed using a real QA backend outage/restart, then opening the working expense form without reload. Fixed.

### FE-002 — Restored backup filename remains selected after successful restore

- **Severity:** Medium. **Component:** Settings / BackupPanel.
- **Reproduce:** Select valid JSON; type RESTORE; complete restore; inspect file input.
- **Expected:** Selected file and confirmation both clear.
- **Actual before fix:** React state cleared but browser file input retained its filename, producing inconsistent disabled-control feedback.
- **Fix:** Reset the native input through its ref following successful restore.
- **Verification:** R03 passed after repeated real restore; DOM values for confirmation and file input were both empty. Fixed.

### FE-003 — Invalid backup exposes technical schema details

- **Severity:** Medium. **Component:** Settings / restore feedback.
- **Reproduce:** Select a JSON object that is not an Expense Tracker backup; submit with RESTORE.
- **Expected:** Concise guidance explaining the required backup format.
- **Actual before fix:** Pydantic details and documentation URLs appeared in the toast.
- **Fix:** Map restore validation status 422 to a concise supported-backup message in settingsService.
- **Verification:** Original invalid rejection observed; source fix reviewed and type checked. Repeating this native-confirmation browser branch after patch is outstanding. Fixed in source; browser retest required.

### FE-004 — Several light-theme text colors fall below normal-text contrast target

- **Severity:** Medium. **Component:** Shared CSS placeholders, muted text, primary gradient.
- **Reproduce:** Inspect light-theme placeholders and muted labels; compare foreground/background luminance; inspect white text over the light end of primary gradient.
- **Expected:** At least 4.5:1 for normal text in tested solid-color pairs.
- **Actual before fix:** Placeholder 3.02:1; muted text 4.46:1; white on gradient endpoint 4.40:1.
- **Fix:** Darkened placeholder, muted text and light primary-gradient endpoint consistently.
- **Verification:** New spot checks: `#69738a` on `#fbfaff` 4.57:1; `#5e6a82` on `#f8f7fe` 5.11:1; white on `#9344c3` 5.45:1. Placeholder computed style inspected in browser. Fixed for these pairs; translucent/composited backgrounds and every chart color have not been exhaustively measured.

### FE-005 — Non-JSON API failure surfaces an unhelpful parsing error

- **Severity:** Medium. **Component:** Shared API client.
- **Reproduce:** Return plain text/HTML from a failed API request; or malformed JSON with successful status.
- **Expected:** Actionable failure; successful malformed response must not be accepted as usable data.
- **Actual before fix:** Unconditional JSON parsing produced a parsing exception.
- **Fix:** Parse response text defensively and throw an ApiError with retry guidance while preserving status.
- **Verification:** Two focused automated cases pass for plain-text 500 and malformed 200 responses. This was a code-driven robustness finding with mocked response bodies, not a failure induced on the live service. Fixed.

### FE-006 — Server-side form errors lack persistent field-specific association

- **Severity:** Medium. **Component:** Mutation forms / global toast feedback.
- **Reproduce:** Edit an expense below its linked refund amount; submit and wait for toast expiry.
- **Expected:** Error remains associated with the affected field until corrected, with accessible description; five-second toast may still disappear as requested.
- **Actual:** Server error is communicated through the global toast; no persistent field-specific explanation was observed.
- **Recommendation:** Retain an inline error with aria-describedby/aria-invalid after server validation failure without extending the requested toast duration. Remaining follow-up; invalid mutation itself was correctly rejected.

### FE-007 — Filter refresh provides limited pending feedback

- **Severity:** Low. **Component:** History / ledger filtered lists.
- **Reproduce:** Change filters while existing rows are present; observe immediately before response resolves.
- **Expected:** Visible busy/updating indication while preserving usable existing content.
- **Actual:** Previous rows may remain briefly while the updated result is pending; no obvious refresh indicator was observed.
- **Recommendation:** Add lightweight busy feedback and aria-busy to result region. Remaining polish item; final filter results and pagination were correct.

## Accessibility findings

- Initial route inspection found one primary heading per product page, no nameless buttons, no unlabelled inspected form controls, and no broken image references.
- Mobile drawer keyboard test: Shift+Tab wrapped to Settings; Escape dismissed the drawer. Desktop collapse/navigation remained usable.
- Native input validation and server validation both blocked invalid financial submissions. Calendar controls were exercised by clicks rather than synthetic date-field assignment.
- Contrast issue FE-004 was corrected for measured text pairs. The [WCAG contrast guidance](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) includes placeholder text. No claim of complete WCAG conformance is made.
- Full keyboard traversal of every modal, chart interaction and date-picker state, real VoiceOver/NVDA output, zoom/reflow at 200–400%, and all translucent-background contrast combinations remain unverified. The [WCAG target-size guidance](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html) uses minimum size/spacing exceptions; a recommended 44px target is not automatically an AA failure.
- FE-006 is the main outstanding accessible-feedback improvement.

## Console, networking and runtime observations

Final captured browser warning/error log was empty. No hydration errors, React exceptions, broken icons or missing assets were observed during the final populated sweep. The deliberate backend outage and invalid-input requests produced expected failures; these are not unexplained production network errors. This is a bounded console capture, not a permanent monitor or complete network archive.

Tooling warnings remain: Node unit-test imports emit MODULE_TYPELESS_PACKAGE_JSON, and FastAPI TestClient emits a Starlette/httpx deprecation warning. Neither failed the checks; these are tooling maintenance warnings, not browser console defects. Package-wide module behavior was not changed solely to suppress the warning.

## Performance observations

The large dataset remained usable through search, filters and pagination; chart containers rendered without observed page overflow. Local warm HTTP timings below were measured with five requests per endpoint. They measure server response only, not browser rendering or user-perceived loading.

| Endpoint | Median ms | Maximum ms | Response bytes |
| --- | ---: | ---: | ---: |
| `/dashboard` | 4.37 | 63.8 | 23753 |
| `/history` | 1.66 | 2.81 | 24998 |
| `/analytics` | 1.29 | 1.36 | 23407 |
| `/api/v1/dashboard?month=2026-11` | 27.7 | 99.65 | 1697 |
| `/api/v1/expenses` | 8.81 | 9.2 | 4778 |
| `/api/v1/savings/transactions` | 25.11 | 44.58 | 3470 |

The browser performance API was unavailable through the available inspection surface. Core Web Vitals, layout-shift scores, CPU/heap profiles, memory leaks, precise React re-render counts, throttled networks and sustained stress were **not measured**. No quantitative claims about them are justified. Native confirmation automation stalls are test-driver limitations and are not frontend performance measurements.

## Remaining verification gaps

| ID | Area | Severity / status | Reproduction / next check |
| --- | --- | --- | --- |
| QA-001 | Native confirmation branches | Medium verification gap | On isolated fixtures, exercise accept/cancel for subscription cancellation/deletion, linked-refund deletion, duplicate overrides and negative-balance confirmation. Driver intermittently stalled and did not reliably expose dialogs. Do not mark these UI branches passed from backend tests. |
| QA-002 | Restore error-copy patch | Low verification gap | Repeat invalid restore on patched build and verify friendly toast; valid restore and file reset were retested. |
| QA-003 | Assistive technology / browsers | Medium verification gap | Run VoiceOver/NVDA, complete keyboard-only traversal, Safari/Firefox and physical mobile checks. |
| QA-004 | Performance profiling | Low verification gap | Measure browser render/Web Vitals and heap with browser tooling supporting those metrics. |
| QA-005 | Chart interactions / every state | Low verification gap | Exercise every chart tooltip/keyboard state, all modal breakpoints and every repeated CRUD action. Populated chart rendering alone does not prove every interaction. |

No critical unresolved defect was demonstrated in the tested financial paths. FE-006 and FE-007 remain recommended improvements; QA gaps require focused follow-up before calling the entire frontend exhaustively verified. Authentication, role controls and cloud synchronization remain out of scope by product design.

## Reproduction and regression commands

From the existing project folder:

```sh
docker compose exec -T -e TEST_DATABASE_URL=postgresql+psycopg://tracker:tracker@db:5432/tracker_test backend python -m pytest -q
cd frontend
npm test
npm run typecheck
npm run format:check
```

The test database must be disposable and end in `_test`; never point test fixtures at the live database. Final frontend source includes the recovery, restore reset, friendly restore validation, API parsing and contrast fixes. No heavy dependency or decorative asset was introduced.

## Recorded case log

Initial FAIL rows below are preserved historical findings; see FE-001/002/003 and R01–R03 for disposition. They do not all represent unresolved defects.

| Case | Scenario | Recorded result | Evidence |
| --- | --- | --- | --- |
| F01 | Workspace recovery after initial connection failure | FAIL | Shared settings remained unavailable after page retry. |
| F02 | Hard reload recovers workspace | PASS | Form loaded after reload. |
| F03 | Create confirmed stipend | PASS | Created via real UI/calendar controls. |
| F04 | Stipend allocation on dashboard | PASS | October actual receipt funded November. |
| F05 | Reject zero expense | PASS | Minimum validation blocked save. |
| F06 | Mixed regular/savings batch | PASS | Both rows saved atomically. |
| F07 | Successful batch resets form | PASS | Returned to one empty row. |
| F08 | Savings absent from expense history | PASS | Regular history contained only regular entry. |
| F09 | Savings dedicated ledger | PASS | Savings debit and running balance visible. |
| F10 | History next page | PASS | Page 2 rendered. |
| F11 | History previous page | PASS | Returned to page 1. |
| F12 | Exact history search | PASS | Found one record among 1018. |
| F13 | Partial refund | PASS | Original/refunded/net updated. |
| F14 | Excessive refund validation | PASS | 101 rejected with 100 refundable. |
| F15 | Refund draft cancel | PASS | Draft discarded without changing record. |
| F16 | Backend validation displayed | PASS | Expense below refund total rejected in toast. |
| F17 | Expense edit | PASS | Original amount updated to 200. |
| F18 | Category filter | PASS | Transport returned 201 records. |
| F19 | Combined payment/category filters | PASS | Transport/Cash returned 67. |
| F20 | Combined date filters | PASS | December range returned 16 matching dated rows. |
| F21 | No-result search | PASS | Empty state displayed. |
| F22 | Clear all filters | PASS | All filter inputs reset. |
| F23 | Ledger pagination | PASS | Second page displayed. |
| F24 | Ledger last page | PASS | Next disabled on last page. |
| F25 | Credit/source filters | PASS | Credit/Bonus returned 10 and reset page. |
| F26 | Create savings credit | PASS | Gift 1000 saved. |
| F27 | Edit savings credit | PASS | Gift changed to 1200. |
| F28 | Download backup | PASS | Browser downloaded real JSON snapshot. |
| F29 | Upload backup and confirmation gating | PASS | File selected and RESTORE enabled button. |
| F30 | Restore valid backup | PASS | Restore completed and confirmation cleared; native prompt not independently inspected. |
| F31 | Safety backup listing | PASS | Safety file appeared after restore. |
| F32 | File input reset after restore | FAIL | DOM filename persisted after state cleared. |
| F33 | Invalid backup rejection | PASS | Invalid schema rejected; no extra safety snapshot. |
| U01 | Friendly invalid-backup feedback | FAIL | Technical Pydantic message exposed. |
| F34 | Goal ordering validation | PASS | Stretch below minimum blocked. |
| F35 | Preferences persist after reload | PASS | Reopened Settings showed 35/55, Cash, Dark. |
| F36 | Default payment method | PASS | New expense used Cash. |
| F37 | Subscription first-payment choices/preview | PASS | Radio options worked; Jan 31 previewed March 2. |
| F38 | Create subscription | PASS | Real subscription saved. |
| F39 | Subscription next renewal | PASS | Next Apr 1; initial Not recorded. |
| F40 | Pause subscription | PASS | Resume action appeared. |
| F41 | Resume subscription | PASS | Active status restored. |
| F42 | Subscription future-price edit | PASS | Price changed to 399. |
| F43 | Native cancel/delete confirmation branches | BLOCKED | Driver timed out; final outcome not yet verified. |
| E01 | Empty Dashboard route | PASS | Expected heading and empty-state presentation inspected. |
| E02 | Empty Add Expense route | PASS | Expected heading and empty-state presentation inspected. |
| E03 | Empty Calendar route | PASS | Expected heading and empty-state presentation inspected. |
| E04 | Empty Analytics route | PASS | Expected heading and empty-state presentation inspected. |
| E05 | Empty Savings route | PASS | Expected heading and empty-state presentation inspected. |
| E06 | Empty Savings Transactions route | PASS | Expected heading and empty-state presentation inspected. |
| E07 | Empty Subscriptions route | PASS | Expected heading and empty-state presentation inspected. |
| E08 | Empty Stipends route | PASS | Expected heading and empty-state presentation inspected. |
| E09 | Empty Expense History route | PASS | Expected heading and empty-state presentation inspected. |
| E10 | Empty Settings route | PASS | Expected heading and empty-state presentation inspected. |
| R01 | Shared retry appears during startup outage | PASS | Reconnect workspace visible. |
| R02 | Workspace recovery without reload | PASS | Reconnect restored shared settings and functional expense form. |
| F44 | Calendar date drilldown | PASS | Clicking day 10 displayed its regular expenses. |
| F45 | Clean browser back/forward | PASS | Returned between Add Expense and Calendar. |
| F46 | Unknown route and recovery link | PASS | 404 UI and dashboard return worked. |
| R03 | File input reset after repeated restore | PASS | Post-restore DOM file value verified in final evidence. |
| F47 | Root URL redirects to dashboard | PASS | Root navigation displayed dashboard. |
| F48 | Desktop sidebar collapse | PASS | Sidebar toggle accepted and collapsed navigation remained accessible. |
| A02 | Mobile drawer keyboard trap and Escape | PASS | Shift+Tab wrapped to Settings and Escape dismissed drawer. |

Machine-readable details are supplied in `docs/frontend-audit-evidence.json`. Screenshot data and fixture identities are synthetic QA data.
