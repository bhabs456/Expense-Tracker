"use client";
import { Field } from "@/components/ui/Primitives";
import { budgetName } from "@/utils/budget";
export function BudgetChoice({
  date,
  value,
  onChange,
}: {
  date: string;
  value: boolean;
  onChange: (nextMonth: boolean) => void;
}) {
  return (
    <Field label="Paid from">
      <select
        value={value ? "next" : "current"}
        onChange={(e) => onChange(e.target.value === "next")}
      >
        <option value="current">{budgetName(date)} budget</option>
        <option value="next">{budgetName(date, 1)} budget (new stipend)</option>
      </select>
    </Field>
  );
}
