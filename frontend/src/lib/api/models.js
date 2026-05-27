import { get } from './client.js';

/**
 * Fetch available local models from Ollama (via backend).
 * @returns {Promise<string[]>} List of model name strings, e.g. ["llama3.2:3b", ...]
 */
export async function getModels() {
  const models = await get('/models');
  // Each item is an Ollama model object: { name, model, size, ... }
  return models.map((m) => m.name);
}
