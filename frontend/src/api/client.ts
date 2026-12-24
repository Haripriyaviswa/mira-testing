import axios from "axios";
import { tokenStorage } from "../utils/storage";

export const UNAUTHORIZED_EVENT = "medicare:unauthorized";

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1",
  timeout: 15000,
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config) => {
  const token = tokenStorage.get();
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const isLogin = axios.isAxiosError(error) && error.config?.url?.includes("/auth/login");
    if (axios.isAxiosError(error) && error.response?.status === 401 && !isLogin) {
      // Token expired or revoked: clear it and let the auth provider send the user to login.
      tokenStorage.clear();
      window.dispatchEvent(new Event(UNAUTHORIZED_EVENT));
    }
    return Promise.reject(error);
  },
);
