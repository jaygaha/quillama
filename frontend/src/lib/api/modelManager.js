import { get, post, ApiError } from './client.js';

const BASE_URL = '/api/v1';

/**
 * Fetch all installed models with full detail objects from Ollama (via backend).
 * @returns {Promise<Array>} Array of Ollama model objects { name, size, details, ... }
 */
export async function getModelsDetail() {
  return get('/models');
}

/**
 * Show full info for a single model.
 * @param {string} name - e.g. "llama3.2:3b"
 * @returns {Promise<object>}
 */
export async function showModel(name) {
  return post('/models/show', { model: name });
}

/**
 * Pull (download) a model from the Ollama registry with streaming progress.
 * Calls onProgress on each SSE event. Resolves when the stream closes.
 *
 * @param {string} name
 * @param {{ onProgress: (evt: { status: string, completed?: number, total?: number, percent?: number }) => void, signal?: AbortSignal }} options
 * @returns {Promise<void>}
 */
export async function pullModelStream(name, { onProgress, signal } = {}) {
  const token = localStorage.getItem('quillama_token');
  const headers = { 'Content-Type': 'application/json' };
  if (token) headers['Authorization'] = `Bearer ${token}`;

  const res = await fetch(`${BASE_URL}/models/pull`, {
    method: 'POST',
    headers,
    body: JSON.stringify({ model: name }),
    signal,
  });

  if (!res.ok) {
    let message = res.statusText;
    try {
      const body = await res.json();
      message = body?.detail?.message ?? body?.detail ?? body?.message ?? message;
    } catch { /* keep statusText */ }
    throw new ApiError(res.status, message);
  }

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = '';

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split('\n');
    buffer = lines.pop() ?? ''; // keep incomplete trailing line

    for (const line of lines) {
      // SSE format: "data: {...}"
      const trimmed = line.startsWith('data: ') ? line.slice(6) : line.trim();
      if (!trimmed) continue;
      try {
        const evt = JSON.parse(trimmed);
        if (evt.status === 'error') throw new ApiError(500, evt.message ?? 'Pull failed');
        if (onProgress) {
          const percent =
            evt.completed && evt.total ? Math.round((evt.completed / evt.total) * 100) : null;
          onProgress({ ...evt, percent });
        }
      } catch (e) {
        if (e instanceof ApiError) throw e;
        // ignore parse errors on non-JSON lines
      }
    }
  }
}

/**
 * Delete a locally installed model.
 * @param {string} name
 * @returns {Promise<{ deleted: string }>}
 */
export async function deleteModel(name) {
  const token = localStorage.getItem('quillama_token');
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  };

  const res = await fetch(`${BASE_URL}/models`, {
    method: 'DELETE',
    headers,
    body: JSON.stringify({ model: name }),
  });

  if (!res.ok) {
    let message = res.statusText;
    try {
      const body = await res.json();
      message = body?.detail?.message ?? body?.detail ?? body?.message ?? message;
    } catch { /* keep statusText */ }
    throw new ApiError(res.status, message);
  }

  const json = await res.json();
  return 'data' in json ? json.data : json;
}
