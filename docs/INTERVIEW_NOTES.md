# Interview Notes — Event Ticket Booking System

This document captures architectural decisions, trade-offs, and implementation details so every line of the system can be explained clearly in a technical interview.

## 1. Architecture Overview (Phase 1)
- **Layered Backend**: `routes (thin controllers) -> services (business rules) -> repositories (DB access)`.
- **Application Factory (`create_app`)**: Delays extension initialization until app creation so `DevConfig`, `TestConfig`, and `ProdConfig` can be swapped cleanly without global state side effects.
- **Real PostgreSQL in Tests**: Tests run against a dedicated `event_booking_test` PostgreSQL database rather than SQLite, ensuring constraints (`CHECK`, `UNIQUE`, timezone-aware `TIMESTAMP`, and `SELECT ... FOR UPDATE` row locking) behave identically to production.

## 2. Authentication & Security (Phase 2)
*(To be documented in Phase 2)*

## 3. Domain Rules & Concurrency Control (Phases 3–6)
*(To be documented in Phases 3–6)*

## 4. TDD Story & Trade-offs
*(Updated as each phase completes)*
