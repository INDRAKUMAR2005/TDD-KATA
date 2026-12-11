import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Calendar, MapPin, QrCode, Ticket } from "lucide-react";
import { toast } from "sonner";
import { TicketPassModal } from "../components/TicketPassModal";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { Card } from "../components/ui/Card";
import { EmptyState } from "../components/ui/EmptyState";
import { Modal } from "../components/ui/Modal";
import { Skeleton } from "../components/ui/Skeleton";
import { apiClient, extractApiErrorMessage } from "../lib/apiClient";
import type { BookingItem } from "../types/api";

export function isBookingCancellable(
  booking: BookingItem,
  now: Date = new Date()
): boolean {
  if (booking.status !== "confirmed") return false;
  if (!booking.event) return true;
  return new Date(booking.event.starts_at).getTime() > now.getTime();
}

export function MyBookingsPage() {
  const [cancelTarget, setCancelTarget] = useState<BookingItem | null>(null);
  const [passTarget, setPassTarget] = useState<BookingItem | null>(null);
  const queryClient = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ["bookings", "me"],
    queryFn: async () => {
      const { data: res } = await apiClient.get<{ items: BookingItem[] }>(
        "/bookings/me"
      );
      return res.items;
    },
  });

  const cancelMutation = useMutation({
    mutationFn: async (bookingId: number) => {
      const { data: res } = await apiClient.post<BookingItem>(
        `/bookings/${bookingId}/cancel`
      );
      return res;
    },
    onSuccess: () => {
      toast.success("Booking cancelled and seats restored.");
      queryClient.invalidateQueries({ queryKey: ["bookings"] });
      queryClient.invalidateQueries({ queryKey: ["events"] });
      setCancelTarget(null);
    },
    onError: (error) => {
      toast.error(extractApiErrorMessage(error, "Could not cancel booking."));
    },
  });

  return (
    <main className="mx-auto max-w-5xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="mb-6">
        <h1 className="font-display text-2xl font-extrabold text-slate-900 dark:text-white">
          My Bookings
        </h1>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
          Review your ticket history or cancel upcoming confirmed bookings.
        </p>
      </div>

      {isLoading ? (
        <div className="space-y-4">
          {Array.from({ length: 3 }).map((_, idx) => (
            <Skeleton key={idx} className="h-32 w-full rounded-2xl" />
          ))}
        </div>
      ) : data && data.length > 0 ? (
        <div className="space-y-4">
          {data.map((booking) => {
            const cancellable = isBookingCancellable(booking);
            return (
              <Card
                key={booking.id}
                className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center"
              >
                <div className="space-y-2">
                  <div className="flex flex-wrap items-center gap-2">
                    <Badge
                      tone={
                        booking.status === "confirmed" ? "success" : "slate"
                      }
                    >
                      {booking.status}
                    </Badge>
                    <span className="text-xs text-slate-400">
                      Booked{" "}
                      {new Date(booking.booked_at).toLocaleString(undefined, {
                        dateStyle: "medium",
                        timeStyle: "short",
                      })}
                    </span>
                  </div>

                  <h2 className="font-display text-lg font-bold text-slate-900 dark:text-white">
                    {booking.event?.name ?? `Event #${booking.event_id}`}
                  </h2>

                  {booking.event ? (
                    <div className="flex flex-wrap gap-4 text-sm text-slate-600 dark:text-slate-300">
                      <span className="inline-flex items-center gap-1.5">
                        <Calendar className="h-4 w-4 text-slate-400" />
                        {new Date(booking.event.starts_at).toLocaleString()}
                      </span>
                      <span className="inline-flex items-center gap-1.5">
                        <MapPin className="h-4 w-4 text-slate-400" />
                        {booking.event.venue}
                      </span>
                    </div>
                  ) : null}
                </div>

                <div className="flex items-center justify-between gap-6 border-t border-slate-100 pt-3 sm:border-t-0 sm:pt-0 dark:border-slate-800">
                  <div className="text-left sm:text-right">
                    <p className="text-xs text-slate-400">
                      {booking.tickets} ticket(s)
                    </p>
                    <p className="font-display text-xl font-extrabold text-slate-900 dark:text-white">
                      ${booking.total_price}
                    </p>
                  </div>

                  <div className="flex flex-wrap items-center gap-2">
                    {booking.status === "confirmed" ? (
                      <Button
                        variant="secondary"
                        size="sm"
                        onClick={() => setPassTarget(booking)}
                      >
                        <QrCode className="h-4 w-4" />
                        View Pass
                      </Button>
                    ) : null}
                    {cancellable ? (
                      <Button
                        variant="danger"
                        size="sm"
                        onClick={() => setCancelTarget(booking)}
                      >
                        Cancel Booking
                      </Button>
                    ) : null}
                  </div>
                </div>
              </Card>
            );
          })}
        </div>
      ) : (
        <EmptyState
          icon={<Ticket className="h-6 w-6" />}
          title="No bookings yet"
          description="Explore upcoming events and book your first ticket!"
        />
      )}

      <Modal
        isOpen={Boolean(cancelTarget)}
        title="Cancel Booking?"
        onClose={() => setCancelTarget(null)}
      >
        <p className="text-sm text-slate-600 dark:text-slate-300">
          Are you sure you want to cancel your {cancelTarget?.tickets} ticket(s)
          for{" "}
          <span className="font-semibold text-slate-900 dark:text-white">
            {cancelTarget?.event?.name ?? "this event"}
          </span>
          ? Your seats will be released immediately.
        </p>
        <div className="mt-6 flex justify-end gap-2">
          <Button variant="secondary" onClick={() => setCancelTarget(null)}>
            Keep Booking
          </Button>
          <Button
            variant="danger"
            isLoading={cancelMutation.isPending}
            onClick={() =>
              cancelTarget && cancelMutation.mutate(cancelTarget.id)
            }
          >
            Yes, Cancel
          </Button>
        </div>
      </Modal>
      <TicketPassModal
        booking={passTarget}
        onClose={() => setPassTarget(null)}
      />
    </main>
  );
}
