import { Loader2 } from "lucide-react";

export function Spinner({ className = "h-5 w-5" }: { className?: string }) {
  return <Loader2 className={`${className} animate-spin`} aria-hidden="true" />;
}

export function FullPageSpinner({ label = "Loading" }: { label?: string }) {
  return (
    <div className="flex h-full min-h-screen items-center justify-center gap-3 text-ink-soft" role="status">
      <Spinner className="h-6 w-6 text-primary-600" />
      <span>{label}</span>
    </div>
  );
}

export function SectionLoading({ label = "Loading" }: { label?: string }) {
  return (
    <div className="flex items-center justify-center gap-3 py-16 text-ink-soft" role="status">
      <Spinner className="h-5 w-5 text-primary-600" />
      <span>{label}</span>
    </div>
  );
}
