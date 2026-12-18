import test from "node:test";
import assert from "node:assert/strict";
import { environmentBadge } from "../src/components/layouts/environment.ts";

test("environment badge stays hidden for production", () => {
  assert.equal(environmentBadge("production"), null);
  assert.equal(environmentBadge(undefined), null);
});

test("environment badge labels development and test workspaces", () => {
  assert.deepEqual(environmentBadge("development"), {
    label: "DEVELOPMENT",
    detail: "Safe development data",
    tone: "development",
  });
  assert.deepEqual(environmentBadge("test"), {
    label: "TEST ENVIRONMENT",
    detail: "Testing data only",
    tone: "test",
  });
});
