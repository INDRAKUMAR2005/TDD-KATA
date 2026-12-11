import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { setupServer } from "msw/node";
import { MemoryRouter } from "react-router-dom";
import { afterAll, afterEach, beforeAll, describe, expect, it } from "vitest";
import { AppRoutes } from "../App";
import { BookingModal } from "../components/BookingModal";
import { EventCard } from "../components/EventCard";
import { AuthProvider } from "../context/AuthContext";
import { ThemeProvider } from "../context/ThemeContext";
import { TOKEN_STORAGE_KEY, USER_STORAGE_KEY } from "../lib/apiClient";
import { isBookingCancellable } from "../pages/MyBookingsPage";
import type { BookingItem, EventItem, User } from "../types/api";

const API_URL = "http://localhost:5000/api";

const server = setupServer(
  http.post(`${API_URL}/events/:id/book`, async ({ request, params }) => {
    const body = (await request.json()) as { tickets: number };
    return HttpResponse.json(
      {
        id: 99,
        user_id: 1,
        event_id: Number(params.id),
        tickets: body.tickets,
        total_price: (25 * body.tickets).toFixed(2),
        booked_at: new Date().toISOString(),
        status: "confirmed",
        cancelled_at: null,
      },
      { status: 201 }
    );
  }),
  http.get(`${API_URL}/events/search`, () => {
    return HttpResponse.json({
      items: [],
      page: 1,
      per_page: 9,
      total: 0,
      pages: 0,
    });
  })
);

beforeAll(() => server.listen());
afterEach(() => server.resetHandlers());
afterAll(() => server.close());

function renderWithProviders(ui: React.ReactNode, initialPath = "/") {
  const client = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={client}>
      <ThemeProvider>
        <AuthProvider>
          <MemoryRouter initialEntries={[initialPath]}>{ui}</MemoryRouter>
        </AuthProvider>
      </ThemeProvider>
    </QueryClientProvider>
  );
}

function makeEvent(overrides: Partial<EventItem> = {}): EventItem {
  return {
    id: 1,
    code: "EV-1",
    name: "Synthwave Live",
    venue: "Main Arena",
    category: "concert",
    starts_at: new Date(Date.now() + 86_400_000).toISOString(),
    ticket_price: "25.00",
    seats_available: 3,
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString(),
    ...overrides,
  };
}

describe("Frontend core behavior", () => {
  it("shows inline login validation errors for invalid inputs", async () => {
    const user = userEvent.setup();
    renderWithProviders(<AppRoutes />, "/login");

    await user.type(screen.getByLabelText(/email/i), "invalid-email");
    await user.click(screen.getByRole("button", { name: /sign in/i }));

    expect(
      await screen.findByText(/enter a valid email address/i)
    ).toBeInTheDocument();
    expect(screen.getByText(/password is required/i)).toBeInTheDocument();
  });

  it("renders EventCard states for low seats, sold out, and started", () => {
    const now = new Date("2026-06-01T12:00:00Z");
    const lowSeats = makeEvent({
      seats_available: 3,
      starts_at: "2026-06-05T12:00:00Z",
    });
    const soldOut = makeEvent({
      id: 2,
      name: "Sold Out Show",
      seats_available: 0,
      starts_at: "2026-06-05T12:00:00Z",
    });
    const started = makeEvent({
      id: 3,
      name: "Past Show",
      seats_available: 10,
      starts_at: "2026-06-01T10:00:00Z",
    });

    render(
      <>
        <EventCard event={lowSeats} onBook={() => {}} now={now} />
        <EventCard event={soldOut} onBook={() => {}} now={now} />
        <EventCard event={started} onBook={() => {}} now={now} />
      </>
    );

    expect(screen.getByText("Only 3 left!")).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: /book synthwave live/i })
    ).toBeEnabled();
    expect(
      screen.getByRole("button", { name: /book sold out show/i })
    ).toBeDisabled();
    expect(
      screen.getByRole("button", { name: /book past show/i })
    ).toBeDisabled();
  });

  it("enforces stepper limits and updates live total in BookingModal", async () => {
    const user = userEvent.setup();
    const event = makeEvent({ seats_available: 2, ticket_price: "25.00" });
    let closed = false;

    renderWithProviders(
      <BookingModal event={event} onClose={() => (closed = true)} />
    );

    expect(screen.getByTestId("stepper-value")).toHaveTextContent("1");
    expect(screen.getByTestId("booking-total")).toHaveTextContent("$25.00");

    const plusBtn = screen.getByRole("button", { name: /increase tickets/i });
    await user.click(plusBtn);

    expect(screen.getByTestId("stepper-value")).toHaveTextContent("2");
    expect(screen.getByTestId("booking-total")).toHaveTextContent("$50.00");
    expect(plusBtn).toBeDisabled();

    await user.click(screen.getByRole("button", { name: /confirm booking/i }));
    await waitFor(() => expect(closed).toBe(true));
  });

  it("enforces cancel visibility rules for bookings", () => {
    const now = new Date("2026-06-01T12:00:00Z");
    const baseBooking: BookingItem = {
      id: 1,
      user_id: 1,
      event_id: 1,
      tickets: 2,
      total_price: "50.00",
      booked_at: "2026-05-20T10:00:00Z",
      status: "confirmed",
      cancelled_at: null,
      event: makeEvent({ starts_at: "2026-06-05T12:00:00Z" }),
    };

    expect(isBookingCancellable(baseBooking, now)).toBe(true);
    expect(
      isBookingCancellable({ ...baseBooking, status: "cancelled" }, now)
    ).toBe(false);
    expect(
      isBookingCancellable(
        {
          ...baseBooking,
          event: makeEvent({ starts_at: "2026-06-01T10:00:00Z" }),
        },
        now
      )
    ).toBe(false);
  });

  it("hides Admin link for normal users and redirects /admin to /", async () => {
    const normalUser: User = {
      id: 2,
      name: "Normal User",
      email: "user@example.com",
      role: "user",
      created_at: new Date().toISOString(),
    };
    localStorage.setItem(TOKEN_STORAGE_KEY, "fake-jwt");
    localStorage.setItem(USER_STORAGE_KEY, JSON.stringify(normalUser));

    renderWithProviders(<AppRoutes />, "/admin");

    await waitFor(() => {
      expect(
        screen.getByText(/discover unforgettable live events/i)
      ).toBeInTheDocument();
    });
    expect(screen.queryByRole("link", { name: /admin/i })).not.toBeInTheDocument();
  });

  it("redirects unauthenticated users to /login", async () => {
    renderWithProviders(<AppRoutes />, "/");

    expect(
      await screen.findByRole("heading", { name: /sign in to ticketbooking/i })
    ).toBeInTheDocument();
  });
});
