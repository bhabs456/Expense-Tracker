"use client";

import { useState } from "react";
import { Luggage, Plus, Pencil, Archive, Trash2 } from "lucide-react";
import { useResource } from "@/hooks/useResource";
import { useMutation } from "@/hooks/useMutation";
import { tripService } from "../services/tripService";
import { TripEditor } from "./TripEditor";
import {
  Empty,
  ErrorState,
  Loading,
  PageHeader,
} from "@/components/ui/Primitives";
import { money } from "@/utils/format";
import type { Trip } from "@/types/finance";

export function TripsPage() {
  const { data, loading, error, reload } = useResource(tripService.list);
  const { run, busy } = useMutation();
  const [editor, setEditor] = useState<{ trip?: Trip } | null>(null);
  if (loading) return <Loading />;
  if (error) return <ErrorState message={error} retry={reload} />;
  return (
    <>
      <PageHeader
        title="Trips"
        description="Plan journeys and view the records pinned to them."
      >
        <button className="primary" onClick={() => setEditor({})}>
          <Plus size={17} /> Create trip
        </button>
      </PageHeader>
      {!data?.length ? (
        <section className="panel">
          <Empty text="Create your first trip to start pinning expenses." />
          <div style={{ textAlign: "center", paddingBottom: 24 }}>
            <button className="primary" onClick={() => setEditor({})}>
              <Luggage size={17} /> Create your first trip
            </button>
          </div>
        </section>
      ) : (
        <div className="trip-grid">
          {data.map((trip) => (
            <section className="panel trip-card" key={trip.id}>
              <div className="trip-card-header">
                <h2>
                  <Luggage size={18} /> {trip.name}
                </h2>
                <span className={`trip-status status-${trip.status}`}>
                  {trip.status}
                </span>
              </div>
              <div className="trip-card-meta">
                {trip.destination && (
                  <p className="trip-destination">{trip.destination}</p>
                )}
                <p className="trip-dates">
                  {trip.start_date}
                  {trip.end_date ? ` — ${trip.end_date}` : ""}
                </p>
              </div>
              <div className="trip-card-summary">
                <div className="trip-card-stat">
                  <small>Net spent</small>
                  <b>{money(trip.net_trip_cost)}</b>
                </div>
                <div className="trip-card-stat">
                  <small>Records</small>
                  <b>{trip.linked_record_count}</b>
                </div>
              </div>
              {trip.budget !== null && (
                <div className="trip-budget">
                  <p>
                    Budget {money(trip.budget)} ·{" "}
                    {Number(trip.budget_remaining) < 0
                      ? `${money(trip.over_budget_amount)} over`
                      : `${money(trip.budget_remaining ?? 0)} remaining`}
                  </p>
                  <Progress value={trip.net_trip_cost} budget={trip.budget} />
                </div>
              )}
              <div className="trip-card-actions">
                <a className="button-link" href={`/trips/${trip.id}`}>
                  Open
                </a>
                <button
                  aria-label="Edit trip"
                  onClick={() => setEditor({ trip })}
                >
                  <Pencil size={15} />
                </button>
                <button
                  aria-label="Archive trip"
                  disabled={busy}
                  onClick={() =>
                    run(
                      () =>
                        tripService.update(trip.id, {
                          ...trip,
                          status: "archived",
                        }),
                      "Trip archived",
                    )
                  }
                >
                  <Archive size={15} />
                </button>
                <button
                  aria-label="Delete trip"
                  disabled={busy}
                  onClick={() => {
                    if (
                      window.confirm(
                        "Delete this Trip and unpin all linked records? Financial records will be retained.",
                      )
                    ) {
                      run(() => tripService.remove(trip.id), "Trip deleted");
                    }
                  }}
                >
                  <Trash2 size={15} />
                </button>
              </div>
            </section>
          ))}
        </div>
      )}
      {editor && (
        <TripEditor
          trip={editor.trip}
          onClose={() => {
            setEditor(null);
            reload();
          }}
        />
      )}
    </>
  );
}

function Progress({
  value,
  budget,
}: {
  value: string | number;
  budget: string | number;
}) {
  const percent =
    Number(budget) > 0
      ? Math.min(100, (Number(value) / Number(budget)) * 100)
      : 0;
  return (
    <div className="progress">
      <i style={{ width: `${percent}%` }} />
    </div>
  );
}
