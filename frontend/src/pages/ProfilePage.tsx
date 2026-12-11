import { useEffect } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { useQuery } from "@tanstack/react-query";
import { Mail, MapPin, Phone, Shield, User as UserIcon } from "lucide-react";
import { toast } from "sonner";
import { z } from "zod";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { Card } from "../components/ui/Card";
import { Input } from "../components/ui/Input";
import { useAuth } from "../context/AuthContext";
import { apiClient, extractApiErrorMessage } from "../lib/apiClient";
import type { User } from "../types/api";

const profileSchema = z.object({
  name: z.string().min(1, "Full name is required").max(120),
  phone: z.string().max(32, "Phone must be at most 32 characters").optional(),
  location: z
    .string()
    .max(120, "Location must be at most 120 characters")
    .optional(),
});

type ProfileFormValues = z.infer<typeof profileSchema>;

export function ProfilePage() {
  const { user, updateUser } = useAuth();

  const { data: profile } = useQuery({
    queryKey: ["auth", "me"],
    queryFn: async () => {
      const { data } = await apiClient.get<User>("/auth/me");
      return data;
    },
    initialData: user ?? undefined,
  });

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<ProfileFormValues>({
    resolver: zodResolver(profileSchema),
    defaultValues: {
      name: profile?.name ?? "",
      phone: profile?.phone ?? "",
      location: profile?.location ?? "",
    },
  });

  useEffect(() => {
    if (profile) {
      reset({
        name: profile.name,
        phone: profile.phone ?? "",
        location: profile.location ?? "",
      });
    }
  }, [profile, reset]);

  const onSubmit = async (values: ProfileFormValues) => {
    try {
      const { data } = await apiClient.put<User>("/auth/me", {
        name: values.name,
        phone: values.phone || null,
        location: values.location || null,
      });
      updateUser(data);
      toast.success("Profile updated.");
    } catch (error) {
      toast.error(extractApiErrorMessage(error, "Could not update profile."));
    }
  };

  return (
    <main className="mx-auto max-w-3xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="mb-6">
        <h1 className="font-display text-2xl font-extrabold text-slate-900 dark:text-white">
          My Profile
        </h1>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
          Manage your contact details and location for event bookings.
        </p>
      </div>

      <Card className="p-6 sm:p-8">
        <div className="mb-6 flex flex-wrap items-center justify-between gap-4 border-b border-slate-100 pb-5 dark:border-slate-800">
          <div className="flex items-center gap-3">
            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-slate-900 text-sky-400 dark:bg-sky-950">
              <UserIcon className="h-6 w-6" />
            </div>
            <div>
              <h2 className="font-display text-lg font-bold text-slate-900 dark:text-white">
                {profile?.name ?? user?.name}
              </h2>
              <p className="flex items-center gap-1.5 text-sm text-slate-500 dark:text-slate-400">
                <Mail className="h-3.5 w-3.5" />
                {profile?.email ?? user?.email}
              </p>
            </div>
          </div>

          <Badge tone={profile?.role === "admin" ? "blue" : "slate"}>
            <Shield className="h-3.5 w-3.5" />
            {profile?.role ?? user?.role}
          </Badge>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <Input
            label="Full Name"
            placeholder="Indrakumar M"
            error={errors.name?.message}
            {...register("name")}
          />

          <Input
            label="Email Address"
            value={profile?.email ?? user?.email ?? ""}
            disabled
            className="cursor-not-allowed bg-slate-100 text-slate-500 dark:bg-slate-800"
          />

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div>
              <Input
                label="Phone Number"
                placeholder="+91 98765 43210"
                error={errors.phone?.message}
                {...register("phone")}
              />
              <p className="mt-1 flex items-center gap-1 text-xs text-slate-400">
                <Phone className="h-3 w-3" /> Used for booking alerts
              </p>
            </div>

            <div>
              <Input
                label="Location"
                placeholder="Chennai, India"
                error={errors.location?.message}
                {...register("location")}
              />
              <p className="mt-1 flex items-center gap-1 text-xs text-slate-400">
                <MapPin className="h-3 w-3" /> Your city or region
              </p>
            </div>
          </div>

          <div className="flex justify-end pt-2">
            <Button type="submit" isLoading={isSubmitting}>
              Save Profile
            </Button>
          </div>
        </form>
      </Card>
    </main>
  );
}
