/**
 * Base API client.
 *
 * All requests go through `/api/v1` (proxied to the backend in dev via Vite,
 * and served from the same origin in production).
 *
 * Response envelope: `{ status: "success" | "error", data: T, metadata?: ... }`
 * — `get` / `post` unwrap the envelope and return `data` directly.
 * — On non-2xx, an `ApiError` is thrown with `.status` and `.message`.
 */

const BASE = '/api/v1';

export class ApiError extends Error {
  /** @param {number} status @param {string} message */
  constructor(status, message) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

/**
 * @param {string} path
 * @param {{ model?: string } & RequestInit} options
 * @returns {Promise<any>}
 */
async function request(path, { model, ...init } = {}) {
  const headers = new Headers(init.headers);
  headers.set('Content-Type', 'application/json');
  if (model) headers.set('x-model', model);
  const token = localStorage.getItem('quillama_token');
  if (token) headers.set('Authorization', `Bearer ${token}`);

  const res = await fetch(`${BASE}${path}`, { ...init, headers });

  if (!res.ok) {
    let message = res.statusText;
    try {
      const body = await res.json();
      message = body?.detail?.message ?? body?.detail ?? body?.message ?? message;
    } catch {
      // keep statusText
    }
    if (res.status === 401) {
      localStorage.removeItem('quillama_token');
      localStorage.removeItem('quillama_user');
      window.dispatchEvent(new CustomEvent('quillama:unauthorized'));
    }
    throw new ApiError(res.status, message);
  }

  const json = await res.json();
  // Unwrap the standard `{ status, data }` envelope when present
  return 'data' in json ? json.data : json;
}

/** @param {string} path @param {{ model?: string } & RequestInit} [opts] */
export const get = (path, opts) => request(path, { method: 'GET', ...opts });

/**
 * @param {string} path
 * @param {Record<string, unknown>} body
 * @param {{ model?: string } & RequestInit} [opts]
 */
export const post = (path, body, opts) =>
  request(path, { method: 'POST', body: JSON.stringify(body), ...opts });

/**
 * POST multipart/form-data. Browser sets Content-Type + boundary automatically.
 * @param {string} path
 * @param {FormData} formData
 * @param {{ model?: string, signal?: AbortSignal }} [opts]
 */
export async function postFormData(path, formData, { model, signal } = {}) {
  const headers = new Headers();
  const token = localStorage.getItem('quillama_token');
  if (token) headers.set('Authorization', `Bearer ${token}`);
  if (model) headers.set('x-model', model);

  const res = await fetch(`${BASE}${path}`, { method: 'POST', body: formData, headers, signal });

  if (!res.ok) {
    let message = res.statusText;
    try {
      const body = await res.json();
      message = body?.detail?.message ?? body?.detail ?? body?.message ?? message;
    } catch { /* keep statusText */ }
    if (res.status === 401) {
      localStorage.removeItem('quillama_token');
      localStorage.removeItem('quillama_user');
      window.dispatchEvent(new CustomEvent('quillama:unauthorized'));
    }
    throw new ApiError(res.status, message);
  }

  const json = await res.json();
  return 'data' in json ? json.data : json;
}
