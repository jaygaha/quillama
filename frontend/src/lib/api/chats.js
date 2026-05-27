import { get, post, postFormData, ApiError } from './client.js';

/** @returns {Promise<Array<{ id: number, title: string, is_pinned: boolean, last_message_at: string|null, created_at: string }>>} */
export function getChats() {
  return get('/chats/');
}

/** @returns {Promise<{ chat: { id, title, is_pinned, created_at, last_message_at }, messages: Array<{ id, role, content, created_at }> }>} */
export function getChatMessages(chatId) {
  return get(`/chats/${chatId}/messages`);
}

/** @param {{ title?: string, is_pinned?: boolean }} patch */
export function updateChat(chatId, patch) {
  return post(`/chats/${chatId}`, patch, { method: 'PATCH' });
}

export async function deleteChat(chatId) {
  const token = localStorage.getItem('quillama_token');
  const res = await fetch(`/api/v1/chats/${chatId}`, {
    method: 'DELETE',
    headers: token ? { 'Authorization': `Bearer ${token}` } : {},
  });
  if (!res.ok && res.status !== 204) throw new ApiError(res.status, res.statusText);
}

/**
 * Create a new chat session with uploaded file context.
 * @param {File} file
 * @param {string} model
 * @returns {Promise<{ chat_id: number, title: string, context_filename: string, context_length: number }>}
 */
export function createContextChat(file, model) {
  const fd = new FormData();
  fd.append('file', file);
  return postFormData('/chats/context', fd, { model });
}

/**
 * Create a new chat session and stream the first response via POST /chats/generate.
 * SSE events:
 *  — { type: 'chat_created', chat_id, title } → onChatCreated(chatId, title)
 *  — { role: 'assistant', content, done: false } → onChunk(text)
 *  — { type: 'title_updated', title } → onTitleUpdated(title)
 *  — { done: true } → onDone()
 */
export async function streamNewChat(model, message, { onChatCreated, onChunk, onTitleUpdated, onDone, signal } = {}) {
  const token = localStorage.getItem('quillama_token');
  const res = await fetch('/api/v1/chats/generate', {
    method: 'POST',
    signal,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { 'Authorization': `Bearer ${token}` } : {}),
    },
    body: JSON.stringify({ message, model_override: model || undefined }),
  });

  if (!res.ok) {
    let msg = res.statusText;
    try {
      const body = await res.json();
      msg = body?.detail?.message ?? body?.detail ?? msg;
    } catch { /* keep statusText */ }
    if (res.status === 401) {
      localStorage.removeItem('quillama_token');
      localStorage.removeItem('quillama_user');
      window.dispatchEvent(new CustomEvent('quillama:unauthorized'));
    }
    throw new ApiError(res.status, msg);
  }

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = '';

  try {
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split('\n');
      buffer = lines.pop();

      for (const line of lines) {
        if (!line.startsWith('data: ')) continue;
        const jsonStr = line.slice(6).trim();
        if (!jsonStr) continue;
        try {
          const data = JSON.parse(jsonStr);
          if (data.error) throw new Error(data.error);
          if (data.type === 'chat_created') {
            onChatCreated?.(data.chat_id, data.title);
          } else if (data.type === 'title_updated') {
            onTitleUpdated?.(data.title);
          } else if (data.role === 'assistant' && !data.done) {
            onChunk?.(data.content ?? '');
          } else if (data.done) {
            onDone?.();
          }
        } catch { /* skip malformed */ }
      }
    }
  } finally {
    reader.releaseLock();
  }
}

/**
 * Stream a response for an existing chat session via POST /chats/{id}/generate.
 * SSE format: `data: { id, role, content, done }\n\n`
 * — user echo (role='user', done=false) is skipped — caller already optimistically shows it
 * — assistant deltas (role='assistant', done=false) → onChunk(text)
 * — final signal (done=true) → onDone()
 */
export async function streamGenerate(chatId, model, message, { onChunk, onDone, signal } = {}) {
  const token = localStorage.getItem('quillama_token');
  const res = await fetch(`/api/v1/chats/${chatId}/generate`, {
    method: 'POST',
    signal,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { 'Authorization': `Bearer ${token}` } : {}),
    },
    body: JSON.stringify({ message, model_override: model || undefined }),
  });

  if (!res.ok) {
    let msg = res.statusText;
    try {
      const body = await res.json();
      msg = body?.detail?.message ?? body?.detail ?? msg;
    } catch { /* keep statusText */ }
    if (res.status === 401) {
      localStorage.removeItem('quillama_token');
      localStorage.removeItem('quillama_user');
      window.dispatchEvent(new CustomEvent('quillama:unauthorized'));
    }
    throw new ApiError(res.status, msg);
  }

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = '';

  try {
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split('\n');
      buffer = lines.pop();

      for (const line of lines) {
        if (!line.startsWith('data: ')) continue;
        const jsonStr = line.slice(6).trim();
        if (!jsonStr) continue;
        try {
          const data = JSON.parse(jsonStr);
          if (data.error) throw new Error(data.error);
          if (data.role === 'assistant' && !data.done) {
            onChunk?.(data.content ?? '');
          } else if (data.done) {
            onDone?.();
          }
        } catch { /* skip malformed */ }
      }
    }
  } finally {
    reader.releaseLock();
  }
}
