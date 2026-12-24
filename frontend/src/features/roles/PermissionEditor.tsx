import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useMemo, useState } from "react";
import { rolesApi } from "../../api/roles";
import { Alert } from "../../components/common/Alert";
import { Badge } from "../../components/common/Badge";
import { Button } from "../../components/common/Button";
import type { Permission, Role } from "../../types";
import { getErrorMessage } from "../../utils/errors";
import { moduleLabel } from "../../utils/format";

interface Props {
  role: Role;
  allPermissions: Permission[];
  /** Permission codes the signed-in user holds; they can only grant these. */
  myPermissions: Set<string>;
  canManage: boolean;
}

export function PermissionEditor({ role, allPermissions, myPermissions, canManage }: Props) {
  const queryClient = useQueryClient();
  const initial = useMemo(() => new Set(role.permissions.map((p) => p.id)), [role]);
  const [selected, setSelected] = useState<Set<number>>(initial);
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);

  const locked = role.name === "Super Admin";
  // You can only edit a role whose current permissions are all within your own reach.
  const withinReach = role.permissions.every((p) => myPermissions.has(p.code));
  const editable = canManage && !locked && withinReach;

  const grouped = useMemo(() => {
    const map = new Map<string, Permission[]>();
    for (const p of allPermissions) map.set(moduleLabel(p.code), [...(map.get(moduleLabel(p.code)) ?? []), p]);
    return [...map.entries()];
  }, [allPermissions]);

  const dirty = selected.size !== initial.size || [...selected].some((id) => !initial.has(id));

  const save = useMutation({
    mutationFn: () => rolesApi.setPermissions(role.id, [...selected]),
    onSuccess: async () => {
      setError(null);
      setSaved(true);
      await queryClient.invalidateQueries({ queryKey: ["roles"] });
    },
    onError: (e) => setError(getErrorMessage(e)),
  });

  const toggle = (id: number) => {
    setSaved(false);
    setSelected((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  };

  return (
    <div>
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="flex items-center gap-2 text-lg font-semibold text-ink">
            {role.name} {role.is_system && <Badge tone="gray">System role</Badge>}
          </h2>
          {role.description && <p className="text-sm text-ink-soft">{role.description}</p>}
        </div>
        {editable && (
          <Button loading={save.isPending} disabled={!dirty} onClick={() => save.mutate()}>Save permissions</Button>
        )}
      </div>

      {locked && <div className="mb-4"><Alert tone="info">The Super Admin role always has every permission and cannot be changed.</Alert></div>}
      {!locked && canManage && !withinReach && (
        <div className="mb-4"><Alert tone="info">This role has permissions you do not hold, so you cannot edit it.</Alert></div>
      )}
      {error && <div className="mb-4"><Alert>{error}</Alert></div>}
      {saved && <div className="mb-4"><Alert tone="success">Permissions saved.</Alert></div>}

      <div className="space-y-5">
        {grouped.map(([module, perms]) => (
          <fieldset key={module} disabled={!editable}>
            <legend className="mb-2 text-sm font-semibold text-ink">{module}</legend>
            <div className="grid gap-2 sm:grid-cols-2">
              {perms.map((p) => {
                const checked = selected.has(p.id);
                const blocked = editable && !checked && !myPermissions.has(p.code);
                return (
                  <label key={p.id} className={`flex items-start gap-2 rounded-lg border px-3 py-2 text-sm ${checked ? "border-primary-600 bg-primary-50" : "border-line"} ${blocked ? "opacity-50" : ""} ${editable ? "cursor-pointer" : ""}`}>
                    <input
                      type="checkbox"
                      checked={checked}
                      disabled={blocked}
                      onChange={() => toggle(p.id)}
                      className="mt-0.5 h-4 w-4 accent-primary-600"
                    />
                    <span>
                      <span className="block font-medium text-ink">{p.code}</span>
                      {p.description && <span className="block text-xs text-ink-soft">{p.description}</span>}
                    </span>
                  </label>
                );
              })}
            </div>
          </fieldset>
        ))}
      </div>
    </div>
  );
}
