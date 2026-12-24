import type { Page, User, UserCreateInput, UserListParams, UserUpdateInput } from "../types";
import { api } from "./client";

export const usersApi = {
  list: (params: UserListParams) => api.get<Page<User>>("/users", { params }).then((r) => r.data),
  create: (body: UserCreateInput) => api.post<User>("/users", body).then((r) => r.data),
  update: (id: number, body: UserUpdateInput) => api.patch<User>(`/users/${id}`, body).then((r) => r.data),
  setStatus: (id: number, is_active: boolean) =>
    api.patch<User>(`/users/${id}/status`, { is_active }).then((r) => r.data),
};
