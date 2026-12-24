import { Route, Routes } from "react-router-dom";
import { PermissionRoute, ProtectedRoute } from "../features/auth/ProtectedRoute";
import AuthLayout from "../layouts/AuthLayout";
import DashboardLayout from "../layouts/DashboardLayout";
import DashboardPage from "../pages/DashboardPage";
import LoginPage from "../pages/LoginPage";
import NotFoundPage from "../pages/NotFoundPage";
import ProfilePage from "../pages/ProfilePage";
import RolesPage from "../pages/RolesPage";
import UnauthorizedPage from "../pages/UnauthorizedPage";
import UsersPage from "../pages/UsersPage";

export function AppRoutes() {
  return (
    <Routes>
      <Route element={<AuthLayout />}>
        <Route path="/login" element={<LoginPage />} />
      </Route>

      <Route element={<ProtectedRoute />}>
        <Route element={<DashboardLayout />}>
          <Route index element={<DashboardPage />} />
          <Route path="profile" element={<ProfilePage />} />
          <Route path="unauthorized" element={<UnauthorizedPage />} />

          <Route element={<PermissionRoute anyOf={["users.view", "users.manage"]} />}>
            <Route path="users" element={<UsersPage />} />
          </Route>
          <Route element={<PermissionRoute anyOf={["roles.view", "roles.manage"]} />}>
            <Route path="roles" element={<RolesPage />} />
          </Route>

          <Route path="*" element={<NotFoundPage />} />
        </Route>
      </Route>

    </Routes>
  );
}
