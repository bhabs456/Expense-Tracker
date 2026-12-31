# Subscription renewals

## Current rule — 31 December 2026

Renewals fall on the same date every 1, 3, 6, 9 or 12 months. Shorter months use their last day: a plan paid on 31 December renews on 31 January, 28 February and 31 March. This replaces the 30-day cycles described below, which could skip a month or charge twice in one.

- **Changeover:** charges already recorded stay as they are. A default 30-day renewal that had not been charged moved to the calendar date. Dates you chose yourself did not move. A calendar date less than half a cycle after the last processed charge is skipped, so nothing is charged twice.
- **Inactive:** a one-cycle plan stays Active through its paid-until date and is shown as Inactive from the next day. This is worked out from its records; the saved status does not change. Turning off One billing cycle makes it run again.
- **Next month's budget:** a plan whose first payment used next month's budget keeps doing so when a renewal falls in the month-end window (see `savings-rules.md`). If the renewal is recorded before that stipend is confirmed, confirming the stipend moves it.
- Backup format version 7 stores the budget choice. Versions 1 to 6 restore with the choice off and the same renewal-date conversion.

---

*History: the earlier 30-day rule.*

# Subscription billing dates — 1 November 2026

Implemented and running locally. Renewals remain every 30 days, not the same calendar day each month.

## New setup

**Not paid yet:** enter the next payment date. No expense is recorded just for adding the subscription. The first expense is dated on the selected due date, with later charges every 30 days. Due-today payments are recorded immediately, once. Due dates catch up when the local app runs; nothing connects to or pays the provider.

Example: added 1 November, next payment 22 November → expenses on 22 November, 22 December, 21 January, 20 February.

**Already paid:** select the actual payment date, defaulting to today. An expense is recorded/linked on that date. The next payment defaults to actual payment date + 30 days and may be edited during setup. From the chosen next date, renewals continue every 30 days. Duplicate matching requires selection of the existing expense rather than adding it twice.

The former creation form's Tracking start date and Not paid / not recorded wording have been replaced with explicit Payment date and Next payment date controls. Cards show the first payment's status/date, first scheduled charge and next charge. Existing subscriptions keep their schedules; editing them does not silently re-anchor billing dates.

## Persistence and compatibility

Migration 0002 adds first_billing_date and backfills existing subscriptions with start_date + 30 days. Financial amounts, historical expenses/refunds, ledger records and stipend records are unchanged. Existing occurrence tombstones and skipped periods remain effective. The legacy API path without the new field preserves its original skipped-initial-payment behavior for older clients.

New JSON backups use format version 2. Version-1 backups remain accepted, with their old schedule recovered as start_date + 30 days. A pre-upgrade backup and a fresh post-upgrade backup were both saved and validated locally. Migration 0002 completed successfully in the main database.

## Verification

- 45 backend tests passed against disposable PostgreSQL, including seven new cases: upcoming-date schedules, actual paid date plus edited next date, due-today idempotence, invalid dates, first-charge tombstone retention, version-2 backup round trip, and version-1 schedule preservation.
- Four frontend tests, TypeScript, formatting, Python syntax checks and Docker production builds passed.
- Existing QA subscriptions migrated without changes to prior fields; their first scheduled date became start_date + 30 days. A second upgrade was idempotent.
- Browser on a controlled QA clock: created a synthetic YT Premium record on 1 November, selected 22 November, verified no matching expense existed on entry; advanced only QA to 22 November and saw exactly one expense dated 22 November and next charge 22 December.
- Browser paid flow on controlled 10 November: chose actual payment date 5 November; default next date became 5 December; changed next date to 22 November; saved; verified the initial expense was dated 5 November and next charge remained 22 November.
- Both form modes fit at 375, 768 and 1440 pixels (six layout checks), with no document/modal horizontal overflow. Captured console warning/error log was empty.
- Main financial data fingerprints matched before/after, excluding the newly added scheduling column. One existing stipend and all prior financial fields were preserved. QA data was kept separate.
- Earlier native-confirmation, independent-browser, screen-reader and profiling limitations still apply. Backend deletion/tombstone coverage does not close those browser-verification gaps.

The updated code and migration are included in the refreshed source archive. This update has not been pushed to GitHub as part of this request.
