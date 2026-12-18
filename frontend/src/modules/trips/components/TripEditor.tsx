"use client";

import { useState } from "react";
import { AmountInput } from "@/components/ui/AmountInput";
import { DatePicker } from "@/components/ui/DatePicker";
import { Dialog } from "@/components/ui/Dialog";
import { Field } from "@/components/ui/Primitives";
import { useMutation } from "@/hooks/useMutation";
import { tripService } from "../services/tripService";
import type { Trip, TripInput, TripStatus } from "@/types/finance";

export function TripEditor({
  trip,
  onClose,
}: {
  trip?: Trip;
  onClose: () => void;
}) {
  const { run, busy } = useMutation();
  const [dirty, setDirty] = useState(false);
  const [value, setValue] = useState<TripInput>({
    name: trip?.name || "",
    destination: trip?.destination || "",
    start_date: trip?.start_date || "",
    end_date: trip?.end_date || null,
    budget: trip?.budget || null,
    notes: trip?.notes || "",
    status: trip?.status || "planned",
  });
  const change = <K extends keyof TripInput>(key: K, next: TripInput[K]) => {
    setValue((current) => ({ ...current, [key]: next }));
    setDirty(true);
  };
  return (
    <Dialog
      title={trip ? "Edit trip" : "Create trip"}
      onClose={onClose}
      dirty={dirty}
    >
      <form
        onSubmit={async (event) => {
          event.preventDefault();
          if (
            await run(
              () =>
                trip
                  ? tripService.update(trip.id, value)
                  : tripService.create(value),
              trip ? "Trip updated" : "Trip created",
            )
          )
            onClose();
        }}
      >
        <div className="form-grid">
          <Field label="Trip name">
            <input
              required
              maxLength={100}
              value={value.name}
              onChange={(event) => change("name", event.target.value)}
            />
          </Field>
          <Field label="Destination">
            <input
              maxLength={200}
              value={value.destination}
              onChange={(event) => change("destination", event.target.value)}
            />
          </Field>
          <Field label="Start date">
            <DatePicker
              required
              mode="date"
              value={value.start_date}
              onValueChange={(next) => change("start_date", next)}
            />
          </Field>
          <Field label="End date">
            <DatePicker
              mode="date"
              min={value.start_date}
              value={value.end_date || ""}
              onValueChange={(next) => change("end_date", next || null)}
            />
          </Field>
          <Field label="Budget (₹)">
            <AmountInput
              min="0"
              step="0.01"
              placeholder="Optional"
              value={value.budget ?? ""}
              onValueChange={(next) =>
                change("budget", next === "" ? null : next)
              }
            />
          </Field>
          <Field label="Status">
            <select
              value={value.status}
              onChange={(event) =>
                change("status", event.target.value as TripStatus)
              }
            >
              <option value="planned">Planned</option>
              <option value="active">Active</option>
              <option value="completed">Completed</option>
              <option value="archived">Archived</option>
            </select>
          </Field>
          <div className="trip-editor-notes">
            <Field label="Notes">
              <textarea
                maxLength={2000}
                value={value.notes}
                onChange={(event) => change("notes", event.target.value)}
              />
            </Field>
          </div>
        </div>
        <div className="form-footer">
          <button type="button" onClick={onClose}>
            Cancel
          </button>
          <button className="primary" disabled={busy} type="submit">
            {trip ? "Save trip" : "Create trip"}
          </button>
        </div>
      </form>
    </Dialog>
  );
}
