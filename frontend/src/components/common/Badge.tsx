import type { ReactNode } from "react";

type Tone = "blue" | "teal" | "gray" | "red";

const tones: Record<Tone, string> = {
  blue: "bg-primary-50 text-primary-700",
  teal: "bg-accent-50 text-accent-700",
  gray: "bg-surface text-ink-soft border border-line",
  red: "bg-red-50 text-red-700",
};

export function Badge({ tone = "gray", children }: { tone?: Tone; children: ReactNode }) {
  return <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${tones[tone]}`}>{children}</span>;
}
