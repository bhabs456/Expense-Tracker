import test from "node:test";
import assert from "node:assert/strict";
import { sortSubscriptions } from "../src/utils/subscription.ts";

test("Running subscriptions are listed before finished ones", () => {
  const rows = [
    { id: 1, status: "active", inactive: true },
    { id: 2, status: "canceled", inactive: false },
    { id: 3, status: "active", inactive: false },
    { id: 4, status: "paused", inactive: false },
    { id: 5, status: "active", inactive: false },
  ];
  assert.deepEqual(
    sortSubscriptions(rows).map((r) => r.id),
    [3, 5, 4, 1, 2],
  );
});
