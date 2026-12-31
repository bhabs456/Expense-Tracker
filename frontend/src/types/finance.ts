export type Money = string | number;
export type TransactionType = "credit" | "debit";
export type Theme = "light" | "dark" | "system";
export interface BudgetWindow {
  start: string;
  end: string;
}
export interface Catalog {
  categories: Record<string, string[]>;
  payment_methods: string[];
  savings_sources: string[];
  tracking_start: string;
  today: string;
  next_budget_windows: BudgetWindow[];
}
export interface Preferences {
  id: number;
  minimum_savings_percent: Money;
  stretch_savings_percent: Money;
  default_payment_method: string;
  theme: Theme;
  currency: string;
}
export type PreferencesInput = Omit<Preferences, "id" | "currency">;
export interface ExpenseInput {
  amount: Money;
  date: string;
  category: string;
  subcategory: string;
  payment_method: string;
  notes: string;
  trip_id?: number | null;
  next_month_budget?: boolean;
}
export interface BatchRow extends ExpenseInput {
  savings_funded: boolean;
}
export interface Refund {
  id: number;
  expense_id: number;
  amount: Money;
  date: string;
  notes: string;
}
export interface Expense extends ExpenseInput {
  id: number;
  trip_name?: string | null;
  subscription_id: number | null;
  budget_month: string;
  refunded_amount: Money;
  net_amount: Money;
  refunds: Refund[];
}
export interface SavingsTransaction extends ExpenseInput {
  id: number;
  trip_name?: string | null;
  type: TransactionType;
  running_balance: Money;
}
export interface SavingsInput extends ExpenseInput {
  type: TransactionType;
}
export interface Confirmation {
  confirm_duplicates?: boolean;
  confirm_negative_savings?: boolean;
}
export interface Paginated<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
}
export interface Filters {
  search: string;
  start: string;
  end: string;
  category: string;
  subcategory: string;
  payment_method: string;
  type: string;
  trip_id?: string;
}
export interface CategoryTotal {
  name: string;
  value: Money;
}
export interface MonthlySummary {
  month: string;
  budget: Money;
  spending: Money;
  remaining: Money;
  savings: Money;
  savings_available_on: string;
  stipend_pending: boolean;
  usage_percent: Money;
  categories: CategoryTotal[];
}
export interface WeeklySummary {
  start: string;
  end: string;
  spending: Money;
}
export interface DashboardSummary extends MonthlySummary {
  week: WeeklySummary;
  today_spending: Money;
  paid_from_next_budget: Money;
  recent: Expense[];
  accumulated_savings: Money;
  minimum_goal: Money;
  stretch_goal: Money;
  tracking_open: boolean;
}
export interface SavingsSummary {
  accumulated: Money;
  projected: Money;
  completed_month_savings: Money;
  ledger_credits: Money;
  ledger_debits: Money;
  current_month: MonthlySummary;
  history: MonthlySummary[];
  settings: Preferences;
}
export interface AnalyticsSummary {
  weeks: WeeklySummary[];
  selected: MonthlySummary;
  months: MonthlySummary[];
}
export interface CalendarSummary {
  items: Expense[];
  days: { date: string; total: Money }[];
}
export interface StipendInput {
  earning_month: string;
  expected_amount: Money;
  received_amount: Money;
  received_date: string | null;
  confirmed: boolean;
}
export interface Stipend extends StipendInput {
  id: number;
}
export type BillingMonths = 1 | 3 | 6 | 9 | 12;
export interface SubscriptionInput {
  name: string;
  amount: Money;
  start_date: string;
  category: string;
  subcategory: string;
  payment_method: string;
  first_payment_made: boolean;
  one_cycle: boolean;
  billing_months: BillingMonths;
  first_billing_date: string;
  existing_expense_id: number | null;
  next_month_budget: boolean;
}
export type SubscriptionEdit = Pick<
  SubscriptionInput,
  | "name"
  | "amount"
  | "category"
  | "subcategory"
  | "payment_method"
  | "one_cycle"
>;
export interface Subscription extends SubscriptionEdit {
  id: number;
  start_date: string;
  billing_day: number;
  billing_months: BillingMonths;
  first_billing_date: string;
  first_payment_date: string;
  first_payment_status: "paid" | "not_recorded" | "deleted" | "scheduled";
  status: "active" | "paused" | "canceled";
  next_charge: string | null;
  next_month_budget: boolean;
  inactive: boolean;
  paid_until: string | null;
}
export interface BackupFile {
  name: string;
  bytes: number;
}
export interface RestoreResult {
  restored: boolean;
  safety_backup: string;
  counts: Record<string, number>;
}

export type TripStatus = "planned" | "active" | "completed" | "archived";
export interface TripInput {
  name: string;
  destination: string;
  start_date: string;
  end_date: string | null;
  budget: Money | null;
  notes: string;
  status: TripStatus;
}
export interface Trip extends TripInput {
  id: number;
  regular_expenses_total: Money;
  savings_funded_total: Money;
  refund_total: Money;
  net_regular_spending: Money;
  net_savings_funded_spending: Money;
  net_trip_cost: Money;
  actual_cost: Money;
  total_spent: Money;
  budget_remaining: Money | null;
  over_budget_amount: Money;
  linked_record_count: number;
  category_totals: CategoryTotal[];
  daily_totals: { date: string; value: Money }[];
}
export interface TripTransaction extends ExpenseInput {
  id: number;
  kind: "expense" | "savings";
  funding_source: "Regular" | "Savings-funded";
  type?: TransactionType;
  refunded_amount?: Money;
  refunds?: Refund[];
  net_amount?: Money;
  running_balance?: Money;
}
