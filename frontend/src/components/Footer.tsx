export function Footer() {
  return (
    <footer className="mt-12 border-t border-slate-200/80 bg-white/60 py-6 text-center text-sm text-slate-500 backdrop-blur-sm dark:border-slate-800 dark:bg-slate-950/60 dark:text-slate-400">
      <div className="mx-auto flex max-w-7xl flex-col items-center justify-between gap-2 px-4 sm:flex-row sm:px-6 lg:px-8">
        <p className="font-medium text-slate-600 dark:text-slate-300">
          TicketBooking — Event Ticket Booking System
        </p>
        <p>
          Done by{" "}
          <span className="font-semibold text-slate-800 dark:text-white">
            Indrakumar M
          </span>{" "}
          ·{" "}
          <a
            href="mailto:indrakumar.m2005@gmail.com"
            className="text-brand-600 hover:underline dark:text-brand-100"
          >
            indrakumar.m2005@gmail.com
          </a>
        </p>
      </div>
    </footer>
  );
}
