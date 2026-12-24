import { ShieldAlert } from "lucide-react";
import { Link } from "react-router-dom";

export default function UnauthorizedPage() {
  return (
    <div className="mx-auto max-w-md py-20 text-center">
      <ShieldAlert className="mx-auto h-10 w-10 text-red-600" aria-hidden="true" />
      <h1 className="mt-4 text-2xl font-bold text-ink">You do not have access to this page</h1>
      <p className="mt-2 text-sm text-ink-soft">Your role does not include this area. If you need it, ask a hospital administrator to update your permissions.</p>
      <Link to="/" className="mt-6 inline-block rounded-lg bg-primary-600 px-4 py-2 text-sm font-semibold text-white hover:bg-primary-700">
        Back to dashboard
      </Link>
    </div>
  );
}
