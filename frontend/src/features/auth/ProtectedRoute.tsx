import { Navigate, Outlet, useLocation } from "react-router-dom";
import { FullPageSpinner } from "../../components/common/Spinner";
import { useAuth } from "./AuthContext";

/** Wraps routes that need a signed-in user. */
export function ProtectedRoute() {
  const { status } = useAuth();
  const location = useLocation();

  if (status === "loading") return <FullPageSpinner label="Restoring your session" />;
  if (status === "anonymous") return <Navigate to="/login" replace state={{ from: location }} />;
  return <Outlet />;
}

/** Wraps routes that need at least one of the listed permissions. */
export function PermissionRoute({ anyOf }: { anyOf: string[] }) {
  const { canAny } = useAuth();
  if (!canAny(anyOf)) return <Navigate to="/unauthorized" replace />;
  return <Outlet />;
}
