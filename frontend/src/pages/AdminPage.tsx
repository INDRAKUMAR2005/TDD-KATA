import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Pencil, Plus, PlusCircle, Trash2 } from "lucide-react";
import { toast } from "sonner";
import { z } from "zod";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { Card } from "../components/ui/Card";
import { Input } from "../components/ui/Input";
import { Modal } from "../components/ui/Modal";
import { Select } from "../components/ui/Select";
import { apiClient, extractApiErrorMessage } from "../lib/apiClient";
import type { EventItem, PaginatedEvents } from "../types/api";

const eventFormSchema = z.object({
  code: z.string().min(1, "Code is required").max(64),
  name: z.string().min(1, "Name is required").max(200),
  venue: z.string().min(1, "Venue is required").max(200),
  category: z.enum(["concert", "conference", "sports", "theatre"]),
  starts_at: z.string().min(1, "Start date/time is required"),
  ticket_price: z.string().regex(/^\d+(\.\d{1,2})?$/, "Valid price required"),
  seats_available: z.coerce.number().int().min(0, "Seats must be >= 0"),
});

type EventFormValues = z.infer<typeof eventFormSchema>;

const CATEGORY_OPTIONS = [
  { value: "concert", label: "Concert" },
  { value: "conference", label: "Conference" },
  { value: "sports", label: "Sports" },
  { value: "theatre", label: "Theatre" },
];

