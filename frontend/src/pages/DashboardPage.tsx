import { useEffect, useState } from "react";
import { keepPreviousData, useQuery } from "@tanstack/react-query";
import {
  CalendarX2,
  Mic2,
  Music,
  Search,
  SlidersHorizontal,
  Sparkles,
  Theater,
  Trophy,
  X,
} from "lucide-react";
import { BookingModal } from "../components/BookingModal";
import { EventCard } from "../components/EventCard";
import { Button } from "../components/ui/Button";
import { EmptyState } from "../components/ui/EmptyState";
import { Input } from "../components/ui/Input";
import { Pagination } from "../components/ui/Pagination";
import { Select } from "../components/ui/Select";
import { Skeleton } from "../components/ui/Skeleton";
import { apiClient } from "../lib/apiClient";
import type { EventCategory, EventItem, PaginatedEvents } from "../types/api";

const CATEGORIES: Array<{
  value: "" | EventCategory;
  label: string;
  icon: typeof Sparkles;
}> = [
  { value: "", label: "All", icon: Sparkles },
  { value: "concert", label: "Concert", icon: Music },
  { value: "conference", label: "Conference", icon: Mic2 },
  { value: "sports", label: "Sports", icon: Trophy },
  { value: "theatre", label: "Theatre", icon: Theater },
];

const SORT_OPTIONS = [
  { value: "date_asc", label: "Soonest first" },
  { value: "date_desc", label: "Furthest first" },
  { value: "price_asc", label: "Price: Low to High" },
  { value: "price_desc", label: "Price: High to Low" },
];

