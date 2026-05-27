<script>
  import { createEventDispatcher } from "svelte";
  import { translate, rewrite, summarize, ApiError } from "../api/index.js";

  export let activeSubItem = "translate";
  export let selectedModel = "";

  const dispatch = createEventDispatcher();

  // Shared textarea state
  let inputText = "";
  let outputText = "";
  let isLoading = false;
  let error = "";

  // Translate config
  let sourceLang = "English";
  let targetLang = "Japanese";
  const languages = [
    "English",
    "Spanish",
    "French",
    "German",
    "Italian",
    "Portuguese",
    "Japanese",
    "Chinese",
    "Korean",
    "Arabic",
  ];

  // Rewrite config
  let rewriteTone = "Professional";
  const tones = [
    "Professional",
    "Casual",
    "Concise",
    "Elaborate",
    "Formal",
    "Creative",
  ];

  const panelConfigs = {
    translate: {
      label: "Translation",
      inputPlaceholder: "Enter text to translate…",
      outputPlaceholder: "Translation will appear here…",
      submitLabel: "Translate",
    },
    rewrite: {
      label: "Rewrite",
      inputPlaceholder: "Enter text to rewrite…",
      outputPlaceholder: "Rewritten text will appear here…",
      submitLabel: "Rewrite",
    },
    summarize: {
      label: "Summarize",
      inputPlaceholder: "Enter text to summarize…",
      outputPlaceholder: "Summary will appear here…",
      submitLabel: "Summarize",
    },
  };

  $: panelConfig = panelConfigs[activeSubItem] ?? panelConfigs.translate;

  function switchSub(sub) {
    dispatch("switchSub", sub);
    inputText = "";
    outputText = "";
    error = "";
  }

  async function handleSubmit() {
    if (!inputText.trim() || isLoading) return;
    isLoading = true;
    outputText = "";
    error = "";

    try {
      if (activeSubItem === "translate") {
        outputText = await translate(selectedModel, inputText, sourceLang, targetLang);
      } else if (activeSubItem === "rewrite") {
        outputText = await rewrite(selectedModel, inputText, sourceLang, rewriteTone);
      } else {
        outputText = await summarize(selectedModel, inputText, sourceLang);
      }
    } catch (err) {
      error =
        err instanceof ApiError
          ? `Error ${err.status}: ${err.message}`
          : "An unexpected error occurred. Check the console for details.";
      console.error("[TranslationPanel]", err);
    } finally {
      isLoading = false;
    }
  }

  function clearAll() {
    inputText = "";
    outputText = "";
    error = "";
  }

  function swapTexts() {
    [inputText, outputText] = [outputText, inputText];
    [sourceLang, targetLang] = [targetLang, sourceLang];
  }

  let copied = false;
  let copyTimer;

  function copyOutput() {
    if (!outputText) return;
    navigator.clipboard.writeText(outputText).then(() => {
      copied = true;
      clearTimeout(copyTimer);
      copyTimer = setTimeout(() => (copied = false), 2000);
    });
  }

</script>

