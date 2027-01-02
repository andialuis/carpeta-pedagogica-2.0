/** Shared frontend API and URL sanitization helpers. */

const API_BASE = (process.env.NEXT_PUBLIC_API_URL || "").replace(/\/+$/, "");

function buildHeaders(extra?: HeadersInit): Headers {
  const headers = new Headers(extra);
  const token = process.env.NEXT_PUBLIC_CARPETA_API_TOKEN;
  if (token && !headers.has("Authorization")) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  return headers;
}

export async function apiFetchJson<T = unknown>(
  path: string,
  init: RequestInit = {},
  timeoutMs = 30000
): Promise<T> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const res = await fetch(`${API_BASE}${path}`, {
      ...init,
      headers: buildHeaders(init.headers),
      signal: init.signal ?? controller.signal,
    });
    const text = await res.text();
    const data = text ? JSON.parse(text) : null;
    if (!res.ok) {
      const detail =
        data && typeof data === "object" && "detail" in data
          ? String((data as { detail: unknown }).detail)
          : `Error HTTP ${res.status}`;
      throw new Error(detail);
    }
    return data as T;
  } finally {
    clearTimeout(timer);
  }
}

export async function apiFetchBlob(
  path: string,
  init: RequestInit = {},
  timeoutMs = 60000
): Promise<Blob> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const res = await fetch(`${API_BASE}${path}`, {
      ...init,
      headers: buildHeaders(init.headers),
      signal: init.signal ?? controller.signal,
    });
    if (!res.ok) {
      const msg = await res.text().catch(() => "");
      throw new Error(msg || `Error HTTP ${res.status}`);
    }
    return await res.blob();
  } finally {
    clearTimeout(timer);
  }
}

export function sanitizeExternalUrl(raw?: string | null): string | null {
  const s = String(raw || "").trim();
  if (!s) return null;
  if (s.startsWith("/") && !s.startsWith("//")) return s;
  try {
    const parsed = new URL(s);
    if (parsed.protocol === "https:" || parsed.protocol === "http:") {
      return parsed.toString();
    }
  } catch {
    return null;
  }
  return null;
}
