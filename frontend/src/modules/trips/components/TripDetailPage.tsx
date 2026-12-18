"use client";

import { useState } from "react";
import { useParams } from "next/navigation";
import { Pencil } from "lucide-react";
import { useResource } from "@/hooks/useResource";
import { tripService } from "../services/tripService";
import { TripEditor } from "./TripEditor";
import { CategoryChart } from "@/components/shared/Charts";
import {
  Empty,
  ErrorState,
  Loading,
  PageHeader,
} from "@/components/ui/Primitives";
import { money } from "@/utils/format";

export function TripDetailPage() {
  const params = useParams<{ id: string }>();
  const id = Number(params.id);
  const { data, loading, error, reload } = useResource(() =>
    tripService.transactions(id, { page: 1 }),
  );
  const [editor, setEditor] = useState(false);
  if (loading) return <Loading />;
  if (error) return <ErrorState message={error} retry={reload} />;
  const trip = data?.summary;
  if (!trip) return <Empty />;
  return (
    <>
      <PageHeader
        title={trip.name}
        description={[
          trip.destination,
          `${trip.start_date}${trip.end_date ? ` — ${trip.end_date}` : ""}`,
        ]
          .filter(Boolean)
          .join(" · ")}
      >
        <button onClick={() => setEditor(true)}>
          <Pencil size={16} /> Edit trip
        </button>
      </PageHeader>
      <section className="stat-grid trip-detail-summary">
        <div className="stat-card">
          <small>Net trip cost</small>
          <b>{money(trip.net_trip_cost)}</b>
        </div>
        <div className="stat-card">
          <small>Regular spending</small>
          <b>{money(trip.net_regular_spending)}</b>
        </div>
        <div className="stat-card">
          <small>Savings-funded</small>
          <b>{money(trip.net_savings_funded_spending)}</b>
        </div>
        <div className="stat-card">
          <small>Refunds</small>
          <b>{money(trip.refund_total)}</b>
        </div>
        {trip.budget !== null && (
          <div className="stat-card">
            <small>
              {Number(trip.budget_remaining) < 0
                ? "Over budget"
                : "Budget remaining"}
            </small>
            <b>
              {Number(trip.budget_remaining) < 0
                ? money(trip.over_budget_amount)
                : money(trip.budget_remaining ?? 0)}
            </b>
          </div>
        )}
      </section>
      <section className="panel trip-detail-panel">
        <div className="panel-heading">
          <h2>Category breakdown</h2>
        </div>
        <CategoryChart rows={trip.category_totals} />
      </section>
      <section className="panel trip-detail-panel trip-transactions-panel">
        <div className="panel-heading trip-transactions-header">
          <h2>Linked transactions</h2>
          <div className="trip-transaction-actions">
            <a className="button-link" href={`/add-expense?tripId=${trip.id}`}>
              Add trip expense
            </a>
            <a
              className="button-link"
              href={`/savings-transactions?tripId=${trip.id}`}
            >
              Add savings-funded purchase
            </a>
          </div>
        </div>
        {!data?.items.length ? (
          <Empty text="No transactions are pinned to this Trip." />
        ) : (
          <div className="table-scroll">
            <table>
              <thead>
                <tr>
                  <th>Date</th>
                  <th>Description</th>
                  <th>Category</th>
                  <th>Payment</th>
                  <th>Funding</th>
                  <th>Amount</th>
                </tr>
              </thead>
              <tbody>
                {data.items.map((row) => (
                  <tr key={`${row.kind}-${row.id}`}>
                    <td>{row.date}</td>
                    <td>
                      {row.notes || "—"}
                      {row.kind === "savings" ? " · Savings debit" : ""}
                    </td>
                    <td>
                      {row.category}
                      <small>{row.subcategory}</small>
                    </td>
                    <td>{row.payment_method}</td>
                    <td>
                      <span
                        className={
                          row.funding_source === "Savings-funded"
                            ? "trip-status"
                            : ""
                        }
                      >
                        {row.funding_source}
                      </span>
                    </td>
                    <td>
                      <b>
                        {money(
                          row.kind === "expense"
                            ? (row.net_amount ?? row.amount)
                            : row.amount,
                        )}
                      </b>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
      {editor && (
        <TripEditor
          trip={trip}
          onClose={() => {
            setEditor(false);
            reload();
          }}
        />
      )}
    </>
  );
}
