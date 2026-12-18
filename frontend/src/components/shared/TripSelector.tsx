"use client";

import { useResource } from "@/hooks/useResource";
import { tripService } from "@/modules/trips/services/tripService";
import { Field } from "@/components/ui/Primitives";

export function TripSelector({
  value,
  onChange,
}: {
  value: number | null | undefined;
  onChange: (tripId: number | null) => void;
}) {
  const { data } = useResource(tripService.list);
  return (
    <Field label="Trip">
      <select
        value={value ?? ""}
        onChange={(event) =>
          onChange(event.target.value ? Number(event.target.value) : null)
        }
      >
        <option value="">No Trip</option>
        {data?.map((trip) => (
          <option key={trip.id} value={trip.id}>
            {trip.name}
          </option>
        ))}
      </select>
    </Field>
  );
}
