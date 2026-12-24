import { useQueryClient } from "@tanstack/react-query";
import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { authApi } from "../../api/auth";
import { UNAUTHORIZED_EVENT } from "../../api/client";
import type { CurrentUser } from "../../types";
import { tokenStorage } from "../../utils/storage";

type Status = "loading" | "authenticated" | "anonymous";

interface AuthContextValue {
  user: CurrentUser | null;
  status: Status;
  sessionExpired: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  /** Replace the stored token (after a password change) and reload the profile. */
  adoptToken: (token: string) => Promise<void>;
  can: (permission: string) => boolean;
  canAny: (permissions: string[]) => boolean;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const queryClient = useQueryClient();
  const [user, setUser] = useState<CurrentUser | null>(null);
  const [status, setStatus] = useState<Status>(tokenStorage.get() ? "loading" : "anonymous");
  const [sessionExpired, setSessionExpired] = useState(false);

  // Restore the session after a page refresh.
  useEffect(() => {
    if (!tokenStorage.get()) return;
    let cancelled = false;
    authApi
      .me()
      .then((me) => {
        if (cancelled) return;
        setUser(me);
        setStatus("authenticated");
      })
      .catch(() => {
        if (cancelled) return;
        tokenStorage.clear();
        setStatus("anonymous");
      });
    return () => {
      cancelled = true;
    };
  }, []);

  // The API client fires this when any request comes back 401 (expired/revoked token).
  useEffect(() => {
    const onUnauthorized = () => {
      setUser(null);
      setStatus("anonymous");
      setSessionExpired(true);
      queryClient.clear();
    };
    window.addEventListener(UNAUTHORIZED_EVENT, onUnauthorized);
    return () => window.removeEventListener(UNAUTHORIZED_EVENT, onUnauthorized);
  }, [queryClient]);

  const login = useCallback(async (email: string, password: string) => {
    const { access_token } = await authApi.login(email, password);
    tokenStorage.set(access_token);
    try {
      const me = await authApi.me();
      setUser(me);
      setStatus("authenticated");
      setSessionExpired(false);
    } catch (error) {
      tokenStorage.clear();
      throw error;
    }
  }, []);

  const logout = useCallback(async () => {
    try {
      await authApi.logout();
    } catch {
      /* the token is discarded locally either way */
    }
    tokenStorage.clear();
    setUser(null);
    setStatus("anonymous");
    setSessionExpired(false);
    queryClient.clear();
  }, [queryClient]);

  const adoptToken = useCallback(async (token: string) => {
    tokenStorage.set(token);
    setUser(await authApi.me());
  }, []);

  const value = useMemo<AuthContextValue>(() => {
    const granted = new Set(user?.permissions ?? []);
    return {
      user,
      status,
      sessionExpired,
      login,
      logout,
      adoptToken,
      can: (permission) => granted.has(permission),
      canAny: (permissions) => permissions.some((p) => granted.has(p)),
    };
  }, [user, status, sessionExpired, login, logout, adoptToken]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside <AuthProvider>");
  return ctx;
}
