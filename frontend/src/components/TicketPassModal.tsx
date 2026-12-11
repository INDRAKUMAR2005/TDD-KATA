import { Calendar, MapPin, Printer, Ticket } from "lucide-react";
import type { BookingItem } from "../types/api";
import { Button } from "./ui/Button";
import { Modal } from "./ui/Modal";

interface TicketPassModalProps {
  booking: BookingItem | null;
  onClose: () => void;
}

const BAR_WIDTHS = [2, 1, 3, 1, 2, 2, 1, 3, 1, 1, 2, 3, 1, 2, 1, 2, 3, 1, 2];

export function TicketPassModal({ booking, onClose }: TicketPassModalProps) {
  if (!booking) return null;

  const eventName = booking.event?.name ?? `Event #${booking.event_id}`;
  const eventCode = booking.event?.code ?? `EVT-${booking.event_id}`;
  const passRef = `TB-${String(booking.id).padStart(5, "0")}`;

  return (
    <Modal isOpen={Boolean(booking)} title="Digital Ticket Pass" onClose={onClose}>
      <div className="overflow-hidden rounded-2xl border border-slate-200 bg-slate-50 dark:border-slate-700 dark:bg-slate-800/60">
        <div className="bg-brand-midnight px-5 py-4 text-white dark:bg-slate-950">
          <div className="flex items-center justify-between text-xs uppercase tracking-wider text-slate-400">
            <span className="inline-flex items-center gap-1.5 font-semibold text-sky-400">
              <Ticket className="h-3.5 w-3.5" />
              TicketBooking Pass
            </span>
            <span className="font-mono">{passRef}</span>
          </div>
          <h3 className="mt-2 font-display text-lg font-bold leading-snug">
            {eventName}
          </h3>
          <p className="mt-0.5 font-mono text-xs text-slate-400">{eventCode}</p>
        </div>

        <div className="space-y-3 p-5 text-sm">
          {booking.event ? (
            <div className="space-y-2 text-slate-600 dark:text-slate-300">
              <div className="flex items-center gap-2">
                <Calendar className="h-4 w-4 text-slate-400" />
                <span>{new Date(booking.event.starts_at).toLocaleString()}</span>
              </div>
              <div className="flex items-center gap-2">
                <MapPin className="h-4 w-4 text-slate-400" />
                <span>{booking.event.venue}</span>
              </div>
            </div>
          ) : null}

          <div className="grid grid-cols-2 gap-3 rounded-xl border border-slate-200 bg-white p-3 dark:border-slate-700 dark:bg-slate-900">
            <div>
              <span className="block text-xs text-slate-400">Admit</span>
              <span className="font-display text-base font-bold text-slate-900 dark:text-white">
                {booking.tickets} {booking.tickets === 1 ? "Guest" : "Guests"}
              </span>
            </div>
            <div className="text-right">
              <span className="block text-xs text-slate-400">Total Paid</span>
              <span className="font-display text-base font-bold text-brand-600 dark:text-brand-100">
                ${booking.total_price}
              </span>
            </div>
          </div>

          <div className="border-t border-dashed border-slate-300 pt-4 dark:border-slate-700">
            <svg
              aria-label={`Barcode ${passRef}`}
              viewBox="0 0 180 36"
              className="mx-auto h-9 w-full max-w-[220px] text-slate-800 dark:text-slate-200"
            >
              {BAR_WIDTHS.reduce<{ x: number; els: JSX.Element[] }>(
                (acc, width, idx) => {
                  const rect = (
                    <rect
                      key={idx}
                      x={acc.x}
                      y={0}
                      width={width * 2}
                      height={36}
                      fill="currentColor"
                    />
                  );
                  return { x: acc.x + width * 2 + 3, els: [...acc.els, rect] };
                },
                { x: 4, els: [] }
              ).els}
            </svg>
            <p className="mt-1.5 text-center font-mono text-[11px] tracking-widest text-slate-400">
              {passRef} · CONFIRMED
            </p>
          </div>
        </div>
      </div>

      <div className="mt-5 flex justify-end gap-2">
        <Button variant="secondary" onClick={onClose}>
          Close
        </Button>
        <Button onClick={() => window.print()}>
          <Printer className="h-4 w-4" />
          Print Pass
        </Button>
      </div>
    </Modal>
  );
}
