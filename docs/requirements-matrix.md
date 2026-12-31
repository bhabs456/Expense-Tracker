# Requirements traceability

All 75 finalized decisions are mapped below. The source answers Q1–66 and Q67–75 are retained alongside this file.

| Decisions | Implemented behavior | Main implementation |
| --- | --- | --- |
| Q1–3 | Dashboard totals, five recent regular expenses, category chart, current/historical month | `frontend/src/modules/dashboard; backend/app/finance.py` |
| Q4–6 | Atomic multirow expense entry, editing/deletion, paid-from-savings option and separate form | `frontend/src/modules/expenses; frontend/src/modules/savings-transactions; backend/app/main.py` |
| Q7–9 | Savings aggregates, actual confirmed stipend receipt, negative-savings warning/override | `frontend/src/modules/savings; backend/app/finance.py; backend/app/main.py` |
| Q10–12 | Clickable calendar with editing/deletion, three charts, November 2026 history boundary | `frontend/src/modules/calendar; frontend/src/modules/analytics; backend/app/finance.py` |
| Q13–15 | Monthly automated charges; future-only price changes | `backend/app/main.py lifespan and subscription endpoints; backend/app/finance.py` |
| Q16–18 | Light/dark themes; minimal flat design; expanded/collapsible sidebar | `frontend/src/components/layouts; frontend/src/app/globals.css` |
| Q19–21 | Search/filter full expense details, backdating, all-or-none validation | `frontend/src/modules/expenses; backend/app/schemas.py; backend/tests/test_finance.py` |
| Q22–24 | Manual backups, offline operation, goal/payment/theme settings | `frontend/src/modules/settings; backend/app/backups.py; compose.yaml` |
| Q25–27 | Pending zero budget, deleted-occurrence tombstones, month-end billing | `backend/app/finance.py; backend/app/main.py; backend/app/models.py` |
| Q28–30 | Late receipt keeps earning-month allocation, overspending allowed, no CSV/Excel V1 | `backend/app/finance.py; frontend/src/modules/dashboard; README.md` |
| Q31–33 | Missed-charge catch-up, no notifications V1, explicit restore confirmation | `backend/app/finance.py; backend/app/backups.py; frontend/src/modules/settings` |
| Q34–36 | Predefined categories, today default with backdating, savings separation supersedes summaries | `backend/app/catalog.py; frontend/src/components/shared/ExpenseFields.tsx; backend/app/finance.py` |
| Q37–39 | Independent per-row dates, 20-row pagination, immediate refresh after mutations | `frontend/src/modules/expenses; frontend/src/hooks/useMutation.ts; backend/app/main.py` |
| Q40–42 | Dedicated savings-ledger sidebar page and CRUD/search/filter; aggregate-only elsewhere | `frontend/src/modules/savings-transactions; frontend/src/components/layouts; backend/app/finance.py` |
| Q43–45 | Dedicated stipends page, automatic month-end savings, historical recalculation | `frontend/src/modules/stipends; backend/app/finance.py` |
| Q46–48 | Bonuses credit savings only; refunds affect original month; reject future expenses | `backend/app/main.py; backend/app/finance.py; backend/app/schemas.py` |
| Q49–51 | Bonus/Gift/Other sources, linked partial refunds, pause/cancel preserve history | `backend/app/catalog.py; backend/app/main.py; frontend/src/modules/subscriptions` |
| Q52–54 | Original/refunded/net columns, subscription tracking floor, actual savings transaction dates | `frontend/src/modules/expenses/components/ExpenseRecords.tsx; backend/app/finance.py; backend/app/schemas.py` |
| Q55–57 | Reject excess refunds, historical running balances, safety backup before replacement | `backend/app/main.py; backend/app/finance.py; backend/app/backups.py` |
| Q58–60 | Explicit initial-payment duplicate matching; subscription deletion preserves history; unsaved warning | `frontend/src/modules/subscriptions; backend/app/main.py; frontend/src/hooks/useUnsavedChanges.ts` |
| Q61–63 | Separate current projection, backdated recalculation, budget warnings at 80/100% | `backend/app/finance.py; frontend/src/modules/dashboard; backend/tests/test_finance.py` |
| Q64–66 | Creation-day billing preference, zero opening savings from November, resume skips paused periods | `backend/app/main.py; backend/app/finance.py; backend/tests/test_finance.py` |
| Q67–69 | Negative savings confirmation, current calendar month, idempotent catch-up | `frontend/src/hooks/useMutation.ts; frontend/src/modules/calendar; backend/app/finance.py` |
| Q70–72 | Editable individual subscription charges, duplicate warning override, manual stipend records | `frontend/src/modules/expenses; frontend/src/modules/stipends; backend/app/main.py` |
| Q73–75 | Linked-refund deletion warning, complete savings filters, focused automated tests | `frontend/src/modules/expenses/components/ExpenseRecords.tsx; frontend/src/modules/savings-transactions; backend/tests/test_finance.py` |

## Explicit implementation interpretations

- Tracking begins November 1, 2026. Before that date the month views select November as the first valid month and expense saving is disabled. Starting November 1, they default to the actual current month.
- Category names/subcategories and payment choices were not enumerated in the source requirements. The fixed catalog supplies common options. Credit sources follow the required Bonus/Gift/Other choices.
- Billing day is the creation day in Asia/Kolkata, as required by Q64. Tracking start is a separate date; the first payment checkbox refers to that tracking start date. Initial excluded payments receive skipped occurrence records.
- Same-day savings transactions are ordered by ID. Completed monthly savings become available on the first day of the following month.
- Cancellation is terminal; create a new subscription if you subscribe again. Pause/resume is reversible.
- Unsaved warnings protect sidebar navigation and tab closure; browser back/forward protection uses the Navigation API when supported.
- Backup metadata is optional in the blueprint and is represented by the files listed in Settings rather than a database table.
- No authentication or notification modules are added: the architecture guideline examples do not override the local, single-user V1 scope.

## Verification scope

Automated backend checks and production builds are executed, not placeholders. Browser-input and screenshot automation was unavailable during this session; visual/responsive and interactive browser sign-off remains a manual check. See verification.md.

## User refinement — 31 October 2026

On 31 December 2026 the user chose calendar-month renewals again, replacing the 30-day rule described next; see `subscription-billing.md`. The 31 October 2026 instruction superseded calendar-month subscription behavior (including original Q14/Q27/Q64 where applicable): renewals are exact 30-day intervals anchored to tracking start, with an explicit paid/not-recorded initial-payment choice. Historical occurrences remain intact. All other financial requirements remain in force. Additional UI changes include Indian-grouped money entry, five-second transient notices, roomier filters/forms, and a floating glass navbar/sidebar.