<div class="panel">
  <!-- Sub-nav bar -->
  <div class="subnav" role="tablist" aria-label="Translation options">
    <button
      class="subnav-btn"
      class:active={activeSubItem === "translate"}
      role="tab"
      aria-selected={activeSubItem === "translate"}
      on:click={() => switchSub("translate")}
    >
      <svg
        width="14"
        height="14"
        viewBox="0 0 14 14"
        fill="none"
        aria-hidden="true"
      >
        <path
          d="M1.5 3h4M3.5 3V2M1 5.5c.4-.8 1.2-2 2.5-2s2.5 1.2 2.5 2M6.5 3h6M9.5 3V2M8 5.5c.4-.8 1.2-2 2.5-2s2.5 1.2 2.5 2"
          stroke="currentColor"
          stroke-width="1.2"
          stroke-linecap="round"
        />
        <path
          d="M2.5 8.5l1.5 3 1.5-3M2.5 10.5h3"
          stroke="currentColor"
          stroke-width="1.2"
          stroke-linecap="round"
        />
        <path
          d="M8 11.5h4.5M10.25 8.5l2.25 3-2.25-3"
          stroke="currentColor"
          stroke-width="1.2"
          stroke-linecap="round"
        />
      </svg>
      Translate Text
    </button>

    <button
      class="subnav-btn"
      class:active={activeSubItem === "rewrite"}
      role="tab"
      aria-selected={activeSubItem === "rewrite"}
      on:click={() => switchSub("rewrite")}
    >
      <svg
        width="14"
        height="14"
        viewBox="0 0 14 14"
        fill="none"
        aria-hidden="true"
      >
        <path
          d="M2 10.5L4.5 8 9 3.5c.8-.8 2-.8 2.8 0s.8 2 0 2.8L7.5 10l-2.5 2.5L2 10.5z"
          stroke="currentColor"
          stroke-width="1.2"
          stroke-linejoin="round"
        />
        <path
          d="M1.5 12.5h4"
          stroke="currentColor"
          stroke-width="1.2"
          stroke-linecap="round"
        />
      </svg>
      Rewrite
    </button>

    <button
      class="subnav-btn"
      class:active={activeSubItem === "summarize"}
      role="tab"
      aria-selected={activeSubItem === "summarize"}
      on:click={() => switchSub("summarize")}
    >
      <svg width="14" height="14" viewBox="0 0 14 14" fill="none" aria-hidden="true">
        <path d="M2 3.5h10M2 6.5h7M2 9.5h5" stroke="currentColor" stroke-width="1.2" stroke-linecap="round"/>
      </svg>
      Summarize
    </button>

  </div>

  <!-- Options bar -->
  <div class="options-bar">
    {#if activeSubItem === "translate"}
      <div class="lang-row">
        <div class="select-group">
          <label class="opt-label" for="src-lang">From</label>
          <div class="mini-select-wrap">
            <select id="src-lang" class="mini-select" bind:value={sourceLang}>
              {#each languages as lang}
                <option value={lang}>{lang}</option>
              {/each}
            </select>
            <svg
              class="mini-chevron"
              width="8"
              height="5"
              viewBox="0 0 8 5"
              fill="none"
              aria-hidden="true"
            >
              <path
                d="M1 1l3 3 3-3"
                stroke="currentColor"
                stroke-width="1.3"
                stroke-linecap="round"
                stroke-linejoin="round"
              />
            </svg>
          </div>
        </div>

        <button
          class="swap-btn"
          title="Swap languages"
          on:click={swapTexts}
          aria-label="Swap source and target"
        >
          <svg
            width="14"
            height="14"
            viewBox="0 0 14 14"
            fill="none"
            aria-hidden="true"
          >
            <path
              d="M1 4.5h10M9 2l2 2.5-2 2.5M13 9.5H3M5 12l-2-2.5L5 7"
              stroke="currentColor"
              stroke-width="1.3"
              stroke-linecap="round"
              stroke-linejoin="round"
            />
          </svg>
        </button>

        <div class="select-group">
          <label class="opt-label" for="tgt-lang">To</label>
          <div class="mini-select-wrap">
            <select id="tgt-lang" class="mini-select" bind:value={targetLang}>
              {#each languages as lang}
                <option value={lang}>{lang}</option>
              {/each}
            </select>
            <svg
              class="mini-chevron"
              width="8"
              height="5"
              viewBox="0 0 8 5"
              fill="none"
              aria-hidden="true"
            >
              <path
                d="M1 1l3 3 3-3"
                stroke="currentColor"
                stroke-width="1.3"
                stroke-linecap="round"
                stroke-linejoin="round"
              />
            </svg>
          </div>
        </div>
      </div>
    {:else if activeSubItem === "rewrite"}
      <div class="tone-row">
        <span class="opt-label">Tone</span>
        <div class="tone-chips" role="group" aria-label="Rewrite tone">
          {#each tones as tone}
            <button
              class="tone-chip"
              class:active={rewriteTone === tone}
              on:click={() => (rewriteTone = tone)}
              aria-pressed={rewriteTone === tone}
            >
              {tone}
            </button>
          {/each}
        </div>
      </div>
    {:else}
      <div class="tone-row">
        <span class="opt-label">Language</span>
        <div class="mini-select-wrap">
          <select class="mini-select" bind:value={sourceLang}>
            {#each languages as lang}
              <option value={lang}>{lang}</option>
            {/each}
          </select>
          <svg class="mini-chevron" width="8" height="5" viewBox="0 0 8 5" fill="none" aria-hidden="true">
            <path d="M1 1l3 3 3-3" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
      </div>
    {/if}
  </div>

  <!-- Inline error -->
  {#if error}
    <div class="inline-error" role="alert">{error}</div>
  {/if}

  <!-- Text areas -->
  <div class="editors">
    <!-- Input -->
    <div class="editor-pane">
      <div class="pane-header">
        <span class="pane-title">
          {activeSubItem === "translate" ? sourceLang : "Original"}
        </span>
        <span class="char-count" class:warn={inputText.length > 4000}>
          {inputText.length.toLocaleString()} chars
        </span>
      </div>
      <textarea
        class="editor"
        placeholder={panelConfig.inputPlaceholder}
        bind:value={inputText}
        spellcheck="true"
        aria-label="Input text"
      ></textarea>
      <div class="pane-footer">
        <button
          class="ghost-btn"
          on:click={clearAll}
          disabled={!inputText && !outputText}
        >
          Clear
        </button>
        <button
          class="primary-btn"
          on:click={handleSubmit}
          disabled={!inputText.trim() || isLoading}
        >
          {#if isLoading}
            <span class="spinner" aria-hidden="true"></span>
            Processing…
          {:else}
            {panelConfig.submitLabel}
            <svg
              width="12"
              height="12"
              viewBox="0 0 12 12"
              fill="none"
              aria-hidden="true"
            >
              <path
                d="M2 6h8M7 3l3 3-3 3"
                stroke="currentColor"
                stroke-width="1.5"
                stroke-linecap="round"
                stroke-linejoin="round"
              />
            </svg>
          {/if}
        </button>
      </div>
    </div>

    <!-- Divider -->
    <div class="pane-divider" aria-hidden="true">
      <div class="divider-line"></div>
    </div>

    <!-- Output -->
    <div class="editor-pane">
      <div class="pane-header">
        <span class="pane-title">
          {activeSubItem === "translate" ? targetLang : "Rewritten"}
        </span>
        {#if isLoading}
          <span class="loading-indicator" aria-live="polite">
            <span class="dot-1">·</span><span class="dot-2">·</span><span
              class="dot-3">·</span
            >
          </span>
        {/if}
      </div>
      <textarea
        class="editor output"
        placeholder={panelConfig.outputPlaceholder}
        bind:value={outputText}
        readonly={isLoading}
        aria-label="Output text"
        aria-live="polite"
      ></textarea>
      <div class="pane-footer">
        <button class="ghost-btn" class:copied on:click={copyOutput} disabled={!outputText} aria-label={copied ? 'Copied!' : 'Copy to clipboard'}>
          {#if copied}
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
      </div>
    </div>
  </div>
</div>

<style>
  .panel {
    display: flex;
    flex-direction: column;
    height: 100%;
    overflow: hidden;
  }

  /* ── Sub-nav ──────────────────────────── */
  .subnav {
    display: flex;
    align-items: center;
    gap: 2px;
    padding: 12px 20px 0;
    border-bottom: 1px solid var(--border);
    flex-shrink: 0;
  }

  .subnav-btn {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 8px 14px 10px;
    background: none;
    border: none;
    border-bottom: 2px solid transparent;
    margin-bottom: -1px;
    cursor: pointer;
    font-family: var(--font-sans);
    font-size: 13px;
    font-weight: 400;
    color: var(--text-muted);
    transition:
      color 0.14s,
      border-color 0.14s;
  }

  .subnav-btn svg {
    flex-shrink: 0;
    opacity: 0.7;
  }

  .subnav-btn:hover {
    color: var(--text-body);
  }

  .subnav-btn.active {
    color: var(--accent);
    font-weight: 500;
    border-bottom-color: var(--accent);
  }

  .subnav-btn.active svg {
    opacity: 1;
  }

  /* ── Options bar ──────────────────────── */
  .options-bar {
    padding: 12px 20px;
    border-bottom: 1px solid var(--border);
    background: var(--bg-surface);
    flex-shrink: 0;
  }

  .lang-row,
  .tone-row {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
  }

  .opt-label {
    font-size: 11.5px;
    font-weight: 500;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    color: var(--text-faint);
  }

  .select-group {
    display: flex;
    align-items: center;
    gap: 7px;
  }

  .mini-select-wrap {
    position: relative;
    display: flex;
    align-items: center;
  }

  .mini-select {
    appearance: none;
    -webkit-appearance: none;
    background: var(--bg-canvas);
    border: 1px solid var(--border);
    border-radius: var(--r-sm);
    padding: 5px 26px 5px 9px;
    font-family: var(--font-sans);
    font-size: 12.5px;
    color: var(--text-body);
    cursor: pointer;
    outline: none;
    transition: border-color 0.14s;
  }

  .mini-select:hover {
    border-color: var(--border-focus);
  }
  .mini-select:focus {
    border-color: var(--accent);
    box-shadow: 0 0 0 2.5px rgba(77, 125, 110, 0.12);
  }

  .mini-chevron {
    position: absolute;
    right: 8px;
    pointer-events: none;
    color: var(--text-muted);
  }

  /* Swap button */
  .swap-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 28px;
    height: 28px;
    background: var(--bg-canvas);
    border: 1px solid var(--border);
    border-radius: var(--r-sm);
    cursor: pointer;
    color: var(--text-muted);
    transition:
      background 0.13s,
      color 0.13s,
      border-color 0.13s;
    flex-shrink: 0;
  }

  .swap-btn:hover {
    background: var(--accent-bg);
    color: var(--accent);
    border-color: var(--accent);
  }

  /* Tone chips */
  .tone-chips {
    display: flex;
    gap: 6px;
    flex-wrap: wrap;
  }

  .tone-chip {
    padding: 4px 11px;
    background: var(--bg-canvas);
    border: 1px solid var(--border);
    border-radius: 99px;
    font-family: var(--font-sans);
    font-size: 12px;
    font-weight: 400;
    color: var(--text-muted);
    cursor: pointer;
    transition: all 0.13s;
  }

  .tone-chip:hover {
    border-color: var(--border-focus);
    color: var(--text-body);
  }

  .tone-chip.active {
    background: var(--accent);
    border-color: var(--accent);
    color: #fff;
    font-weight: 500;
  }

  /* ── Editors ──────────────────────────── */
  .editors {
    flex: 1;
    display: flex;
    overflow: hidden;
    min-height: 0;
  }

  .editor-pane {
    flex: 1;
    display: flex;
    flex-direction: column;
    min-width: 0;
    overflow: hidden;
  }

  .pane-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 16px 8px;
    flex-shrink: 0;
  }

  .pane-title {
    font-size: 11.5px;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--text-faint);
  }

  .char-count {
    font-size: 11px;
    color: var(--text-faint);
    font-variant-numeric: tabular-nums;
  }

  .char-count.warn {
    color: #c0652a;
  }

  /* Animated loading dots */
  .loading-indicator {
    display: inline-flex;
    gap: 1px;
    color: var(--accent);
    font-size: 18px;
    line-height: 1;
    font-weight: 700;
  }

  .dot-1,
  .dot-2,
  .dot-3 {
    animation: pulse 1.2s infinite;
    display: inline-block;
  }
  .dot-2 {
    animation-delay: 0.2s;
  }
  .dot-3 {
    animation-delay: 0.4s;
  }

  @keyframes pulse {
    0%,
    100% {
      opacity: 0.2;
    }
    50% {
      opacity: 1;
    }
  }

  /* Textarea */
  .editor {
    flex: 1;
    resize: none;
    border: none;
    outline: none;
    background: var(--bg-canvas);
    font-family: var(--font-sans);
    font-size: 14px;
    line-height: 1.65;
    color: var(--text-body);
    padding: 4px 16px 8px;
    min-height: 0;
  }

  .editor::placeholder {
    color: var(--text-faint);
  }

  .editor.output {
    background: var(--bg-surface);
    color: var(--text-ink);
  }

  /* Pane footer */
  .pane-footer {
    display: flex;
    align-items: center;
    justify-content: flex-end;
    gap: 8px;
    padding: 8px 14px 14px;
    border-top: 1px solid var(--border);
    flex-shrink: 0;
  }

  /* Vertical divider between panes */
  .pane-divider {
    width: 1px;
    display: flex;
    align-items: stretch;
    flex-shrink: 0;
  }

  .divider-line {
    width: 1px;
    background: var(--border);
    flex: 1;
  }

  /* ── Buttons ──────────────────────────── */
  .ghost-btn {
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

  .ghost-btn:hover:not(:disabled) {
    background: var(--bg-subtle);
    border-color: var(--border-focus);
    color: var(--text-body);
  }

  .ghost-btn:disabled {
    opacity: 0.4;
    cursor: default;
  }

  .ghost-btn.copied,
  .ghost-btn.copied:hover {
    color: var(--accent);
    border-color: var(--accent);
    background: var(--accent-bg);
  }

  .primary-btn {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 14px;
    background: var(--accent);
    border: 1px solid var(--accent);
    border-radius: var(--r-sm);
    font-family: var(--font-sans);
    font-size: 12.5px;
    font-weight: 500;
    color: #fff;
    cursor: pointer;
    transition:
      background 0.13s,
      box-shadow 0.13s;
  }

  .primary-btn:hover:not(:disabled) {
    background: var(--accent-hover);
    box-shadow: 0 2px 8px rgba(77, 125, 110, 0.25);
  }

  .primary-btn:disabled {
    opacity: 0.45;
    cursor: default;
  }

  /* Spinner */
  .spinner {
    display: inline-block;
    width: 11px;
    height: 11px;
    border: 1.5px solid rgba(255, 255, 255, 0.4);
    border-top-color: #fff;
    border-radius: 50%;
    animation: spin 0.7s linear infinite;
  }

  @keyframes spin {
    to {
      transform: rotate(360deg);
    }
  }

  .inline-error {
    margin: 8px 20px 0;
    padding: 8px 12px;
    background: #fef2f2;
    border: 1px solid #fecaca;
    border-radius: var(--r-sm);
    color: #991b1b;
    font-size: 12.5px;
    flex-shrink: 0;
  }


</style>
