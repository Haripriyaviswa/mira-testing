const TIMEZONE = import.meta.env.VITE_HOSPITAL_TIMEZONE ?? "Asia/Kolkata";

export function formatDateTime(iso: string | null | undefined): string {
  if (!iso) return "Never";
  return new Intl.DateTimeFormat("en-GB", {
    dateStyle: "medium",
    timeStyle: "short",
    timeZone: TIMEZONE,
  }).format(new Date(iso));
}

export function formatDate(iso: string | null | undefined): string {
  if (!iso) return "-";
  return new Intl.DateTimeFormat("en-GB", { dateStyle: "medium", timeZone: TIMEZONE }).format(new Date(iso));
}

export function initials(name: string): string {
  return name
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0]!.toUpperCase())
    .join("");
}

/** "medical_records.view" -> module "Medical records" */
export function moduleLabel(code: string): string {
  const module = code.split(".")[0] ?? code;
  const text = module.replace(/_/g, " ");
  return text.charAt(0).toUpperCase() + text.slice(1);
}
