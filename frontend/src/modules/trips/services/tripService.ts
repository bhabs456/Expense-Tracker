import { request } from "@/services/api";
import { query } from "@/utils/format";
import type {
  Paginated,
  Trip,
  TripInput,
  TripTransaction,
} from "@/types/finance";

export const tripService = {
  list: () => request<Trip[]>("/trips"),
  get: (id: number) => request<Trip>(`/trips/${id}`),
  create: (body: TripInput) => request<Trip>("/trips", "POST", body),
  update: (id: number, body: TripInput) =>
    request<Trip>(`/trips/${id}`, "PATCH", body),
  remove: (id: number) =>
    request<{ deleted: boolean }>(`/trips/${id}?confirm=true`, "DELETE"),
  transactions: (
    id: number,
    filters: {
      search?: string;
      start?: string;
      end?: string;
      category?: string;
      payment_method?: string;
      page?: number;
    },
  ) =>
    request<{
      summary: Trip;
      items: TripTransaction[];
      refunds: unknown[];
      total: number;
      page: number;
      page_size: number;
    }>(`/trips/${id}/transactions?${query(filters)}`),
  analytics: (id: number) => request<Trip>(`/trips/${id}/analytics`),
};
