import type { CurrentUser, TokenResponse } from "../types";
import { api } from "./client";

export const authApi = {
  login: (email: string, password: string) =>
    api.post<TokenResponse>("/auth/login", { email, password }).then((r) => r.data),
  me: () => api.get<CurrentUser>("/auth/me").then((r) => r.data),
  logout: () => api.post("/auth/logout").then((r) => r.data),
  changePassword: (current_password: string, new_password: string) =>
    api.post<TokenResponse>("/auth/change-password", { current_password, new_password }).then((r) => r.data),
};
