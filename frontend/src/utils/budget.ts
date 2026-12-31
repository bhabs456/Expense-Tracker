import type { BudgetWindow } from "@/types/finance";

/** Days when the stipend for next month's budget has already arrived. */
export const canUseNextBudget = (
  windows: BudgetWindow[] | undefined,
  day: string,
) => Boolean(windows?.some((w) => w.start <= day && day <= w.end));

/** "2026-12-31" and 1 → "January". */
export function budgetName(value: string, offset = 0) {
  const [year, month] = value.split("-").map(Number);
  return new Intl.DateTimeFormat("en-IN", {
    month: "long",
    timeZone: "UTC",
  }).format(new Date(Date.UTC(year, month - 1 + offset, 1)));
}

/** The same day some months later, or the last day of a shorter month. */
export function addMonths(value: string, count: number, anchorDay?: number) {
  const [year, month, day] = value.split("-").map(Number);
  if (!year || !month || !day) return "";
  const last = new Date(Date.UTC(year, month + count, 0)).getUTCDate();
  return new Date(
    Date.UTC(year, month - 1 + count, Math.min(anchorDay ?? day, last)),
  )
    .toISOString()
    .slice(0, 10);
}

/** The renewal after the first scheduled one, matching the backend's rule. */
export function renewalAfter(start: string, first: string, months: number) {
  const followsStart = first === addMonths(start, months);
  return addMonths(
    first,
    months,
    Number((followsStart ? start : first).slice(8)),
  );
}
