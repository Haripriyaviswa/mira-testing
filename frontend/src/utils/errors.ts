import axios from "axios";

interface ValidationIssue {
  loc?: (string | number)[];
  msg?: string;
}

/** Turn any thrown value into a message that is safe and useful to show a person. */
export function getErrorMessage(error: unknown, fallback = "Something went wrong. Please try again."): string {
  if (axios.isAxiosError(error)) {
    if (!error.response) {
      return "Cannot reach the server. Check your connection and that the backend is running.";
    }
    const detail = (error.response.data as { detail?: unknown } | undefined)?.detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) {
      return (detail as ValidationIssue[])
        .map((issue) => {
          const field = issue.loc?.filter((p) => p !== "body").slice(-1)[0];
          const msg = (issue.msg ?? "Invalid value").replace(/^Value error, /, "");
          return field ? `${String(field).replace(/_/g, " ")}: ${msg}` : msg;
        })
        .join(". ");
    }
    if (error.response.status >= 500) return "The server had a problem. Please try again shortly.";
  }
  return fallback;
}

export function getErrorCode(error: unknown): string | undefined {
  if (axios.isAxiosError(error)) {
    return (error.response?.data as { code?: string } | undefined)?.code;
  }
  return undefined;
}
