import { post, ApiError } from './client.js';

/**
 * @typedef {{ model: string }} ModelOpt
 */

/**
 * Translate text from one language to another.
 *
 * @param {string} model          - Ollama model name (sent as `x-model` header)
 * @param {string} sourceText
 * @param {string} sourceLanguage - e.g. "English"
 * @param {string} targetLanguage - e.g. "Spanish"
 * @returns {Promise<string>}     - Translated text
 */
export function translate(model, sourceText, sourceLanguage, targetLanguage) {
  return post(
    '/translate',
    { source_text: sourceText, source_language: sourceLanguage, target_language: targetLanguage },
    { model },
  );
}

/**
 * Rewrite text for clarity and conciseness.
 *
 * @param {string} model
 * @param {string} sourceText
 * @param {string} sourceLanguage
 * @param {string} [tone]
 * @returns {Promise<string>}
 */
export function rewrite(model, sourceText, sourceLanguage, tone) {
  return post(
    '/rewrite',
    { source_text: sourceText, source_language: sourceLanguage, tone },
    { model },
  );
}

/**
 * Summarize text.
 *
 * @param {string} model
 * @param {string} sourceText
 * @param {string} sourceLanguage
 * @returns {Promise<string>}
 */
export function summarize(model, sourceText, sourceLanguage) {
  return post(
    '/summarize',
    { source_text: sourceText, source_language: sourceLanguage },
    { model },
  );
}

/**
 * Generate an optimised prompt from a topic/goal description.
 *
 * @param {string} model
 * @param {string} prompt       - Topic or goal description
 * @param {'simple'|'advanced'|'expert'} promptType
 * @returns {Promise<string>}   - The generated prompt text
 */
export function generatePrompt(model, prompt, promptType) {
  return post(
    '/generate-prompt',
    { prompt, prompt_type: promptType },
    { model },
  );
}

