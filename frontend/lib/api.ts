/**
 * Typed API client for the FastAPI backend.
 *
 * All backend calls live here so components never scatter raw fetch()
 * calls. The base URL comes from NEXT_PUBLIC_API_BASE_URL (see
 * .env.example) and defaults to the local FastAPI dev server.
 */

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

/** Error thrown for any failed API call, with a human-readable message. */
export class ApiError extends Error {
  readonly status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

export interface TranscriptResponse {
  transcript: string;
  word_count: number;
  character_count: number;
}

export interface GenerateNotesRequest {
  transcript: string;
  note_style: string;
  model_name: string;
  temperature: number;
  max_output_tokens: number;
}

export interface GenerateNotesResponse {
  markdown: string;
}

/**
 * Extract a human-readable message from a FastAPI error response.
 * FastAPI returns {"detail": string} for HTTPException and
 * {"detail": [...]} for validation errors.
 */
async function extractErrorMessage(res: Response): Promise<string> {
  try {
    const data: unknown = await res.json();
    if (typeof data === "object" && data !== null && "detail" in data) {
      const detail = (data as { detail: unknown }).detail;
      if (typeof detail === "string" && detail.length > 0) {
        return detail;
      }
      if (Array.isArray(detail)) {
        const messages = detail
          .map((item: unknown) => {
            if (
              typeof item === "object" &&
              item !== null &&
              "msg" in item &&
              typeof (item as { msg: unknown }).msg === "string"
            ) {
              return (item as { msg: string }).msg;
            }
            return "";
          })
          .filter(Boolean);
        if (messages.length > 0) {
          return messages.join("; ");
        }
      }
    }
  } catch {
    // Response body was not JSON; fall through to the generic message.
  }
  return `Request failed (${res.status}).`;
}

async function request<T>(
  path: string,
  init: RequestInit,
  timeoutMs: number,
): Promise<T> {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), timeoutMs);

  try {
    const res = await fetch(`${API_BASE_URL}${path}`, {
      ...init,
      signal: controller.signal,
      headers: {
        "Content-Type": "application/json",
        ...init.headers,
      },
    });

    if (!res.ok) {
      throw new ApiError(await extractErrorMessage(res), res.status);
    }

    return (await res.json()) as T;
  } catch (err) {
    if (err instanceof ApiError) {
      throw err;
    }
    if (err instanceof DOMException && err.name === "AbortError") {
      throw new ApiError("Request timed out. Please try again.", 0);
    }
    throw new ApiError(
      "Could not reach the backend. Make sure it is running on " +
        API_BASE_URL +
        ".",
      0,
    );
  } finally {
    clearTimeout(timeout);
  }
}

/** Fetch a plain-text transcript for a YouTube URL. */
export function fetchYouTubeTranscript(url: string): Promise<TranscriptResponse> {
  return request<TranscriptResponse>(
    "/api/transcript/youtube",
    { method: "POST", body: JSON.stringify({ url }) },
    30_000,
  );
}

/** Generate Markdown notes from a transcript using the backend pipeline. */
export function generateNotes(
  req: GenerateNotesRequest,
): Promise<GenerateNotesResponse> {
  return request<GenerateNotesResponse>(
    "/api/notes/generate",
    { method: "POST", body: JSON.stringify(req) },
    60_000,
  );
}
