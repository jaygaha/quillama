<script>
  import { createEventDispatcher } from 'svelte';
  import { generatePrompt, ApiError } from '../api/index.js';

  export let selectedModel = '';

  const dispatch = createEventDispatcher();

  let promptTopic     = '';
  let promptType      = 'simple';
  let generatedPrompt = '';
  let isLoading       = false;
  let error           = '';
  let promptCopied    = false;
  let promptCopyTimer;

  const COMPLEXITY_LEVELS = [
    { id: 'simple',   label: 'Simple',   desc: 'Direct, light tone' },
    { id: 'advanced', label: 'Advanced', desc: 'Structured, multi-angle' },
    { id: 'expert',   label: 'Expert',   desc: 'Scholarly, academic' },
  ];

  async function handleGenerate() {
    if (!promptTopic.trim() || isLoading) return;
    isLoading       = true;
    generatedPrompt = '';
    error           = '';
    try {
      generatedPrompt = await generatePrompt(selectedModel, promptTopic, promptType);
    } catch (err) {
      error = err instanceof ApiError
        ? `Error ${err.status}: ${err.message}`
        : 'An unexpected error occurred.';
    } finally {
      isLoading = false;
    }
  }

  function copyPrompt() {
    if (!generatedPrompt) return;
    navigator.clipboard.writeText(generatedPrompt).then(() => {
      promptCopied = true;
      clearTimeout(promptCopyTimer);
      promptCopyTimer = setTimeout(() => (promptCopied = false), 1500);
    });
  }

  function useInChat() {
    dispatch('useInChat', { prompt: generatedPrompt });
  }

  function handleKeydown(e) {
    if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
      e.preventDefault();
      handleGenerate();
    }
  }
</script>

