import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { usersApi } from "../../api/users";
import { Alert } from "../../components/common/Alert";
import { Button } from "../../components/common/Button";
import { Modal } from "../../components/common/Modal";
import { PasswordField } from "../../components/forms/PasswordField";
import { TextField } from "../../components/forms/TextField";
import type { Role, User } from "../../types";
import { getErrorMessage } from "../../utils/errors";
import { passwordRules } from "../auth/schemas";

const baseShape = {
  full_name: z.string().trim().min(2, "Enter the person's full name").max(150),
  email: z.string().trim().min(1, "Enter an email address").email("Enter a valid email address"),
  role_ids: z.array(z.number()),
};
const createSchema = z.object({ ...baseShape, password: passwordRules });
const editSchema = z.object({ ...baseShape, password: z.string().optional() });
type FormValues = z.infer<typeof createSchema>;

interface Props {
  user?: User; // present when editing
  /** Roles the current user is allowed to hand out. */
  assignableRoles: Role[];
  /** Editing yourself: roles cannot be changed. */
  isSelf?: boolean;
  onClose: () => void;
}

export function UserFormModal({ user, assignableRoles, isSelf = false, onClose }: Props) {
  const queryClient = useQueryClient();
  const editing = Boolean(user);
  const [serverError, setServerError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    watch,
    setValue,
    formState: { errors },
  } = useForm<FormValues>({
    resolver: zodResolver(editing ? (editSchema as unknown as typeof createSchema) : createSchema),
    defaultValues: {
      full_name: user?.full_name ?? "",
      email: user?.email ?? "",
      password: "",
      role_ids: user?.roles.map((r) => r.id) ?? [],
    },
  });
  const selected = watch("role_ids");

  const mutation = useMutation({
    mutationFn: (values: FormValues) =>
      user
        ? usersApi.update(user.id, {
            full_name: values.full_name,
            email: values.email,
            ...(isSelf ? {} : { role_ids: values.role_ids }),
          })
        : usersApi.create({ full_name: values.full_name, email: values.email, password: values.password, role_ids: values.role_ids }),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ["users"] });
      onClose();
    },
    onError: (e) => setServerError(getErrorMessage(e)),
  });

  const toggleRole = (id: number) =>
    setValue("role_ids", selected.includes(id) ? selected.filter((r) => r !== id) : [...selected, id], { shouldDirty: true });

  return (
    <Modal title={editing ? "Edit user" : "Add user"} onClose={onClose}>
      <form onSubmit={handleSubmit((v) => { setServerError(null); mutation.mutate(v); })} noValidate className="space-y-4">
        {serverError && <Alert>{serverError}</Alert>}
        <TextField label="Full name" autoComplete="off" error={errors.full_name?.message} {...register("full_name")} />
        <TextField label="Email" type="email" autoComplete="off" error={errors.email?.message} {...register("email")} />
        {!editing && (
          <PasswordField
            label="Temporary password"
            autoComplete="new-password"
            hint="At least 10 characters, with a letter and a number. Share it securely; the person can change it after signing in."
            error={errors.password?.message}
            {...register("password")}
          />
        )}

        <fieldset disabled={isSelf}>
          <legend className="mb-1.5 text-sm font-medium text-ink">Roles</legend>
          {isSelf && <p className="mb-2 text-xs text-ink-mute">You cannot change your own roles.</p>}
          <div className="grid gap-2 sm:grid-cols-2">
            {assignableRoles.map((role) => (
              <label key={role.id} className={`flex cursor-pointer items-center gap-2 rounded-lg border px-3 py-2 text-sm ${selected.includes(role.id) ? "border-primary-600 bg-primary-50" : "border-line"} ${isSelf ? "opacity-60" : ""}`}>
                <input type="checkbox" checked={selected.includes(role.id)} onChange={() => toggleRole(role.id)} className="h-4 w-4 accent-primary-600" />
                {role.name}
              </label>
            ))}
          </div>
          {assignableRoles.length === 0 && <p className="text-sm text-ink-soft">No roles available to assign.</p>}
        </fieldset>

        <div className="flex justify-end gap-2 pt-2">
          <Button type="button" variant="secondary" onClick={onClose}>Cancel</Button>
          <Button type="submit" loading={mutation.isPending}>{editing ? "Save changes" : "Create user"}</Button>
        </div>
      </form>
    </Modal>
  );
}
