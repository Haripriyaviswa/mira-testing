import { useQuery } from "@tanstack/react-query";
import { usersApi } from "../api/users";
import { Badge } from "../components/common/Badge";
import { PageHeader } from "../components/common/PageHeader";
import { useAuth } from "../features/auth/AuthContext";
import { formatDateTime, moduleLabel } from "../utils/format";

function StatCard({ label, value, loading }: { label: string; value?: number; loading: boolean }) {
  return (
    <div className="rounded-xl border border-line bg-white p-5">
      <p className="text-sm text-ink-soft">{label}</p>
      <p className="mt-2 text-3xl font-bold tabular-nums text-ink">{loading ? "..." : (value ?? "-")}</p>
    </div>
  );
}

/**
 * Phase 1 dashboard shell. Every number comes from the backend. Clinical and financial
 * statistics arrive with their modules (see the Phase 10 dashboard APIs).
 */
export default function DashboardPage() {
  const { user, can } = useAuth();
  const canSeeUsers = can("users.view");

  const totalUsers = useQuery({ queryKey: ["users", "count", "all"], queryFn: () => usersApi.list({ page: 1, page_size: 1 }), enabled: canSeeUsers });
  const activeUsers = useQuery({ queryKey: ["users", "count", "active"], queryFn: () => usersApi.list({ page: 1, page_size: 1, is_active: true }), enabled: canSeeUsers });

  if (!user) return null;

  const byModule = new Map<string, string[]>();
  for (const code of user.permissions) {
    const key = moduleLabel(code);
    byModule.set(key, [...(byModule.get(key) ?? []), code.split(".").slice(1).join(".").replace(/_/g, " ")]);
  }

  return (
    <div>
      <PageHeader title={`Welcome, ${user.full_name.split(" ")[0]}`} description="Here is your account and what your role lets you do." />

      {canSeeUsers && (
        <div className="mb-6 grid gap-4 sm:grid-cols-2">
          <StatCard label="User accounts" value={totalUsers.data?.total} loading={totalUsers.isLoading} />
          <StatCard label="Active accounts" value={activeUsers.data?.total} loading={activeUsers.isLoading} />
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-[1fr_1.4fr]">
        <section className="rounded-xl border border-line bg-white p-6">
          <h2 className="font-semibold text-ink">Your account</h2>
          <dl className="mt-4 space-y-3 text-sm">
            <div>
              <dt className="text-ink-mute">Email</dt>
              <dd className="font-medium text-ink">{user.email}</dd>
            </div>
            <div>
              <dt className="text-ink-mute">Role</dt>
              <dd className="mt-1 flex flex-wrap gap-1.5">
                {user.roles.length ? user.roles.map((r) => <Badge key={r.id} tone="blue">{r.name}</Badge>) : <span className="text-ink-soft">No role assigned</span>}
              </dd>
            </div>
            <div>
              <dt className="text-ink-mute">Last sign in</dt>
              <dd className="font-medium text-ink">{formatDateTime(user.last_login_at)}</dd>
            </div>
          </dl>
        </section>

        <section className="rounded-xl border border-line bg-white p-6">
          <h2 className="font-semibold text-ink">What you can access</h2>
          {byModule.size === 0 ? (
            <p className="mt-3 text-sm text-ink-soft">No permissions are assigned to your account yet. Ask a hospital administrator to assign a role.</p>
          ) : (
            <ul className="mt-4 divide-y divide-line text-sm">
              {[...byModule.entries()].map(([module, actions]) => (
                <li key={module} className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1 py-2.5">
                  <span className="font-medium text-ink">{module}</span>
                  <span className="text-ink-soft">{actions.join(", ")}</span>
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>
    </div>
  );
}