export function DashboardPage() {
  const [name, setName] = useState("");
  const [venue, setVenue] = useState("");
  const [category, setCategory] = useState<"" | EventCategory>("");
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");
  const [minPrice, setMinPrice] = useState("");
  const [maxPrice, setMaxPrice] = useState("");
  const [sort, setSort] = useState("date_asc");
  const [page, setPage] = useState(1);
  const [showFilters, setShowFilters] = useState(false);
  const [selectedEvent, setSelectedEvent] = useState<EventItem | null>(null);
  const [debouncedName, setDebouncedName] = useState("");
  const [debouncedVenue, setDebouncedVenue] = useState("");

  useEffect(() => {
    const timer = setTimeout(() => {
      setDebouncedName(name);
      setDebouncedVenue(venue);
    }, 300);
    return () => clearTimeout(timer);
  }, [name, venue]);

  const queryParams = {
    name: debouncedName || undefined,
    venue: debouncedVenue || undefined,
    category: category || undefined,
    date_from: dateFrom || undefined,
    date_to: dateTo || undefined,
    min_price: minPrice || undefined,
    max_price: maxPrice || undefined,
    sort,
    page,
    per_page: 9,
  };

  const { data, isLoading } = useQuery({
    queryKey: ["events", queryParams],
    placeholderData: keepPreviousData,
    queryFn: async () => {
      const { data: res } = await apiClient.get<PaginatedEvents>(
        "/events/search",
        { params: queryParams }
      );
      return res;
    },
  });

  const resetFilters = () => {
    setName("");
    setVenue("");
    setCategory("");
    setDateFrom("");
    setDateTo("");
    setMinPrice("");
    setMaxPrice("");
    setSort("date_asc");
    setPage(1);
  };

  return (
    <main className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <section className="relative mb-8 overflow-hidden rounded-3xl border border-slate-800 bg-gradient-to-br from-brand-midnight via-slate-900 to-sky-950 p-6 text-white shadow-card sm:p-10">
        <div
          aria-hidden="true"
          className="pointer-events-none absolute -right-20 -top-20 h-72 w-72 rounded-full bg-sky-500/15 blur-3xl"
        />
        <div className="relative">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <span className="inline-flex items-center gap-1.5 rounded-full border border-sky-400/20 bg-sky-500/10 px-3 py-1 text-xs font-medium text-sky-300 backdrop-blur-sm">
              <Sparkles className="h-3.5 w-3.5" />
              Instant Seat Reservation · TicketBooking
            </span>
            {data ? (
              <span className="text-xs font-medium text-sky-200/80">
                {data.total} upcoming {data.total === 1 ? "event" : "events"}
              </span>
            ) : null}
          </div>
          <h1 className="mt-4 font-display text-3xl font-extrabold tracking-tight sm:text-4xl">
            Discover unforgettable live events
          </h1>
          <p className="mt-2 max-w-2xl text-sm text-slate-300 sm:text-base">
            Browse upcoming concerts, tech conferences, sports finals, and
            theatre performances.
          </p>

          <div className="mt-6 flex flex-col gap-3 sm:flex-row">
            <div className="relative flex-1">
              <Search className="pointer-events-none absolute left-3.5 top-3 h-5 w-5 text-slate-400" />
              <input
                type="search"
                value={name}
                onChange={(e) => {
                  setName(e.target.value);
                  setPage(1);
                }}
                placeholder="Search events by name..."
                aria-label="Search events by name"
                className="w-full rounded-xl border-0 bg-white py-2.5 pl-11 pr-4 text-sm text-slate-900 shadow-sm placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-white/60"
              />
            </div>
            <Button
              variant="secondary"
              onClick={() => setShowFilters((prev) => !prev)}
              className="shrink-0"
            >
              <SlidersHorizontal className="h-4 w-4" />
              Filters
            </Button>
          </div>
        </div>
      </section>

      <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
        <div className="flex flex-wrap gap-2" role="group" aria-label="Category filter">
          {CATEGORIES.map((cat) => {
            const CatIcon = cat.icon;
            return (
              <button
                key={cat.label}
                type="button"
                onClick={() => {
                  setCategory(cat.value);
                  setPage(1);
                }}
                className={`inline-flex items-center gap-1.5 rounded-full px-4 py-1.5 text-sm font-medium transition ${
                  category === cat.value
                    ? "bg-brand-600 text-white shadow-sm"
                    : "bg-white text-slate-600 hover:bg-slate-100 dark:bg-slate-900 dark:text-slate-300 dark:hover:bg-slate-800"
                }`}
              >
                <CatIcon className="h-3.5 w-3.5" />
                {cat.label}
              </button>
            );
          })}
        </div>

        <div className="w-48">
          <Select
            label="Sort by"
            value={sort}
            options={SORT_OPTIONS}
            onChange={(e) => {
              setSort(e.target.value);
              setPage(1);
            }}
          />
        </div>
      </div>

      {showFilters ? (
        <div className="mb-8 rounded-2xl border border-slate-200 bg-white p-5 shadow-card dark:border-slate-800 dark:bg-slate-900">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="font-display text-sm font-bold uppercase tracking-wider text-slate-500">
              Advanced Filters
            </h2>
            <button
              type="button"
              onClick={resetFilters}
              className="inline-flex items-center gap-1 text-xs font-medium text-brand-600 hover:underline dark:text-brand-100"
            >
              <X className="h-3.5 w-3.5" />
              Reset all
            </button>
          </div>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-5">
            <Input
              label="Venue"
              placeholder="e.g. Arena"
              value={venue}
              onChange={(e) => {
                setVenue(e.target.value);
                setPage(1);
              }}
            />
            <Input
              label="From date"
              type="date"
              value={dateFrom}
              onChange={(e) => {
                setDateFrom(e.target.value);
                setPage(1);
              }}
            />
            <Input
              label="To date"
              type="date"
              value={dateTo}
              onChange={(e) => {
                setDateTo(e.target.value);
                setPage(1);
              }}
            />
            <Input
              label="Min price ($)"
              type="number"
              min="0"
              value={minPrice}
              onChange={(e) => {
                setMinPrice(e.target.value);
                setPage(1);
              }}
            />
            <Input
              label="Max price ($)"
              type="number"
              min="0"
              value={maxPrice}
              onChange={(e) => {
                setMaxPrice(e.target.value);
                setPage(1);
              }}
            />
          </div>
        </div>
      ) : null}

      {isLoading ? (
        <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
          {Array.from({ length: 6 }).map((_, idx) => (
            <div
              key={idx}
              className="space-y-4 rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900"
            >
              <Skeleton className="h-6 w-24" />
              <Skeleton className="h-6 w-3/4" />
              <Skeleton className="h-4 w-1/2" />
              <Skeleton className="h-10 w-full" />
            </div>
          ))}
        </div>
      ) : data && data.items.length > 0 ? (
        <>
          <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
            {data.items.map((event) => (
              <EventCard
                key={event.id}
                event={event}
                onBook={setSelectedEvent}
              />
            ))}
          </div>
          <Pagination
            page={data.page}
            pages={data.pages}
            onPageChange={setPage}
          />
        </>
      ) : (
        <EmptyState
          icon={<CalendarX2 className="h-6 w-6" />}
          title="No matching upcoming events"
          description="Try clearing some filters or check back later for newly listed events."
          action={
            <Button variant="secondary" onClick={resetFilters}>
              Clear filters
            </Button>
          }
        />
      )}

      <BookingModal
        event={selectedEvent}
        onClose={() => setSelectedEvent(null)}
      />
    </main>
  );
}
