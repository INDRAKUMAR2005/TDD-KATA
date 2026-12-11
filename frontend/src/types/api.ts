export type UserRole = "user" | "admin";

export interface User {
  id: number;
  name: string;
  email: string;
  role: UserRole;
  phone?: string | null;
  location?: string | null;
  created_at: string;
}

export interface AuthResponse {
  access_token: string;
  user: User;
}

export type EventCategory = "concert" | "conference" | "sports" | "theatre";

export interface EventItem {
  id: number;
  code: string;
  name: string;
  venue: string;
  category: EventCategory;
  starts_at: string;
  ticket_price: string;
  seats_available: number;
  created_at: string;
  updated_at: string;
}

export interface PaginatedEvents {
  items: EventItem[];
  page: number;
  per_page: number;
  total: number;
  pages: number;
}

export type BookingStatus = "confirmed" | "cancelled";

export interface BookingItem {
  id: number;
  user_id: number;
  event_id: number;
  tickets: number;
  total_price: string;
  booked_at: string;
  status: BookingStatus;
  cancelled_at: string | null;
  event?: EventItem;
}

export interface ApiErrorBody {
  error: {
    code: string;
    message: string;
  };
}
