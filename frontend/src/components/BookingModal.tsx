import { useEffect, useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { apiClient, extractApiErrorMessage } from "../lib/apiClient";
import type { BookingItem, EventItem } from "../types/api";
import { Button } from "./ui/Button";
import { Modal } from "./ui/Modal";
import { Stepper } from "./ui/Stepper";

interface BookingModalProps {
  event: EventItem | null;
  onClose: () => void;
}

export function BookingModal({ event, onClose }: BookingModalProps) {
  const [tickets, setTickets] = useState(1);
  const queryClient = useQueryClient();

  useEffect(() => {
    setTickets(1);
  }, [event]);

  const mutation = useMutation({
    mutationFn: async () => {
      if (!event) throw new Error("No event selected");
      const { data } = await apiClient.post<BookingItem>(
        `/events/${event.id}/book`,
        { tickets }
      );
      return data;
    },
    onSuccess: (booking) => {
      toast.success(
        `Booked ${booking.tickets} ticket(s) for $${booking.total_price}!`
      );
      queryClient.invalidateQueries({ queryKey: ["events"] });
      queryClient.invalidateQueries({ queryKey: ["bookings"] });
      onClose();
    },
    onError: (error) => {
      toast.error(extractApiErrorMessage(error, "Could not complete booking."));
    },
  });

  if (!event) return null;

  const total = (Number(event.ticket_price) * tickets).toFixed(2);

  return (
    <Modal isOpen={Boolean(event)} title={`Book: ${event.name}`} onClose={onClose}>
      <div className="space-y-5">
        <div className="rounded-xl bg-slate-50 p-3.5 text-sm dark:bg-slate-800/70">
          <p className="font-medium text-slate-900 dark:text-white">
            {event.venue}
          </p>
          <p className="mt-0.5 text-xs text-slate-500 dark:text-slate-400">
            ${event.ticket_price} per ticket · {event.seats_available} seats
            available
          </p>
        </div>

        <div className="flex items-center justify-between">
          <span className="text-sm font-medium text-slate-700 dark:text-slate-200">
            Number of tickets
          </span>
          <Stepper
            value={tickets}
            min={1}
            max={event.seats_available}
            onChange={setTickets}
          />
        </div>

        <div className="flex items-center justify-between border-t border-slate-200 pt-4 dark:border-slate-700">
          <span className="text-sm font-medium text-slate-600 dark:text-slate-300">
            Total price
          </span>
          <span
            data-testid="booking-total"
            className="font-display text-2xl font-extrabold text-brand-600 dark:text-brand-100"
          >
            ${total}
          </span>
        </div>

        <div className="flex justify-end gap-2">
          <Button variant="secondary" onClick={onClose}>
            Cancel
          </Button>
          <Button
            isLoading={mutation.isPending}
            onClick={() => mutation.mutate()}
          >
            Confirm Booking
          </Button>
        </div>
      </div>
    </Modal>
  );
}
