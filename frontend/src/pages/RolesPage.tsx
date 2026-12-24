import { useQuery } from "@tanstack/react-query";
import { Plus } from "lucide-react";
import { useState } from "react";
import { rolesApi } from "../api/roles";
import { Alert } from "../components/common/Alert";
import { Button } from "../components/common/Button";
import { PageHeader } from "../components/common/PageHeader";
import { SectionLoading } from "../components/common/Spinner";
import { useAuth } from "../features/auth/AuthContext";
import { NewRoleModal } from "../features/roles/NewRoleModal";
import { PermissionEditor } from "../features/roles/PermissionEditor";
import { getErrorMessage } from "../utils/errors";

export default function RolesPage() {
  const { user, can } = useAuth();
  const canManage = can("roles.manage");
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [creating, setCreating] = useState(false);

  const roles = useQuery({ queryKey: ["roles"], queryFn: rolesApi.list });
  const permissions = useQuery({ queryKey: ["permissions"], queryFn: rolesApi.permissions });

  const loading = roles.isLoading || permissions.isLoading;
  const error = roles.error ?? permissions.error;
  const selected = roles.data?.find((r) => r.id === (selectedId ?? roles.data?.[0]?.id));

  return (
    <div>
      <PageHeader
        title="Roles and permissions"
        description="Permissions are checked by the server on every request. Hiding a menu item never replaces that check."
        actions={canManage ? <Button icon={<Plus className="h-4 w-4" />} onClick={() => setCreating(true)}>New role</Button> : undefined}
      />

      {loading ? (
        <SectionLoading label="Loading roles" />
      ) : error ? (
        <Alert>{getErrorMessage(error)}</Alert>
      ) : (
        <div className="grid gap-6 lg:grid-cols-[16rem_1fr]">
          <nav aria-label="Roles" className="self-start rounded-xl border border-line bg-white p-2">
            <ul className="space-y-1">
              {roles.data?.map((role) => (
                <li key={role.id}>
                  <button
                    type="button"
                    onClick={() => setSelectedId(role.id)}
                    aria-current={selected?.id === role.id ? "true" : undefined}
                    className={`flex w-full items-center justify-between rounded-lg px-3 py-2 text-left text-sm font-medium ${selected?.id === role.id ? "bg-primary-50 text-primary-700" : "text-ink-soft hover:bg-surface"}`}
                  >
                    {role.name}
                    <span className="text-xs text-ink-mute">{role.permissions.length}</span>
                  </button>
                </li>
              ))}
            </ul>
          </nav>

          <section className="rounded-xl border border-line bg-white p-6">
            {selected && permissions.data && (
              <PermissionEditor
                key={`${selected.id}-${selected.permissions.length}`}
                role={selected}
                allPermissions={permissions.data}
                myPermissions={new Set(user?.permissions ?? [])}
                canManage={canManage}
              />
            )}
          </section>
        </div>
      )}

      {creating && <NewRoleModal onClose={() => setCreating(false)} onCreated={(r) => setSelectedId(r.id)} />}
    </div>
  );
}
