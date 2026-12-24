import type { Permission, Role } from "../types";
import { api } from "./client";

export const rolesApi = {
  list: () => api.get<Role[]>("/roles").then((r) => r.data),
  permissions: () => api.get<Permission[]>("/permissions").then((r) => r.data),
  create: (body: { name: string; description?: string; permission_ids: number[] }) =>
    api.post<Role>("/roles", body).then((r) => r.data),
  setPermissions: (id: number, permission_ids: number[]) =>
    api.put<Role>(`/roles/${id}/permissions`, { permission_ids }).then((r) => r.data),
};