export function AdminPage() {
  const [editingEvent, setEditingEvent] = useState<EventItem | null>(null);
  const [isCreateOpen, setIsCreateOpen] = useState(false);
  const [seatsTarget, setSeatsTarget] = useState<EventItem | null>(null);
  const [seatsToAdd, setSeatsToAdd] = useState(10);
  const [deleteTarget, setDeleteTarget] = useState<EventItem | null>(null);

  const queryClient = useQueryClient();

  const { data } = useQuery({
    queryKey: ["events", "admin"],
    queryFn: async () => {
      const { data: res } = await apiClient.get<PaginatedEvents>("/events", {
        params: { per_page: 50 },
      });
      return res.items;
    },
  });

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<EventFormValues>({
    resolver: zodResolver(eventFormSchema),
    defaultValues: { category: "concert", seats_available: 50, ticket_price: "25.00" },
  });

  const openCreate = () => {
    setEditingEvent(null);
    reset({
      code: "",
      name: "",
      venue: "",
      category: "concert",
      starts_at: "",
      ticket_price: "25.00",
      seats_available: 50,
    });
    setIsCreateOpen(true);
  };

  const openEdit = (event: EventItem) => {
    setEditingEvent(event);
    reset({
      code: event.code,
      name: event.name,
      venue: event.venue,
      category: event.category,
      starts_at: event.starts_at.slice(0, 16),
      ticket_price: event.ticket_price,
      seats_available: event.seats_available,
    });
    setIsCreateOpen(true);
  };

  const saveEvent = async (values: EventFormValues) => {
    const payload = {
      ...values,
      starts_at: new Date(values.starts_at).toISOString(),
    };
    try {
      if (editingEvent) {
        await apiClient.put(`/events/${editingEvent.id}`, payload);
        toast.success("Event updated.");
      } else {
        await apiClient.post("/events", payload);
        toast.success("Event created.");
      }
      queryClient.invalidateQueries({ queryKey: ["events"] });
      setIsCreateOpen(false);
    } catch (error) {
      toast.error(extractApiErrorMessage(error, "Could not save event."));
    }
  };

  const addSeatsMutation = useMutation({
    mutationFn: async () => {
      if (!seatsTarget) return;
      await apiClient.post(`/events/${seatsTarget.id}/add-seats`, {
        seats: seatsToAdd,
      });
    },
    onSuccess: () => {
      toast.success("Seats added.");
      queryClient.invalidateQueries({ queryKey: ["events"] });
      setSeatsTarget(null);
    },
    onError: (error) => {
      toast.error(extractApiErrorMessage(error, "Could not add seats."));
    },
  });

  const deleteMutation = useMutation({
    mutationFn: async (eventId: number) => {
      await apiClient.delete(`/events/${eventId}`);
    },
    onSuccess: () => {
      toast.success("Event deleted.");
      queryClient.invalidateQueries({ queryKey: ["events"] });
      setDeleteTarget(null);
    },
    onError: (error) => {
      toast.error(extractApiErrorMessage(error, "Could not delete event."));
    },
  });

  const events = data ?? [];
  const totalSeats = events.reduce((sum, ev) => sum + ev.seats_available, 0);
  const soldOutCount = events.filter((ev) => ev.seats_available === 0).length;

  return (
    <main className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="font-display text-2xl font-extrabold text-slate-900 dark:text-white">
            Admin Event Management
          </h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            Create, edit, delete events, and manage seat inventory.
          </p>
        </div>
        <Button onClick={openCreate}>
          <Plus className="h-4 w-4" />
          New Event
        </Button>
      </div>

      <div className="mb-6 grid grid-cols-1 gap-4 sm:grid-cols-3">
        <Card className="p-4">
          <span className="text-xs font-medium uppercase tracking-wider text-slate-400">
            Upcoming Events
          </span>
          <p className="mt-1 font-display text-2xl font-extrabold text-slate-900 dark:text-white">
            {events.length}
          </p>
        </Card>
        <Card className="p-4">
          <span className="text-xs font-medium uppercase tracking-wider text-slate-400">
            Total Available Seats
          </span>
          <p className="mt-1 font-display text-2xl font-extrabold text-brand-600 dark:text-brand-100">
            {totalSeats}
          </p>
        </Card>
        <Card className="p-4">
          <span className="text-xs font-medium uppercase tracking-wider text-slate-400">
            Sold Out Events
          </span>
          <p className="mt-1 font-display text-2xl font-extrabold text-status-danger">
            {soldOutCount}
          </p>
        </Card>
      </div>

      <div className="space-y-3 md:hidden">
        {events.map((event) => (
          <Card key={event.id} className="space-y-3 p-4">
            <div className="flex items-start justify-between gap-2">
              <div>
                <p className="font-mono text-xs text-slate-400">{event.code}</p>
                <h2 className="font-display text-base font-bold text-slate-900 dark:text-white">
                  {event.name}
                </h2>
              </div>
              <Badge>{event.category}</Badge>
            </div>
            <div className="flex items-center justify-between text-sm text-slate-600 dark:text-slate-300">
              <span>${event.ticket_price}</span>
              <span>{event.seats_available} seats left</span>
            </div>
            <div className="flex flex-wrap gap-2 border-t border-slate-100 pt-3 dark:border-slate-800">
              <Button
                variant="secondary"
                size="sm"
                onClick={() => {
                  setSeatsTarget(event);
                  setSeatsToAdd(10);
                }}
              >
                <PlusCircle className="h-4 w-4" />
                Seats
              </Button>
              <Button
                variant="secondary"
                size="sm"
                onClick={() => openEdit(event)}
              >
                <Pencil className="h-4 w-4" />
                Edit
              </Button>
              <Button
                variant="ghost"
                size="sm"
                onClick={() => setDeleteTarget(event)}
                className="text-status-danger"
              >
                <Trash2 className="h-4 w-4" />
                Delete
              </Button>
            </div>
          </Card>
        ))}
      </div>

      <Card className="hidden overflow-x-auto p-0 md:block">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-slate-200 bg-slate-50 text-xs uppercase text-slate-500 dark:border-slate-800 dark:bg-slate-800/50">
            <tr>
              <th className="px-4 py-3">Code</th>
              <th className="px-4 py-3">Event</th>
              <th className="px-4 py-3">Category</th>
              <th className="px-4 py-3">Price</th>
              <th className="px-4 py-3">Seats</th>
              <th className="px-4 py-3 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
            {(data ?? []).map((event) => (
              <tr key={event.id}>
                <td className="px-4 py-3 font-mono text-xs">{event.code}</td>
                <td className="px-4 py-3 font-medium text-slate-900 dark:text-white">
                  {event.name}
                </td>
                <td className="px-4 py-3">
                  <Badge>{event.category}</Badge>
                </td>
                <td className="px-4 py-3">${event.ticket_price}</td>
                <td className="px-4 py-3">{event.seats_available}</td>
                <td className="px-4 py-3">
                  <div className="flex justify-end gap-2">
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => {
                        setSeatsTarget(event);
                        setSeatsToAdd(10);
                      }}
                    >
                      <PlusCircle className="h-4 w-4" />
                      Seats
                    </Button>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => openEdit(event)}
                    >
                      <Pencil className="h-4 w-4" />
                      Edit
                    </Button>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => setDeleteTarget(event)}
                      className="text-status-danger"
                    >
                      <Trash2 className="h-4 w-4" />
                    </Button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>

      <Modal
        isOpen={isCreateOpen}
        title={editingEvent ? "Edit Event" : "Create Event"}
        onClose={() => setIsCreateOpen(false)}
      >
        <form onSubmit={handleSubmit(saveEvent)} className="space-y-3">
          <Input label="Code" error={errors.code?.message} {...register("code")} />
          <Input label="Name" error={errors.name?.message} {...register("name")} />
          <Input label="Venue" error={errors.venue?.message} {...register("venue")} />
          <Select
            label="Category"
            options={CATEGORY_OPTIONS}
            error={errors.category?.message}
            {...register("category")}
          />
          <Input
            label="Starts at"
            type="datetime-local"
            error={errors.starts_at?.message}
            {...register("starts_at")}
          />
          <div className="grid grid-cols-2 gap-3">
            <Input
              label="Price ($)"
              error={errors.ticket_price?.message}
              {...register("ticket_price")}
            />
            <Input
              label="Seats"
              type="number"
              error={errors.seats_available?.message}
              {...register("seats_available")}
            />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <Button
              type="button"
              variant="secondary"
              onClick={() => setIsCreateOpen(false)}
            >
              Cancel
            </Button>
            <Button type="submit" isLoading={isSubmitting}>
              {editingEvent ? "Save Changes" : "Create Event"}
            </Button>
          </div>
        </form>
      </Modal>

      <Modal
        isOpen={Boolean(seatsTarget)}
        title={`Add Seats: ${seatsTarget?.name ?? ""}`}
        onClose={() => setSeatsTarget(null)}
      >
        <div className="space-y-4">
          <Input
            label="Seats to add"
            type="number"
            min={1}
            value={seatsToAdd}
            onChange={(e) => setSeatsToAdd(Number(e.target.value))}
          />
          <div className="flex justify-end gap-2">
            <Button variant="secondary" onClick={() => setSeatsTarget(null)}>
              Cancel
            </Button>
            <Button
              isLoading={addSeatsMutation.isPending}
              onClick={() => addSeatsMutation.mutate()}
            >
              Add Seats
            </Button>
          </div>
        </div>
      </Modal>

      <Modal
        isOpen={Boolean(deleteTarget)}
        title="Delete Event?"
        onClose={() => setDeleteTarget(null)}
      >
        <p className="text-sm text-slate-600 dark:text-slate-300">
          Delete <strong>{deleteTarget?.name}</strong>? Events with confirmed
          bookings cannot be deleted.
        </p>
        <div className="mt-6 flex justify-end gap-2">
          <Button variant="secondary" onClick={() => setDeleteTarget(null)}>
            Cancel
          </Button>
          <Button
            variant="danger"
            isLoading={deleteMutation.isPending}
            onClick={() =>
              deleteTarget && deleteMutation.mutate(deleteTarget.id)
            }
          >
            Delete
          </Button>
        </div>
      </Modal>
    </main>
  );
}
