export function tripStatusLabel(status: string): string {
  return status.charAt(0).toUpperCase() + status.slice(1);
}

export function tripBudgetText(
  budget: string | number | null,
  remaining: string | number | null,
  over: string | number,
  money: (value: string | number) => string,
): string {
  if (budget === null) return "No budget";
  if (remaining === null) return "No budget";
  return Number(remaining) < 0
    ? `${money(over)} over budget`
    : `${money(remaining)} remaining`;
}
