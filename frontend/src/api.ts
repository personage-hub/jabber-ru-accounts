/** Тонкий клиент JSON API. Любая ошибка превращается в понятный текст для пользователя. */

export const GENERIC_ERROR = "Что-то пошло не так, попробуйте позже.";

export class ApiError extends Error {
  constructor(
    message: string,
    readonly status: number,
    readonly incidentId?: string,
  ) {
    super(message);
  }
}

export async function apiRequest<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(path, {
      ...init,
      headers: { "Content-Type": "application/json", ...init?.headers },
    });
  } catch {
    throw new ApiError(GENERIC_ERROR, 0);
  }

  const body: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const data = (body ?? {}) as { error?: unknown; incident_id?: string };
    const message =
      response.status < 500 && typeof data.error === "string" ? data.error : GENERIC_ERROR;
    throw new ApiError(message, response.status, data.incident_id);
  }
  return body as T;
}

export interface PublicConfig {
  captcha: { provider: "dummy" | "hcaptcha" | "turnstile"; site_key: string };
  xmpp_host: string;
}

export const getPublicConfig = () => apiRequest<PublicConfig>("/api/config");
