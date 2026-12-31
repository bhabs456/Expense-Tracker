import test from "node:test";
import assert from "node:assert/strict";
import {
  addMonths,
  budgetName,
  canUseNextBudget,
  renewalAfter,
} from "../src/utils/budget.ts";

test("Next month's budget is offered only while its stipend window is open", () => {
  const windows = [{ start: "2027-01-29", end: "2027-01-31" }];
  assert.equal(canUseNextBudget(windows, "2027-01-28"), false);
  assert.equal(canUseNextBudget(windows, "2027-01-29"), true);
  assert.equal(canUseNextBudget(windows, "2027-01-31"), true);
  assert.equal(canUseNextBudget(windows, "2027-02-01"), false);
  assert.equal(canUseNextBudget(undefined, "2027-01-29"), false);
});

test("Budget names cross the year end", () => {
  assert.equal(budgetName("2026-12-31"), "December");
  assert.equal(budgetName("2026-12-31", 1), "January");
});

test("Renewal previews keep the payment day across short months", () => {
  assert.equal(addMonths("2026-12-31", 2), "2027-02-28");
  assert.equal(addMonths("2027-12-31", 2), "2028-02-29");
  assert.equal(addMonths("", 1), "");
  assert.equal(renewalAfter("2027-01-31", "2027-02-28", 1), "2027-03-31");
  assert.equal(renewalAfter("2026-11-05", "2026-11-22", 1), "2026-12-22");
});
