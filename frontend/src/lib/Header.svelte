<script>
  export let models        = [];
  export let selectedModel = '';
</script>

<header class="header">
  <!-- Logo -->
  <div class="logo">
    <!-- <span class="logo-mark">◈</span> -->
    <svg class="brand-quill" viewBox="0 0 24 24" fill="none" aria-hidden="true" xmlns="http://www.w3.org/2000/svg" version="1.1" xmlns:xlink="http://www.w3.org/1999/xlink"><path d="M20.24 12.24a6 6 0 0 0-8.49-8.49L5 10.5V19h8.5z" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"></path><path stroke="currentColor" stroke-width="1.4" stroke-linecap="round" d="M16 8 2 22m15.5-7H9"></path></svg>
    <span class="logo-text">Quill<em>ama</em></span>
  </div>

  <!-- Model selector -->
  <div class="model-selector">
    <label class="selector-label" for="model-select">Model</label>
    <div class="select-wrap">
      <select
        id="model-select"
        bind:value={selectedModel}
        aria-label="Select local LLM model"
      >
        {#each models as model}
          <option value={model}>{model}</option>
        {/each}
      </select>
      <span class="select-chevron" aria-hidden="true">
        <svg width="10" height="6" viewBox="0 0 10 6" fill="none">
          <path d="M1 1l4 4 4-4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      </span>
    </div>
  </div>
</header>

<style>
  .header {
    height: var(--header-h);
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 20px 0 18px;
    background: var(--bg-canvas);
    border-bottom: 1px solid var(--border);
    position: relative;
    z-index: 10;
    flex-shrink: 0;
  }

  /* ── Logo ─────────────────────────────── */
  .logo {
    display: flex;
    align-items: center;
    gap: 9px;
    user-select: none;
  }

  .logo-mark {
    font-size: 18px;
    color: var(--accent);
    line-height: 1;
    display: flex;
    align-items: center;
  }

  .brand-quill {
    width: 24px;
    height: 24px;
    color: #7DBFA4;
    flex-shrink: 0;
  }

  .logo-text {
    font-family: var(--font-serif);
    font-size: 20px;
    font-weight: 400;
    letter-spacing: 0.01em;
    color: var(--text-ink);
    line-height: 1;
  }

  .logo-text em {
    font-style: italic;
    font-weight: 300;
    color: var(--accent);
  }

  /* ── Model Selector ───────────────────── */
  .model-selector {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .selector-label {
    font-size: 11px;
    font-weight: 500;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--text-faint);
  }

  .select-wrap {
    position: relative;
    display: flex;
    align-items: center;
  }

  select {
    appearance: none;
    -webkit-appearance: none;
    background: var(--bg-surface);
    border: 1px solid var(--border);
    border-radius: var(--r-md);
    padding: 6px 32px 6px 11px;
    font-family: var(--font-sans);
    font-size: 13px;
    font-weight: 400;
    color: var(--text-body);
    cursor: pointer;
    outline: none;
    transition: border-color 0.15s, background 0.15s;
    min-width: 148px;
  }

  select:hover {
    border-color: var(--border-focus);
    background: var(--bg-subtle);
  }

  select:focus {
    border-color: var(--accent);
    box-shadow: 0 0 0 3px rgba(77, 125, 110, 0.12);
  }

  .select-chevron {
    position: absolute;
    right: 10px;
    pointer-events: none;
    color: var(--text-muted);
    display: flex;
    align-items: center;
  }
</style>
