import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { rolesApi } from "../../api/roles";
import { Alert } from "../../components/common/Alert";
import { Button } from "../../components/common/Button";
import { Modal } from "../../components/common/Modal";
import { TextField } from "../../components/forms/TextField";
import type { Role } from "../../types";
import { getErrorMessage } from "../../utils/errors";

const schema = z.object({
  name: z.string().trim().min(2, "Enter a role name").max(50, "Use at most 50 characters"),
  description: z.string().trim().max(255).optional(),
});
type Values = z.infer<typeof schema>;

export function NewRoleModal({ onClose, onCreated }: { onClose: () => void; onCreated: (role: Role) => void }) {
  const queryClient = useQueryClient();
  const [serverError, setServerError] = useState<string | null>(null);
  const { register, handleSubmit, formState: { errors } } = useForm<Values>({ resolver: zodResolver(schema) });

  const create = useMutation({
    mutationFn: (v: Values) => rolesApi.create({ name: v.name, description: v.description || undefined, permission_ids: [] }),
    onSuccess: async (role) => {
      await queryClient.invalidateQueries({ queryKey: ["roles"] });
      onCreated(role);
      onClose();
    },
    onError: (e) => setServerError(getErrorMessage(e)),
  });

  return (
    <Modal title="New role" size="sm" onClose={onClose}>
      <form onSubmit={handleSubmit((v) => { setServerError(null); create.mutate(v); })} noValidate className="space-y-4">
        {serverError && <Alert>{serverError}</Alert>}
        <TextField label="Role name" error={errors.name?.message} {...register("name")} />
        <TextField label="Description" hint="Optional" error={errors.description?.message} {...register("description")} />
        <p className="text-xs text-ink-mute">The role starts with no permissions. Choose them after it is created.</p>
        <div className="flex justify-end gap-2">
          <Button type="button" variant="secondary" onClick={onClose}>Cancel</Button>
          <Button type="submit" loading={create.isPending}>Create role</Button>
        </div>
      </form>
    </Modal>
  );
}
