import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { authApi } from "../api/auth";
import { Alert } from "../components/common/Alert";
import { Badge } from "../components/common/Badge";
import { Button } from "../components/common/Button";
import { PageHeader } from "../components/common/PageHeader";
import { PasswordField } from "../components/forms/PasswordField";
import { useAuth } from "../features/auth/AuthContext";
import { changePasswordSchema, type ChangePasswordForm } from "../features/auth/schemas";
import { formatDateTime } from "../utils/format";
import { getErrorMessage } from "../utils/errors";

export default function ProfilePage() {
  const { user, adoptToken } = useAuth();
  const [error, setError] = useState<string | null>(null);
  const [done, setDone] = useState(false);

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<ChangePasswordForm>({ resolver: zodResolver(changePasswordSchema) });

  const onSubmit = async (values: ChangePasswordForm) => {
    setError(null);
    setDone(false);
    try {
      const token = await authApi.changePassword(values.current_password, values.new_password);
      await adoptToken(token.access_token); // old token is revoked; keep this session alive
      reset();
      setDone(true);
    } catch (e) {
      setError(getErrorMessage(e));
    }
  };

  if (!user) return null;

  return (
    <div>
      <PageHeader title="Profile" description="Your account details and password." />
      <div className="grid gap-6 lg:grid-cols-2">
        <section className="rounded-xl border border-line bg-white p-6">
          <h2 className="font-semibold text-ink">Account</h2>
          <dl className="mt-4 space-y-3 text-sm">
            <div><dt className="text-ink-mute">Name</dt><dd className="font-medium">{user.full_name}</dd></div>
            <div><dt className="text-ink-mute">Email</dt><dd className="font-medium">{user.email}</dd></div>
            <div>
              <dt className="text-ink-mute">Roles</dt>
              <dd className="mt-1 flex flex-wrap gap-1.5">{user.roles.map((r) => <Badge key={r.id} tone="blue">{r.name}</Badge>)}</dd>
            </div>
            <div><dt className="text-ink-mute">Last sign in</dt><dd className="font-medium">{formatDateTime(user.last_login_at)}</dd></div>
          </dl>
        </section>

        <section className="rounded-xl border border-line bg-white p-6">
          <h2 className="font-semibold text-ink">Change password</h2>
          <form onSubmit={handleSubmit(onSubmit)} noValidate className="mt-4 space-y-4">
            {error && <Alert>{error}</Alert>}
            {done && <Alert tone="success">Password changed. Other devices have been signed out.</Alert>}
            <PasswordField label="Current password" autoComplete="current-password" error={errors.current_password?.message} {...register("current_password")} />
            <PasswordField label="New password" autoComplete="new-password" hint="At least 10 characters, with a letter and a number." error={errors.new_password?.message} {...register("new_password")} />
            <PasswordField label="Repeat new password" autoComplete="new-password" error={errors.confirm_password?.message} {...register("confirm_password")} />
            <Button type="submit" loading={isSubmitting}>Change password</Button>
          </form>
        </section>
      </div>
    </div>
  );
}
