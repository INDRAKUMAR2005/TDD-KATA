import {
  Calendar,
  MapPin,
  Mic2,
  Music,
  Theater,
  Trophy,
} from "lucide-react";
import type { EventCategory, EventItem } from "../types/api";
import { Badge } from "./ui/Badge";
import { Button } from "./ui/Button";
import { Card } from "./ui/Card";

interface EventCardProps {
  event: EventItem;
  onBook: (event: EventItem) => void;
  now?: Date;
}

const CATEGORY_META: Record<
  EventCategory,
  {
    label: string;
    tone: "violet" | "blue" | "emerald" | "amber";
    accent: string;
    icon: typeof Music;
  }
> = {
  concert: {
    label: "Concert",
    tone: "violet",
    accent: "from-violet-500 to-pink-500",
    icon: Music,
  },
  conference: {
    label: "Conference",
    tone: "blue",
    accent: "from-blue-500 to-indigo-500",
    icon: Mic2,
  },
  sports: {
    label: "Sports",
    tone: "emerald",
    accent: "from-emerald-500 to-teal-500",
    icon: Trophy,
  },
  theatre: {
    label: "Theatre",
    tone: "amber",
    accent: "from-amber-500 to-rose-500",
    icon: Theater,
  },
};

const LOW_SEAT_THRESHOLD = 10;

function formatCountdown(startsAt: Date, now: Date): string {
  const diffMs = startsAt.getTime() - now.getTime();
  const diffHours = Math.ceil(diffMs / (1000 * 60 * 60));
  if (diffHours <= 24) return "Within 24h";
  const diffDays = Math.ceil(diffHours / 24);
  if (diffDays === 1) return "Tomorrow";
  return `In ${diffDays} days`;
}

export function EventCard({
  event,
  onBook,
  now = new Date(),
}: EventCardProps) {
  const meta = CATEGORY_META[event.category];
  const Icon = meta.icon;
  const startsAt = new Date(event.starts_at);
  const hasStarted = startsAt.getTime() <= now.getTime();
  const isSoldOut = event.seats_available <= 0;
  const isDisabled = hasStarted || isSoldOut;
  const isLowSeats =
    !isSoldOut && !hasStarted && event.seats_available <= LOW_SEAT_THRESHOLD;

  const disabledReason = hasStarted
    ? "This event has already started"
    : isSoldOut
      ? "This event is sold out"
      : undefined;

  const seatFillPercent = Math.min(100, Math.max(4, event.seats_available));

  return (
    <Card className="group relative flex flex-col justify-between overflow-hidden hover:-translate-y-1 hover:shadow-card-hover">
      <div
        aria-hidden="true"
        className={`absolute inset-x-0 top-0 h-1 bg-gradient-to-r ${meta.accent}`}
      />
      <div className="pt-1">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <Badge tone={meta.tone}>
            <Icon className="h-3.5 w-3.5" />
            {meta.label}
          </Badge>
          <div className="flex items-center gap-1.5">
            {!hasStarted ? (
              <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-[11px] font-medium text-slate-600 dark:bg-slate-800 dark:text-slate-300">
                {formatCountdown(startsAt, now)}
              </span>
            ) : null}
            {hasStarted ? (
              <Badge tone="slate">Started</Badge>
            ) : isSoldOut ? (
              <Badge tone="danger">Sold out</Badge>
            ) : isLowSeats ? (
              <Badge tone="amber">Only {event.seats_available} left!</Badge>
            ) : (
              <span className="text-xs font-medium text-slate-500 dark:text-slate-400">
                {event.seats_available} seats
              </span>
            )}
          </div>
        </div>

        <h3 className="mt-3 font-display text-lg font-bold text-slate-900 group-hover:text-brand-600 dark:text-white dark:group-hover:text-brand-100">
          {event.name}
        </h3>
        <p className="mt-0.5 text-xs font-mono text-slate-400">{event.code}</p>

        <div className="mt-4 space-y-2 text-sm text-slate-600 dark:text-slate-300">
          <div className="flex items-center gap-2">
            <Calendar className="h-4 w-4 shrink-0 text-slate-400" />
            <span>
              {startsAt.toLocaleString(undefined, {
                dateStyle: "medium",
                timeStyle: "short",
              })}
            </span>
          </div>
          <div className="flex items-center gap-2">
            <MapPin className="h-4 w-4 shrink-0 text-slate-400" />
            <span className="truncate">{event.venue}</span>
          </div>
        </div>

        <div className="mt-4">
          <div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-100 dark:bg-slate-800">
            <div
              className={`h-full rounded-full transition-all ${
                isSoldOut
                  ? "bg-status-danger"
                  : isLowSeats
                    ? "bg-status-warning"
                    : "bg-brand-600"
              }`}
              style={{ width: `${isSoldOut ? 0 : seatFillPercent}%` }}
            />
          </div>
        </div>
      </div>

      <div className="mt-5 flex items-center justify-between border-t border-slate-100 pt-4 dark:border-slate-800">
        <div>
          <span className="block text-xs text-slate-400">Ticket price</span>
          <span className="font-display text-xl font-extrabold text-slate-900 dark:text-white">
            ${event.ticket_price}
          </span>
        </div>

        <span title={disabledReason}>
          <Button
            disabled={isDisabled}
            onClick={() => onBook(event)}
            aria-label={`Book ${event.name}`}
          >
            {hasStarted ? "Started" : isSoldOut ? "Sold out" : "Book"}
          </Button>
        </span>
      </div>
    </Card>
  );
}
