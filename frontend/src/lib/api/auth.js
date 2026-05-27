import { post } from './client.js';

export async function login(username, password) {
  return post('/auth/login', { username, password });
}

export async function register(username, password, displayName, email) {
  return post('/auth/register', {
    username,
    password,
    display_name: displayName || undefined,
    email: email || undefined,
  });
}

export function saveSession(token, user) {
  localStorage.setItem('quillama_token', token);
  localStorage.setItem('quillama_user', JSON.stringify(user));
}

export function loadSession() {
  const token = localStorage.getItem('quillama_token');
  const user  = localStorage.getItem('quillama_user');
  return token ? { token, user: user ? JSON.parse(user) : null } : null;
}

export function clearSession() {
  localStorage.removeItem('quillama_token');
  localStorage.removeItem('quillama_user');
}
