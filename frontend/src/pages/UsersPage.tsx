import { keepPreviousData, useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Pencil, Plus, Power, Search } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { rolesApi } from "../api/roles";
import { usersApi } from "../api/users";
import { Alert } from "../components/common/Alert";
import { Badge } from "../components/common/Badge";
import { Button } from "../components/common/Button";
import { EmptyState } from "../components/common/EmptyState";
import { Modal } from "../components/common/Modal";
import { PageHeader } from "../components/common/PageHeader";
import { SectionLoading } from "../components/common/Spinner";
import { useAuth } from "../features/auth/AuthContext";
import { UserFormModal } from "../features/users/UserFormModal";
import type { User } from "../types";
import { getErrorMessage } from "../utils/errors";
import { formatDateTime } from "../utils/format";

const PAGE_SIZE = 10;

export default function UsersPage() {
  const { user: me, can } = useAuth();
  const queryClient = useQueryClient();
  const canManage = can("users.manage");

  const [searchInput, setSearchInput] = useState("");
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState<"all" | "active" | "inactive">("all");
  const [page, setPage] = useState(1);
  const [form, setForm] = useState<{ user?: User } | null>(null);
  const [toggleTarget, setToggleTarget] = useState<User | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);

  // Wait for typing to pause before querying the server.
  useEffect(() => {
    const t = setTimeout(() => { setSearch(searchInput.trim()); setPage(1); }, 300);
    return () => clearTimeout(t);
  }, [searchInput]);

  const users = useQuery({
    queryKey: ["users", { page, search, status }],
    queryFn: () => usersApi.list({ page, page_size: PAGE_SIZE, search: search || undefined, is_active: status === "all" ? undefined : status === "active" }),
    placeholderData: keepPreviousData,
  });

  const roles = useQuery({ queryKey: ["roles"], queryFn: rolesApi.list, enabled: canManage });

  // Only offer roles whose permissions the current user fully holds (the server enforces this too).
  const assignableRoles = useMemo(() => {
    const mine = new Set(me?.permissions ?? []);
    return (roles.data ?? []).filter((r) => r.permissions.every((p) => mine.has(p.code)));
  }, [roles.data, me]);

  const toggle = useMutation({
    mutationFn: (u: User) => usersApi.setStatus(u.id, !u.is_active),
    onSuccess: async () => {
      setToggleTarget(null);
      await queryClient.invalidateQueries({ queryKey: ["users"] });
    },
    onError: (e) => setActionError(getErrorMessage(e)),
  });

  const data = users.data;

  return (
    <div>
      <PageHeader
        title="User management"
        description="Create staff accounts, assign roles and deactivate access. Public sign-up is disabled."
        actions={canManage ? <Button icon={<Plus className="h-4 w-4" />} onClick={() => setForm({})}>Add user</Button> : undefined}
      />

      <div className="mb-4 flex flex-wrap items-center gap-3">
        <div className="relative w-full max-w-xs">
          <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-ink-mute" aria-hidden="true" />
          <input
            type="search"
            value={searchInput}
            onChange={(e) => setSearchInput(e.target.value)}
            placeholder="Search name or email"
            aria-label="Search users"
            className="w-full rounded-lg border border-line bg-white py-2 pl-9 pr-3 text-sm focus:border-primary-600"
          />
        </div>
        <select
          value={status}
          onChange={(e) => { setStatus(e.target.value as typeof status); setPage(1); }}
          aria-label="Filter by status"
          className="rounded-lg border border-line bg-white px-3 py-2 text-sm"
        >
          <option value="all">All statuses</option>
          <option value="active">Active</option>
          <option value="inactive">Deactivated</option>
        </select>
      </div>

      {actionError && <div className="mb-4"><Alert>{actionError}</Alert></div>}

      <div className="overflow-hidden rounded-xl border border-line bg-white">
        {users.isLoading ? (
          <SectionLoading label="Loading users" />
        ) : users.isError ? (
          <div className="p-6"><Alert>{getErrorMessage(users.error)}</Alert></div>
        ) : data && data.items.length === 0 ? (
          <EmptyState title="No users found" description={search || status !== "all" ? "Try a different search or filter." : "Add the first user account to get started."} />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-line bg-surface text-ink-soft">
                <tr>
                  <th scope="col" className="px-4 py-3 font-medium">Name</th>
                  <th scope="col" className="px-4 py-3 font-medium">Roles</th>
                  <th scope="col" className="px-4 py-3 font-medium">Status</th>
                  <th scope="col" className="px-4 py-3 font-medium">Last sign in</th>
                  {canManage && <th scope="col" className="px-4 py-3 text-right font-medium">Actions</th>}
                </tr>
              </thead>
              <tbody className="divide-y divide-line">
                {data?.items.map((u) => {
                  const isSelf = u.id === me?.id;
                  return (
                    <tr key={u.id}>
                      <td className="px-4 py-3">
                        <p className="font-medium text-ink">{u.full_name}{isSelf && <span className="ml-2 text-xs text-ink-mute">(you)</span>}</p>
                        <p className="text-ink-mute">{u.email}</p>
                      </td>
                      <td className="px-4 py-3">
                        <div className="flex flex-wrap gap-1.5">
                          {u.roles.length ? u.roles.map((r) => <Badge key={r.id} tone="blue">{r.name}</Badge>) : <span className="text-ink-mute">None</span>}
                        </div>
                      </td>
                      <td className="px-4 py-3">{u.is_active ? <Badge tone="teal">Active</Badge> : <Badge tone="red">Deactivated</Badge>}</td>
                      <td className="whitespace-nowrap px-4 py-3 text-ink-soft">{formatDateTime(u.last_login_at)}</td>
                      {canManage && (
                        <td className="px-4 py-3">
                          <div className="flex justify-end gap-1">
                            <Button variant="ghost" className="px-2.5" icon={<Pencil className="h-4 w-4" />} onClick={() => setForm({ user: u })} aria-label={`Edit ${u.full_name}`}>Edit</Button>
                            {!isSelf && (
                              <Button variant="ghost" className="px-2.5" icon={<Power className="h-4 w-4" />} onClick={() => { setActionError(null); setToggleTarget(u); }} aria-label={`${u.is_active ? "Deactivate" : "Activate"} ${u.full_name}`}>
                                {u.is_active ? "Deactivate" : "Activate"}
                              </Button>
                            )}
                          </div>
                        </td>
                      )}
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}

        {data && data.total > 0 && (
          <div className="flex items-center justify-between border-t border-line px-4 py-3 text-sm text-ink-soft">
            <span>{data.total} {data.total === 1 ? "user" : "users"}</span>
            <div className="flex items-center gap-2">
              <Button variant="secondary" disabled={page <= 1} onClick={() => setPage((p) => p - 1)}>Previous</Button>
              <span>Page {data.page} of {data.pages}</span>
              <Button variant="secondary" disabled={page >= data.pages} onClick={() => setPage((p) => p + 1)}>Next</Button>
            </div>
          </div>
        )}
      </div>

      {form && (
        <UserFormModal
          user={form.user}
          assignableRoles={assignableRoles}
          isSelf={form.user?.id === me?.id}
          onClose={() => setForm(null)}
        />
      )}

      {toggleTarget && (
        <Modal title={toggleTarget.is_active ? "Deactivate user" : "Activate user"} size="sm" onClose={() => setToggleTarget(null)}>
          <p className="text-sm text-ink-soft">
            {toggleTarget.is_active
              ? `${toggleTarget.full_name} will be signed out and unable to sign in until reactivated.`
              : `${toggleTarget.full_name} will be able to sign in again.`}
          </p>
          <div className="mt-5 flex justify-end gap-2">
            <Button variant="secondary" onClick={() => setToggleTarget(null)}>Cancel</Button>
            <Button variant={toggleTarget.is_active ? "danger" : "primary"} loading={toggle.isPending} onClick={() => toggle.mutate(toggleTarget)}>
              {toggleTarget.is_active ? "Deactivate" : "Activate"}
            </Button>
          </div>
        </Modal>
      )}
    </div>
  );
}
