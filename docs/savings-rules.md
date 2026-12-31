# Month-end savings, categories and calendar update

Implemented locally on 1 November 2026.

## Agreed financial behavior

The monthly spending budget comes from the confirmed stipend for the preceding earning month. The savings aim is a target only: it is not reserved, deducted or transferred upfront. Current-month budget minus net regular expenses remains projected savings until the month closes. On the first day of the next month, the entire actual leftover counts toward available accumulated savings exactly once, including any amount above the aim. It does not become next month's spending budget.

For example: ₹20,000 budget − ₹8,000 regular spending = ₹12,000 saved, even with a ₹10,000 aim. The total is ₹12,000, not ₹22,000 and not ₹2,000. Reopening the app or changing the goal does not add it again.

Available savings = completed-month budget leftovers + direct savings credits − savings-funded purchases. Savings-funded purchases never increase regular spending or reduce the monthly budget. Later edits and refunds recalculate the original expense month.

The existing core calculation already followed this rule. This update preserves it, adds an explicit API/UI balance breakdown and next availability date, improves dashboard/analytics/settings descriptions, and adds regression coverage for the exact agreed example. Balances remain derived from source financial records; no duplicate automatic transfer records are inserted. No schema migration or bulk rewrite of financial history is required.

Side-income allocation into the spending budget remains a separate, unfinalized decision. Direct savings ledger credits continue to work as before.

## Categories

- Transport: Public Transport, Metro, Fuel, Taxi, Other.
- Food & Drinks: Groceries, Food & Drinks. The optional None selection remains available.
- Older Meals/Snacks/Drinks inputs and backup records are accepted and normalized to Food & Drinks when saved/restored. Existing stored history is not bulk-rewritten. Editors select the corresponding new option for old food records.

## Calendar

The Calendar page can browse future months from the November 2026 tracking start. This separates read-only month browsing from expense-entry validation, which still disallows future-dated transactions. Months before tracking start remain unavailable. Dashboard and Analytics reporting selectors remain bounded to the current month.

## Validation

- 38 backend tests passed against disposable PostgreSQL. Five new cases cover category choices and persistence, the exact month-end example with no double counting or goal deduction, separate savings credits/purchases/refunds, legacy food backup restoration, and future calendar browsing without future transaction entry.
- Four frontend tests passed; TypeScript, source formatting, Python syntax checks and Docker production builds passed.
- Browser: selected Food & Drinks subcategory; changed category to Transport; selected Metro; saved a synthetic ₹45 Metro expense in the isolated QA database and found it in history.
- Browser: a legacy Meals fixture opened with Food & Drinks selected in the editor without saving a personal record.
- Browser: selected April 2027 in the QA calendar (controlled QA date 15 March 2027), then day 15; received an empty, valid day view. On the deployed main app, selected December 2026 while the actual date was 1 November 2026.
- 36 responsive/theme samples passed across Savings, Calendar, Add Expense, Dashboard, Analytics and Settings at 375/768/1440 pixels in light/dark themes. No document-level overflow. Captured console warning/error logs were empty.
- Main database fingerprints before/after matched. Personal records and preferences were unchanged. QA services were stopped after verification; the main app remains running on port 3000.
- Earlier audit limits on native confirmations, independent browsers, screen readers and detailed profiling still apply. This feature check does not supersede those gaps.

## Files involved

Backend catalog, validation/backup compatibility, computed savings summary and focused financial tests. Frontend shared expense/month inputs, savings breakdown, dashboard/analytics/settings text and Calendar month browsing.

The update is in the running local app and refreshed source archive. It has not been pushed to GitHub as part of this change.

## Month-end purchases from the new stipend — 31 December 2026

The stipend arrives on the last working day of its earning month and funds the following month. A purchase made after it arrives can be paid from either budget:

| Purchase on 31 December | Date shown | Counts in |
|---|---|---|
| Default | 31 December | December |
| Marked as paid from January's budget | 31 December | January |

- The choice is available for purchase dates from the confirmed stipend's received date to the end of its earning month. If it arrives on Friday 29 January, that covers 29 to 31 January. No holiday calendar is needed. A stipend received after its earning month offers no choice.
- It depends on the purchase date, so it still works when the expense is entered later.
- Budget, spending, categories and monthly savings follow the budget month. History, Calendar, weekly totals, today's spending and Trips follow the real date. Refunds return to the budget that paid.
- Savings-funded purchases and savings credits do not use a monthly budget, so they have no choice.
- Changing or deleting the stipend later does not alter choices already saved.
