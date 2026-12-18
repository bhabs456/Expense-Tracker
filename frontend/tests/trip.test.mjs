import test from "node:test";
import assert from "node:assert/strict";
import { tripStatusLabel, tripBudgetText } from "../src/utils/trip.ts";

test("Trip status and budget formatting remain explicit", () => {
  assert.equal(tripStatusLabel("completed"), "Completed");
  assert.equal(
    tripBudgetText(null, null, 0, (value) => `₹${value}`),
    "No budget",
  );
  assert.equal(
    tripBudgetText(1000, 250, 0, (value) => `₹${value}`),
    "₹250 remaining",
  );
  assert.equal(
    tripBudgetText(1000, -100, 100, (value) => `₹${value}`),
    "₹100 over budget",
  );
});
