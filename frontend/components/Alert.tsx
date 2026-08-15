import type { ReactNode } from "react";

type AlertTone = "error" | "success";

interface AlertProps {
  tone: AlertTone;
  children: ReactNode;
}

const toneStyles: Record<AlertTone, string> = {
  error:
    "border-red-200 bg-red-50 text-red-700 dark:border-red-900/60 dark:bg-red-950/40 dark:text-red-300",
  success:
    "border-emerald-200 bg-emerald-50 text-emerald-700 dark:border-emerald-900/60 dark:bg-emerald-950/40 dark:text-emerald-300",
};

export default function Alert({ tone, children }: AlertProps) {
  return (
    <p
      role="alert"
      className={`rounded-lg border px-4 py-3 text-sm ${toneStyles[tone]}`}
    >
      {tone === "error" ? "⚠️ " : "✅ "}
      {children}
    </p>
  );
}
