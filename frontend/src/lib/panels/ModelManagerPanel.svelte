<script>
  import { onMount, createEventDispatcher } from 'svelte';
  import { fade, fly, slide } from 'svelte/transition';
  import { getModelsDetail, showModel, pullModelStream, deleteModel } from '../api/modelManager.js';

  const dispatch = createEventDispatcher();

  // State
  let models = [];
  let loading = true;
  let loadError = '';

  // Pull state
  let pullName = '';
  let pulling = false;
  let pullStatus = '';
  let pullPercent = null;   // 0-100 or null
  let pullError = '';
  let pullAbort = null;
  let pullDone = false;

  // Delete state
  let confirmDelete = null; // model name string
  let deleting = false;
  let deleteError = '';

  // Info drawer
  let infoModel = null;     // model name being shown
  let infoData = null;      // response from /models/show
  let infoLoading = false;
  let infoError = '';

  // Load models
  async function load() {
    loading = true;
    loadError = '';
    try {
      models = await getModelsDetail();
    } catch (err) {
      loadError = err?.message ?? 'Could not load models.';
    } finally {
      loading = false;
    }
  }

  onMount(load);

  // Helpers
  function formatBytes(bytes) {
    if (!bytes) return '—';
    const gb = bytes / 1e9;
    if (gb >= 1) return gb.toFixed(1) + ' GB';
    return (bytes / 1e6).toFixed(0) + ' MB';
  }

  function formatDate(iso) {
    if (!iso) return '—';
    return new Date(iso).toLocaleDateString(undefined, { year: 'numeric', month: 'short', day: 'numeric' });
  }

  // Pull
  async function startPull() {
    const name = pullName.trim();
    if (!name || pulling) return;
    pulling = true;
    pullError = '';
    pullStatus = 'Starting…';
    pullPercent = null;
    pullDone = false;
    pullAbort = new AbortController();

    try {
      await pullModelStream(name, {
        onProgress(evt) {
          pullStatus = evt.status ?? '';
          pullPercent = evt.percent ?? null;
          if (evt.status === 'success') pullDone = true;
        },
        signal: pullAbort.signal,
      });
      pullDone = true;
      pullStatus = 'success';
      pullName = '';
      await load();
      dispatch('modelPulled');
    } catch (err) {
      if (err?.name === 'AbortError') {
        pullStatus = 'Cancelled';
      } else {
        pullError = err?.message ?? 'Pull failed.';
        pullStatus = '';
      }
    } finally {
      pulling = false;
      pullAbort = null;
    }
  }

  function cancelPull() {
    pullAbort?.abort();
  }

  function handlePullKey(e) {
    if (e.key === 'Enter') startPull();
  }

  // Delete
  function requestDelete(name) {
    confirmDelete = name;
    deleteError = '';
  }

  function cancelDelete() {
    confirmDelete = null;
    deleteError = '';
  }

  async function confirmDeleteModel() {
    if (!confirmDelete || deleting) return;
    deleting = true;
    deleteError = '';
    try {
      await deleteModel(confirmDelete);
      confirmDelete = null;
      await load();
      dispatch('modelDeleted');
    } catch (err) {
      deleteError = err?.message ?? 'Delete failed.';
    } finally {
      deleting = false;
    }
  }

  // Info drawer
  async function openInfo(name) {
    if (infoModel === name) {
      infoModel = null;
      infoData = null;
      return;
    }
    infoModel = name;
    infoData = null;
    infoError = '';
    infoLoading = true;
    try {
      infoData = await showModel(name);
    } catch (err) {
      infoError = err?.message ?? 'Could not load model info.';
    } finally {
      infoLoading = false;
    }
  }

  function closeInfo() {
    infoModel = null;
    infoData = null;
    infoError = '';
  }

  // Pull status display label
  $: pullLabel = pulling
    ? (pullPercent !== null ? `${pullStatus} — ${pullPercent}%` : pullStatus)
    : pullDone
    ? '✓ Pull complete'
    : '';
</script>