<div class="panel">
  <!-- Header -->
  <div class="panel-header">
    <div class="header-row">
      <svg width="14" height="14" viewBox="0 0 14 14" fill="none" aria-hidden="true">
        <circle cx="7" cy="7" r="5.5" stroke="currentColor" stroke-width="1.2"/>
        <path d="M7 4v3M7 8.5v.5" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>
        <path d="M4.5 2.5l1 1M9.5 2.5l-1 1M7 1V.5" stroke="currentColor" stroke-width="1.1" stroke-linecap="round"/>
      </svg>
      <span class="header-title">Generate Prompt</span>
    </div>
    <p class="header-sub">Turn a topic or goal into a well-crafted AI prompt.</p>
  </div>

  <!-- Error bar -->
  {#if error}
    <div class="error-bar" role="alert">{error}</div>
  {/if}

  <div class="body">
    <!-- Input form -->
    <div class="form-section">
      <div class="field">
        <label class="field-label" for="pg-topic">Topic or Goal</label>
        <textarea
          id="pg-topic"
          class="topic-input"
          placeholder="e.g. the impact of AI on healthcare…"
          bind:value={promptTopic}
          on:keydown={handleKeydown}
          maxlength="500"
          rows="3"
          aria-label="Topic or goal for prompt generation"
        ></textarea>
        <span class="charcount" class:warn={promptTopic.length > 450}>
          {promptTopic.length} / 500
        </span>
      </div>

      <div class="field">
        <span class="field-label">Complexity</span>
        <div class="levels" role="group" aria-label="Prompt complexity">
          {#each COMPLEXITY_LEVELS as level}
            <button
              class="level-btn"
              class:active={promptType === level.id}
              on:click={() => (promptType = level.id)}
              aria-pressed={promptType === level.id}
            >
              <span class="level-name">{level.label}</span>
              <span class="level-desc">{level.desc}</span>
            </button>
          {/each}
        </div>
      </div>

      <div class="form-footer">
        <span class="kbd-hint">⌘↵ to generate</span>
        <button
          class="generate-btn"
          on:click={handleGenerate}
          disabled={!promptTopic.trim() || isLoading}
        >
          {#if isLoading}
            <span class="spinner" aria-hidden="true"></span>
            Generating…
          {:else}
            Generate
            <svg width="12" height="12" viewBox="0 0 12 12" fill="none" aria-hidden="true">
              <path d="M2 6h8M7 3l3 3-3 3" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          {/if}
        </button>
      </div>
    </div>

    <!-- Output section -->
    {#if generatedPrompt}
      <div class="output-section">
        <div class="output-header">
          <span class="output-label">Generated Prompt</span>
          <div class="output-actions">
            <button
              class="action-btn"
              class:copied={promptCopied}
              on:click={copyPrompt}
              aria-label={promptCopied ? 'Copied!' : 'Copy prompt'}
            >
              {#if promptCopied}
                <svg width="12" height="12" viewBox="0 0 12 12" fill="none" aria-hidden="true">
                  <path d="M2 6l3 3 5-5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                Copied!
              {:else}
                <svg width="12" height="12" viewBox="0 0 12 12" fill="none" aria-hidden="true">
                  <rect x="4" y="4" width="7" height="7" rx="1" stroke="currentColor" stroke-width="1.3"/>
                  <path d="M1 8V2a1 1 0 011-1h6" stroke="currentColor" stroke-width="1.3" stroke-linecap="round"/>
                </svg>
                Copy
              {/if}
            </button>
            <button class="action-btn chat-btn" on:click={useInChat} aria-label="Open in Chat">
              <svg width="12" height="12" viewBox="0 0 12 12" fill="none" aria-hidden="true">
                <path d="M1.5 3A1.5 1.5 0 013 1.5h6A1.5 1.5 0 0110.5 3v4A1.5 1.5 0 019 8.5H6.5L4.5 10.5V8.5H3A1.5 1.5 0 011.5 7V3z" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round"/>
              </svg>
              Use in Chat
            </button>
          </div>
        </div>
        <textarea
          class="output-text"
          readonly
          bind:value={generatedPrompt}
          aria-label="Generated prompt"
          aria-live="polite"
        ></textarea>
      </div>
    {/if}
  </div>
</div>

<style>
  .panel {
    display: flex;
    flex-direction: column;
    height: 100%;
    overflow: hidden;
  }

  /* ── Header ───────────────────────────── */
  .panel-header {
    padding: 16px 24px 14px;
    border-bottom: 1px solid var(--border);
    flex-shrink: 0;
  }

  .header-row {
    display: flex;
    align-items: center;
    gap: 7px;
    color: var(--text-body);
    margin-bottom: 4px;
  }

  .header-row svg { color: var(--text-muted); flex-shrink: 0; }

  .header-title {
    font-size: 13px;
    font-weight: 500;
    color: var(--text-body);
  }

  .header-sub {
    font-size: 12px;
    color: var(--text-faint);
    margin: 0;
    padding-left: 21px;
  }

  /* ── Error ────────────────────────────── */
  .error-bar {
    background: #FEF2F2;
    border-bottom: 1px solid #FECACA;
    color: #991B1B;
    font-size: 12.5px;
    padding: 8px 24px;
    flex-shrink: 0;
  }

  /* ── Body ─────────────────────────────── */
  .body {
    flex: 1;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
  }

  /* ── Form ─────────────────────────────── */
  .form-section {
    padding: 20px 24px 16px;
    display: flex;
    flex-direction: column;
    gap: 18px;
    border-bottom: 1px solid var(--border);
    flex-shrink: 0;
  }

  .field {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .field-label {
    font-size: 11.5px;
    font-weight: 600;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    color: var(--text-faint);
  }

  .topic-input {
    resize: none;
    border: 1px solid var(--border);
    border-radius: var(--r-md);
    padding: 10px 13px;
    font-family: var(--font-sans);
    font-size: 13.5px;
    line-height: 1.6;
    color: var(--text-body);
    background: var(--bg-surface);
    outline: none;
    transition: border-color 0.14s, box-shadow 0.14s;
  }

  .topic-input:focus {
    border-color: var(--accent);
    box-shadow: 0 0 0 3px rgba(77, 125, 110, 0.1);
    background: var(--bg-canvas);
  }

  .topic-input::placeholder { color: var(--text-faint); }

  .charcount {
    font-size: 11px;
    color: var(--text-faint);
    text-align: right;
    font-variant-numeric: tabular-nums;
  }

  .charcount.warn { color: #c0652a; }

  /* ── Complexity levels ────────────────── */
  .levels {
    display: flex;
    gap: 8px;
  }

  .level-btn {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 3px;
    padding: 10px 8px;
    background: var(--bg-canvas);
    border: 1px solid var(--border);
    border-radius: var(--r-md);
    cursor: pointer;
    transition: border-color 0.13s, background 0.13s;
  }

  .level-btn:hover { border-color: var(--border-focus); background: var(--bg-subtle); }

  .level-btn.active {
    border-color: var(--accent);
    background: var(--accent-bg);
  }

  .level-name {
    font-family: var(--font-sans);
    font-size: 12.5px;
    font-weight: 500;
    color: var(--text-body);
  }

  .level-btn.active .level-name { color: var(--accent); }

  .level-desc {
    font-family: var(--font-sans);
    font-size: 11px;
    color: var(--text-faint);
    text-align: center;
    line-height: 1.3;
  }

  /* ── Form footer ──────────────────────── */
  .form-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .kbd-hint {
    font-size: 11.5px;
    color: var(--text-faint);
    font-family: var(--font-sans);
  }

  .generate-btn {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 7px 16px;
    background: var(--accent);
    border: 1px solid var(--accent);
    border-radius: var(--r-sm);
    font-family: var(--font-sans);
    font-size: 12.5px;
    font-weight: 500;
    color: #fff;
    cursor: pointer;
    transition: background 0.13s, box-shadow 0.13s;
  }

  .generate-btn:hover:not(:disabled) {
    background: var(--accent-hover);
    box-shadow: 0 2px 8px rgba(77, 125, 110, 0.25);
  }

  .generate-btn:disabled { opacity: 0.45; cursor: default; }

  .spinner {
    display: inline-block;
    width: 11px;
    height: 11px;
    border: 1.5px solid rgba(255, 255, 255, 0.4);
    border-top-color: #fff;
    border-radius: 50%;
    animation: spin 0.7s linear infinite;
    flex-shrink: 0;
  }

  @keyframes spin { to { transform: rotate(360deg); } }

  /* ── Output ───────────────────────────── */
  .output-section {
    flex: 1;
    display: flex;
    flex-direction: column;
    min-height: 220px;
  }

  .output-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 16px 8px 24px;
    flex-shrink: 0;
  }

  .output-label {
    font-size: 11.5px;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--text-faint);
  }

  .output-actions {
    display: flex;
    gap: 6px;
  }

  .action-btn {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 5px 11px;
    background: none;
    border: 1px solid var(--border);
    border-radius: var(--r-sm);
    font-family: var(--font-sans);
    font-size: 12.5px;
    font-weight: 400;
    color: var(--text-muted);
    cursor: pointer;
    transition: all 0.13s;
  }

  .action-btn:hover:not(:disabled) {
    background: var(--bg-subtle);
    border-color: var(--border-focus);
    color: var(--text-body);
  }

  .action-btn.copied {
    color: var(--accent);
    border-color: var(--accent);
    background: var(--accent-bg);
  }

  .chat-btn {
    color: var(--accent);
    border-color: var(--accent);
  }

  .chat-btn:hover:not(:disabled) {
    background: var(--accent-bg);
    color: var(--accent);
    border-color: var(--accent);
  }

  .output-text {
    flex: 1;
    resize: none;
    border: none;
    border-top: 1px solid var(--border);
    outline: none;
    background: var(--bg-surface);
    font-family: var(--font-sans);
    font-size: 14px;
    line-height: 1.65;
    color: var(--text-ink);
    padding: 14px 24px;
    min-height: 0;
  }
</style>
