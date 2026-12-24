/**
 * Access-token storage. sessionStorage keeps the user signed in across page refreshes
 * but not after the browser tab is closed, which suits shared hospital workstations.
 * Swap this file to change the strategy (e.g. httpOnly cookies when deploying with HTTPS).
 */
const KEY = "medicare.access_token";

export const tokenStorage = {
  get(): string | null {
    try {
      return sessionStorage.getItem(KEY);
    } catch {
      return null;
    }
  },
  set(token: string): void {
    try {
      sessionStorage.setItem(KEY, token);
    } catch {
      /* storage unavailable: user will need to sign in again after refresh */
    }
  },
  clear(): void {
    try {
      sessionStorage.removeItem(KEY);
    } catch {
      /* ignore */
    }
  },
};
