import { Navigate, Outlet, useLocation } from "react-router-dom";
import { Logo } from "../components/common/Logo";
import { FullPageSpinner } from "../components/common/Spinner";
import { useAuth } from "../features/auth/AuthContext";

export default function AuthLayout() {
  const { status } = useAuth();
  const location = useLocation();
  const from = (location.state as { from?: { pathname: string } } | null)?.from?.pathname ?? "/";

  if (status === "loading") return <FullPageSpinner label="Restoring your session" />;
  if (status === "authenticated") return <Navigate to={from} replace />;

  return (
    <div className="grid min-h-screen lg:grid-cols-[1.05fr_1fr]">
      <section className="relative hidden flex-col justify-between overflow-hidden bg-primary-900 p-12 text-white lg:flex">
        <div className="flex items-center gap-3">
          <Logo className="h-9 w-9" />
          <span className="text-xl font-bold tracking-tight">MediCare HMS</span>
        </div>

        <div>
          <svg viewBox="0 0 600 120" className="mb-10 w-full max-w-xl" fill="none" aria-hidden="true">
            <path
              className="ecg-trace"
              d="M0 70h150l22-44 34 88 26-64 18 20h82l20-38 28 76 22-38h198"
              stroke="#2dd4bf"
              strokeWidth="3"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
          <h1 className="max-w-md text-4xl font-bold leading-tight tracking-tight">
            One record of care, from the front desk to the ward.
          </h1>
          <p className="mt-4 max-w-md text-primary-100">
            Sign in with the account your hospital administrator created for you. Your role decides which areas you can open.
          </p>
        </div>

        <p className="text-sm text-primary-100/80">Patient information is confidential. Access is logged.</p>
      </section>

      <section className="flex items-center justify-center bg-white px-6 py-12">
        <div className="w-full max-w-sm">
          <div className="mb-8 flex items-center gap-2.5 lg:hidden">
            <Logo />
            <span className="text-lg font-bold text-ink">MediCare HMS</span>
          </div>
          <Outlet />
        </div>
      </section>
    </div>
  );
}