<div class="panel">
  <!-- Header -->
  <div class="panel-header">
    <div class="panel-title-group">
      <svg class="panel-icon" viewBox="0 0 20 20" fill="none" aria-hidden="true">
        <ellipse cx="10" cy="5" rx="7" ry="2.5" stroke="currentColor" stroke-width="1.4"/>
        <path d="M3 5v4.5c0 1.38 3.134 2.5 7 2.5s7-1.12 7-2.5V5" stroke="currentColor" stroke-width="1.4"/>
        <path d="M3 9.5V14c0 1.38 3.134 2.5 7 2.5s7-1.12 7-2.5V9.5" stroke="currentColor" stroke-width="1.4"/>
      </svg>
      <h1 class="panel-title">Model Manager</h1>
    </div>
    <button class="refresh-btn" on:click={load} disabled={loading} aria-label="Refresh model list" title="Refresh">
      <svg viewBox="0 0 16 16" fill="none" aria-hidden="true" class:spinning={loading}>
        <path d="M13.5 8A5.5 5.5 0 1 1 8 2.5a5.5 5.5 0 0 1 3.89 1.61L13.5 2.5V6h-3.5l1.5-1.5" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
    </button>
  </div>

  <div class="panel-body">
    <!-- Installed models -->
    <section class="section">
      <h2 class="section-title">Installed Models</h2>

      {#if loading}
        <div class="state-message" role="status" aria-live="polite">
          <div class="spinner" aria-hidden="true"></div>
          Loading…
        </div>
      {:else if loadError}
        <div class="error-box" role="alert">{loadError}</div>
      {:else if models.length === 0}
        <div class="state-message empty" aria-live="polite">No models installed. Pull one below.</div>
      {:else}
        <div class="table-wrap" role="region" aria-label="Installed models">
          <table class="model-table">
            <thead>
              <tr>
                <th>Name</th>
                <th>Family</th>
                <th>Params</th>
                <th>Quantization</th>
                <th>Size</th>
                <th>Modified</th>
                <th><span class="sr-only">Actions</span></th>
              </tr>
            </thead>
            <tbody>
              {#each models as m (m.name)}
                <tr class:row-active={infoModel === m.name}>
                  <td class="col-name">
                    <button class="model-name-btn" on:click={() => openInfo(m.name)} title="View details">
                      {m.name}
                    </button>
                  </td>
                  <td class="col-family">{m.details?.family ?? '—'}</td>
                  <td class="col-params">{m.details?.parameter_size ?? '—'}</td>
                  <td class="col-quant">
                    {#if m.details?.quantization_level}
                      <span class="tag">{m.details.quantization_level}</span>
                    {:else}—{/if}
                  </td>
                  <td class="col-size">{formatBytes(m.size)}</td>
                  <td class="col-date">{formatDate(m.modified_at)}</td>
                  <td class="col-actions">
                    <button
                      class="action-btn info-btn"
                      class:active={infoModel === m.name}
                      on:click={() => openInfo(m.name)}
                      aria-pressed={infoModel === m.name}
                      title="Show model details"
                    >
                      Info
                    </button>
                    <button
                      class="action-btn delete-btn"
                      on:click={() => requestDelete(m.name)}
                      title="Delete model"
                      aria-label="Delete {m.name}"
                    >
                      Delete
                    </button>
                  </td>
                </tr>

                <!-- Inline info drawer -->
                {#if infoModel === m.name}
                  <tr class="drawer-row" transition:slide={{ duration: 200 }}>
                    <td colspan="7" class="drawer-cell">
                      <div class="drawer" role="region" aria-label="Model details for {m.name}">
                        {#if infoLoading}
                          <div class="drawer-loading" role="status">
                            <div class="spinner sm" aria-hidden="true"></div> Loading details…
                          </div>
                        {:else if infoError}
                          <div class="error-box" role="alert">{infoError}</div>
                        {:else if infoData}
                          <div class="info-grid">
                            {#each [
                              ['Model file', infoData.modelfile ? infoData.modelfile.split('\n')[0] : '—'],
                              ['Template', infoData.template ?? '—'],
                              ['Parameters', infoData.parameters ?? '—'],
                              ['Family', infoData.details?.family ?? '—'],
                              ['Families', infoData.details?.families?.join(', ') ?? '—'],
                              ['Parameter size', infoData.details?.parameter_size ?? '—'],
                              ['Quantization', infoData.details?.quantization_level ?? '—'],
                              ['Format', infoData.details?.format ?? '—'],
                              ['Digest', infoData.digest ? infoData.digest.slice(0, 20) + '…' : '—'],
                              ['Modified', formatDate(infoData.modified_at)],
                            ] as [label, value]}
                              {#if value && value !== '—'}
                                <div class="info-row">
                                  <span class="info-label">{label}</span>
                                  <span class="info-value">{value}</span>
                                </div>
                              {/if}
                            {/each}
                          </div>
                          {#if infoData.system}
                            <div class="info-system">
                              <span class="info-label">System prompt</span>
                              <pre class="system-text">{infoData.system}</pre>
                            </div>
                          {/if}
                        {/if}
                        <button class="drawer-close" on:click={closeInfo} aria-label="Close details">
                          <svg viewBox="0 0 12 12" fill="none" aria-hidden="true">
                            <path d="M1 1l10 10M11 1L1 11" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
                          </svg>
                        </button>
                      </div>
                    </td>
                  </tr>
                {/if}
              {/each}
            </tbody>
          </table>
        </div>
      {/if}
    </section>

    <!-- Pull a model -->
    <section class="section pull-section">
      <h2 class="section-title">Pull a Model</h2>
      <p class="section-desc">
        Enter a model name from the <a href="https://ollama.com/library" target="_blank" rel="noopener noreferrer">Ollama library</a>
        (e.g. <code>llama3.2:3b</code>, <code>gemma3:4b</code>, <code>phi4:latest</code>).
      </p>

      <div class="pull-row">
        <input
          id="pull-model-input"
          class="pull-input"
          type="text"
          placeholder="model:tag"
          bind:value={pullName}
          on:keydown={handlePullKey}
          disabled={pulling}
          aria-label="Model name to pull"
        />
        {#if pulling}
          <button class="pull-btn cancel-btn" on:click={cancelPull}>Cancel</button>
        {:else}
          <button
            class="pull-btn"
            on:click={startPull}
            disabled={!pullName.trim()}
            aria-label="Pull model"
          >
            Pull
          </button>
        {/if}
      </div>

      {#if pulling || pullDone || pullStatus}
        <div class="pull-progress" aria-live="polite" transition:slide={{ duration: 180 }}>
          <div class="progress-bar-wrap" role="progressbar" aria-valuenow={pullPercent ?? 0} aria-valuemin="0" aria-valuemax="100">
            <div
              class="progress-bar-fill"
              class:indeterminate={pullPercent === null && pulling}
              class:done={pullDone}
              style={pullPercent !== null ? `width: ${pullPercent}%` : undefined}
            ></div>
          </div>
          <span class="pull-label" class:done-label={pullDone}>{pullLabel}</span>
        </div>
      {/if}

      {#if pullError}
        <div class="error-box" role="alert" transition:fade={{ duration: 150 }}>{pullError}</div>
      {/if}
    </section>
  </div>
</div>

<!-- Delete confirmation modal -->
{#if confirmDelete}
  <div class="modal-backdrop" transition:fade={{ duration: 120 }} on:click={cancelDelete} role="presentation">
    <div
      class="modal"
      on:click|stopPropagation
      role="dialog"
      aria-modal="true"
      aria-labelledby="delete-modal-title"
      transition:fly={{ y: 8, duration: 180 }}
    >
      <p class="modal-title" id="delete-modal-title">Delete model?</p>
      <p class="modal-body">
        <strong>{confirmDelete}</strong> will be removed from your local machine. You can pull it again later.
      </p>
      {#if deleteError}
        <div class="error-box" role="alert">{deleteError}</div>
      {/if}
      <div class="modal-actions">
        <button class="modal-cancel" on:click={cancelDelete} disabled={deleting}>Cancel</button>
        <button class="modal-confirm" on:click={confirmDeleteModel} disabled={deleting}>
          {deleting ? 'Deleting…' : 'Delete'}
        </button>
      </div>
    </div>
  </div>
{/if}

<style>
  /* Panel shell */
  .panel {
    display: flex;
    flex-direction: column;
    height: 100%;
    overflow: hidden;
    background: var(--bg-canvas);
  }

  .panel-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 22px 28px 0;
    flex-shrink: 0;
  }

  .panel-title-group {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .panel-icon {
    width: 20px;
    height: 20px;
    color: var(--accent);
    flex-shrink: 0;
  }

  .panel-title {
    font-family: var(--font-serif);
    font-size: 22px;
    font-weight: 400;
    color: var(--text-ink);
    letter-spacing: 0.01em;
  }

  .refresh-btn {
    width: 32px;
    height: 32px;
    border: 1px solid var(--border);
    border-radius: var(--r-sm);
    background: var(--bg-surface);
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--text-muted);
    transition: background 0.12s, color 0.12s, border-color 0.12s;
  }
  .refresh-btn:hover:not(:disabled) { background: var(--bg-subtle); color: var(--text-body); border-color: var(--border-focus); }
  .refresh-btn:disabled { opacity: 0.5; cursor: default; }
  .refresh-btn svg { width: 14px; height: 14px; }

  @keyframes spin { to { transform: rotate(360deg); } }
  .spinning { animation: spin 0.8s linear infinite; }

  /* Body */
  .panel-body {
    flex: 1;
    overflow-y: auto;
    padding: 20px 28px 32px;
    display: flex;
    flex-direction: column;
    gap: 32px;
  }

  /* Sections */
  .section {
    display: flex;
    flex-direction: column;
    gap: 14px;
  }

  .section-title {
    font-family: var(--font-sans);
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    color: var(--text-faint);
    padding-bottom: 6px;
    border-bottom: 1px solid var(--border);
  }

  .section-desc {
    font-size: 13px;
    color: var(--text-muted);
    line-height: 1.55;
  }

  .section-desc a { color: var(--accent); text-decoration: none; }
  .section-desc a:hover { text-decoration: underline; }
  .section-desc code {
    font-family: var(--font-mono);
    font-size: 12px;
    background: var(--bg-subtle);
    border: 1px solid var(--border);
    border-radius: 3px;
    padding: 1px 5px;
    color: var(--text-body);
  }

  /* State messages */
  .state-message {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 20px 0;
    font-size: 13px;
    color: var(--text-muted);
  }

  .state-message.empty { font-style: italic; color: var(--text-faint); }

  .error-box {
    background: rgba(155,48,48,0.06);
    border: 1px solid rgba(155,48,48,0.2);
    border-radius: var(--r-sm);
    color: #9B3030;
    font-size: 12.5px;
    padding: 10px 14px;
    line-height: 1.5;
  }

  /* Table */
  .table-wrap {
    border: 1px solid var(--border);
    border-radius: var(--r-md);
    overflow: hidden;
    background: var(--bg-surface);
  }

  .model-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 13px;
  }

  .model-table thead th {
    font-family: var(--font-sans);
    font-size: 10.5px;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--text-faint);
    background: var(--bg-subtle);
    padding: 9px 12px;
    text-align: left;
    border-bottom: 1px solid var(--border);
    white-space: nowrap;
  }

  .model-table tbody tr {
    border-bottom: 1px solid var(--border);
    transition: background 0.1s;
  }

  .model-table tbody tr:last-child:not(.drawer-row) { border-bottom: none; }
  .model-table tbody tr:hover:not(.drawer-row) { background: var(--bg-canvas); }
  .model-table tbody tr.row-active { background: var(--accent-bg); }

  .model-table td {
    padding: 10px 12px;
    color: var(--text-body);
    vertical-align: middle;
  }

  .col-name { min-width: 160px; font-weight: 500; }
  .col-family, .col-params { color: var(--text-muted); }
  .col-quant, .col-size, .col-date { white-space: nowrap; color: var(--text-muted); }

  .model-name-btn {
    background: none;
    border: none;
    cursor: pointer;
    font-family: var(--font-sans);
    font-size: 13px;
    font-weight: 500;
    color: var(--text-ink);
    padding: 0;
    text-align: left;
    transition: color 0.12s;
  }
  .model-name-btn:hover { color: var(--accent); }

  .tag {
    display: inline-block;
    font-size: 10.5px;
    font-weight: 600;
    letter-spacing: 0.04em;
    background: var(--bg-subtle);
    border: 1px solid var(--border);
    border-radius: 3px;
    padding: 1px 6px;
    color: var(--text-muted);
  }

  /* Actions column */
  .col-actions {
    display: flex;
    align-items: center;
    gap: 6px;
    padding-right: 10px;
    justify-content: flex-end;
  }

  .action-btn {
    font-family: var(--font-sans);
    font-size: 11.5px;
    font-weight: 500;
    padding: 4px 10px;
    border-radius: var(--r-sm);
    border: 1px solid transparent;
    cursor: pointer;
    transition: background 0.12s, border-color 0.12s, color 0.12s;
    white-space: nowrap;
  }

  .info-btn {
    background: var(--bg-subtle);
    border-color: var(--border);
    color: var(--text-muted);
  }
  .info-btn:hover { background: var(--accent-bg); border-color: rgba(77,125,110,0.3); color: var(--accent); }
  .info-btn.active { background: var(--accent-bg); border-color: rgba(77,125,110,0.4); color: var(--accent); }

  .delete-btn {
    background: rgba(155,48,48,0.05);
    border-color: rgba(155,48,48,0.2);
    color: #9B3030;
  }
  .delete-btn:hover { background: rgba(155,48,48,0.12); border-color: rgba(155,48,48,0.35); }

  /* Info drawer */
  .drawer-row td { padding: 0; border-bottom: 1px solid var(--border); }

  .drawer {
    position: relative;
    background: var(--bg-canvas);
    border-top: 1px solid var(--border);
    padding: 16px 18px 16px 14px;
    border-left: 3px solid var(--accent);
  }

  .drawer-loading {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 12.5px;
    color: var(--text-muted);
  }

  .info-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
    gap: 10px 24px;
  }

  .info-row {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .info-label {
    font-size: 10.5px;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--text-faint);
  }

  .info-value {
    font-size: 12.5px;
    color: var(--text-body);
    word-break: break-all;
  }

  .info-system {
    margin-top: 14px;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .system-text {
    font-family: var(--font-mono);
    font-size: 11.5px;
    color: var(--text-muted);
    background: var(--bg-subtle);
    border: 1px solid var(--border);
    border-radius: var(--r-sm);
    padding: 10px 12px;
    white-space: pre-wrap;
    word-break: break-word;
    line-height: 1.55;
    max-height: 180px;
    overflow-y: auto;
  }

  .drawer-close {
    position: absolute;
    top: 10px;
    right: 10px;
    width: 24px;
    height: 24px;
    border: none;
    background: none;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: var(--r-sm);
    color: var(--text-faint);
    transition: background 0.12s, color 0.12s;
  }
  .drawer-close:hover { background: var(--bg-subtle); color: var(--text-body); }
  .drawer-close svg { width: 11px; height: 11px; }

  /* Pull section */
  .pull-row {
    display: flex;
    gap: 8px;
    align-items: center;
  }

  .pull-input {
    flex: 1;
    max-width: 340px;
    font-family: var(--font-mono);
    font-size: 13px;
    background: var(--bg-surface);
    border: 1px solid var(--border);
    border-radius: var(--r-md);
    padding: 8px 13px;
    color: var(--text-body);
    outline: none;
    transition: border-color 0.15s, box-shadow 0.15s;
  }
  .pull-input:focus { border-color: var(--accent); box-shadow: 0 0 0 3px rgba(77,125,110,0.12); }
  .pull-input:disabled { opacity: 0.6; }
  .pull-input::placeholder { color: var(--text-faint); }

  .pull-btn {
    font-family: var(--font-sans);
    font-size: 13px;
    font-weight: 500;
    padding: 8px 18px;
    border-radius: var(--r-md);
    border: none;
    cursor: pointer;
    background: var(--accent);
    color: #fff;
    transition: background 0.15s, opacity 0.15s;
    white-space: nowrap;
  }
  .pull-btn:hover:not(:disabled) { background: var(--accent-hover); }
  .pull-btn:disabled { opacity: 0.45; cursor: default; }

  .cancel-btn {
    background: var(--bg-subtle);
    color: var(--text-body);
    border: 1px solid var(--border);
  }
  .cancel-btn:hover { background: var(--bg-surface); border-color: var(--border-focus); }

  /* Progress */
  .pull-progress {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .progress-bar-wrap {
    height: 5px;
    background: var(--bg-subtle);
    border-radius: 99px;
    overflow: hidden;
    border: 1px solid var(--border);
  }

  .progress-bar-fill {
    height: 100%;
    background: var(--accent);
    border-radius: 99px;
    transition: width 0.3s ease;
  }

  @keyframes indeterminate {
    0%   { transform: translateX(-100%); width: 40%; }
    100% { transform: translateX(300%); width: 40%; }
  }

  .progress-bar-fill.indeterminate {
    animation: indeterminate 1.3s ease-in-out infinite;
    width: 40%;
  }

  .progress-bar-fill.done {
    width: 100%;
    background: #4D9D6E;
  }

  .pull-label {
    font-size: 12px;
    color: var(--text-muted);
    font-family: var(--font-mono);
  }

  .pull-label.done-label { color: #4D9D6E; font-weight: 500; }

  /* Spinners */
  .spinner {
    width: 16px;
    height: 16px;
    border: 2px solid var(--border);
    border-top-color: var(--accent);
    border-radius: 50%;
    animation: spin 0.7s linear infinite;
    flex-shrink: 0;
  }

  .spinner.sm { width: 13px; height: 13px; }

  /* Modal  */
  .modal-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(0,0,0,0.35);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 200;
  }

  .modal {
    background: var(--bg-canvas);
    border: 1px solid var(--border);
    border-radius: var(--r-md);
    padding: 20px 22px;
    width: 320px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.18);
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .modal-title {
    font-family: var(--font-sans);
    font-size: 14px;
    font-weight: 600;
    color: var(--text-ink);
    margin: 0;
  }

  .modal-body {
    font-size: 13px;
    color: var(--text-muted);
    line-height: 1.5;
    margin: 0;
  }

  .modal-actions {
    display: flex;
    justify-content: flex-end;
    gap: 8px;
    margin-top: 6px;
  }

  .modal-cancel, .modal-confirm {
    font-family: var(--font-sans);
    font-size: 12.5px;
    font-weight: 500;
    padding: 6px 14px;
    border-radius: var(--r-sm);
    cursor: pointer;
    border: 1px solid transparent;
    transition: background 0.12s, border-color 0.12s;
  }

  .modal-cancel {
    background: var(--bg-subtle);
    border-color: var(--border);
    color: var(--text-body);
  }
  .modal-cancel:hover:not(:disabled) { background: var(--bg-surface); }
  .modal-cancel:disabled { opacity: 0.5; cursor: default; }

  .modal-confirm {
    background: rgba(155,48,48,0.08);
    border-color: rgba(155,48,48,0.3);
    color: #9B3030;
  }
  .modal-confirm:hover:not(:disabled) { background: rgba(155,48,48,0.15); }
  .modal-confirm:disabled { opacity: 0.5; cursor: default; }

  /* Accessibility  */
  .sr-only {
    position: absolute;
    width: 1px;
    height: 1px;
    padding: 0;
    margin: -1px;
    overflow: hidden;
    clip: rect(0,0,0,0);
    white-space: nowrap;
    border-width: 0;
  }
</style>
