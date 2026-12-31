import type { Subscription } from "@/types/finance";

const rank = (s: Pick<Subscription, "status" | "inactive">) =>
  s.status === "canceled" ? 3 : s.inactive ? 2 : s.status === "paused" ? 1 : 0;

/** Running plans first, keeping the existing order within each group. */
export const sortSubscriptions = <
  T extends Pick<Subscription, "status" | "inactive">,
>(
  rows: T[],
) => [...rows].sort((a, b) => rank(a) - rank(b));
