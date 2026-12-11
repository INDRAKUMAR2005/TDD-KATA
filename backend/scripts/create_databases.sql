-- Local PostgreSQL setup for Event Ticket Booking System.
-- Run as the postgres superuser:
--   psql -U postgres -f backend/scripts/create_databases.sql
--
-- Replace 'your_password' before running, or change it afterward with:
--   ALTER USER event_booking_user WITH PASSWORD 'your_chosen_password';

CREATE USER event_booking_user WITH PASSWORD 'your_password';

CREATE DATABASE event_booking OWNER event_booking_user;
CREATE DATABASE event_booking_test OWNER event_booking_user;

GRANT ALL PRIVILEGES ON DATABASE event_booking TO event_booking_user;
GRANT ALL PRIVILEGES ON DATABASE event_booking_test TO event_booking_user;
