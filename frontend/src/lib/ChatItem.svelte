<script>
  import { createEventDispatcher } from 'svelte';
  import { fade } from 'svelte/transition';

  export let chat;
  export let active = false;

  const dispatch = createEventDispatcher();

  function formatTime(ts) {
    if (!ts) return '';
    const d   = new Date(ts);
    const now  = new Date();
    const diff = Math.floor((now - d) / 60000);
    if (diff < 1)   return 'just now';
    if (diff < 60)  return `${diff}m ago`;
    const h = Math.floor(diff / 60);
    if (h < 24)     return `${h}h ago`;
    const days = Math.floor(h / 24);
    if (days < 7)   return `${days}d ago`;
    return d.toLocaleDateString(undefined, { month: 'short', day: 'numeric' });
  }

  let renaming  = false;
  let renameVal = '';
  let deleting  = false;

  function startRename(e) {
    e.stopPropagation();
    renaming  = true;
    renameVal = chat.title;
  }

  function commitRename() {
    const title = renameVal.trim();
    if (title && title !== chat.title) dispatch('rename', { title });
    renaming = false;
  }

  function handleRenameKey(e) {
    if (e.key === 'Enter')  { e.preventDefault(); commitRename(); }
    if (e.key === 'Escape') { renaming = false; }
  }

  function togglePin(e) {
    e.stopPropagation();
    dispatch('pin', { is_pinned: !chat.is_pinned });
  }

  function requestDelete(e) {
    e.stopPropagation();
    deleting = true;
  }

  function confirmDelete() {
    dispatch('delete');
    deleting = false;
  }

  function focus(node) {
    node.focus();
    node.select();
  }
</script>

<!-- Normal row -->
<div class="chat-item" class:active>
  {#if renaming}
    <input
      class="rename-input"
      bind:value={renameVal}
      on:blur={commitRename}
      on:keydown={handleRenameKey}
      on:click|stopPropagation
      use:focus
      maxlength="200"
    />
  {:else}
    <button
      class="item-btn"
      class:active
      on:click={() => dispatch('select')}
      title={chat.title}
    >
      {#if chat.is_pinned}
        <svg class="pin-icon" width="9" height="9" viewBox="0 0 10 10" fill="none" aria-hidden="true">
          <path d="M5 1l.7 2.8L8.5 5 5.7 6.2 5 9l-.7-2.8L1.5 5l2.8-1.2L5 1z" fill="currentColor"/>
        </svg>
      {:else}
        <span class="dot" aria-hidden="true"></span>
      {/if}
      <span class="item-text">
        <span class="title">{chat.title}</span>
        {#if chat.last_message_at}
          <span class="ts">{formatTime(chat.last_message_at)}</span>
        {/if}
      </span>
    </button>

    <div class="actions">
      <button
        class="action-btn"
        class:pinned={chat.is_pinned}
        on:click={togglePin}
        title={chat.is_pinned ? 'Unpin' : 'Pin'}
        aria-label={chat.is_pinned ? 'Unpin chat' : 'Pin chat'}
      >
        <svg width="10" height="10" viewBox="0 0 10 10" fill="none" aria-hidden="true">
          <path d="M5 1l.7 2.8L8.5 5 5.7 6.2 5 9l-.7-2.8L1.5 5l2.8-1.2L5 1z"
                fill={chat.is_pinned ? 'currentColor' : 'none'}
                stroke="currentColor" stroke-width="0.8"/>
        </svg>
      </button>
      <button class="action-btn" on:click={startRename} title="Rename" aria-label="Rename chat">
        <svg width="10" height="10" viewBox="0 0 10 10" fill="none" aria-hidden="true">
          <path d="M6.5 1.5l2 2L3 9H1V7L6.5 1.5z" stroke="currentColor" stroke-width="1" stroke-linejoin="round"/>
        </svg>
      </button>
      <button class="action-btn danger" on:click={requestDelete} title="Delete" aria-label="Delete chat">
        <svg width="10" height="10" viewBox="0 0 10 10" fill="none" aria-hidden="true">
          <path d="M2 3h6M4 3V2h2v1M4.5 5v2.5M5.5 5v2.5M3 3l.5 5h3L7 3" stroke="currentColor" stroke-width="1" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      </button>
    </div>
  {/if}
</div>

<!-- Delete modal -->
{#if deleting}
  <div class="modal-backdrop" transition:fade={{ duration: 120 }} on:click={() => deleting = false}>
    <div class="modal" on:click|stopPropagation role="dialog" aria-modal="true" aria-labelledby="del-title">
      <p id="del-title" class="modal-title">Delete chat?</p>
      <p class="modal-body">"{chat.title}" will be permanently removed.</p>
      <div class="modal-actions">
        <button class="modal-cancel" on:click={() => deleting = false}>Cancel</button>
        <button class="modal-delete" on:click={confirmDelete}>Delete</button>
      </div>
    </div>
  </div>
{/if}

<style>
  .chat-item {
    position: relative;
    display: flex;
    align-items: center;
    min-width: 0;
  }

  .chat-item:hover .actions,
  .chat-item.active .actions {
    opacity: 1;
    pointer-events: auto;
  }

  .item-btn {
    flex: 1;
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 5px 10px 5px 38px;
    background: none;
    border: none;
    cursor: pointer;
    font-family: var(--font-sans);
    font-size: 12.5px;
    color: var(--text-muted);
    text-align: left;
    transition: background 0.12s, color 0.12s;
    min-width: 0;
    width: 100%;
  }

  .item-btn:hover,
  .item-btn.active { background: var(--bg-subtle); color: var(--text-body); }
  .item-btn.active  { color: var(--accent); font-weight: 500; }

  .item-text {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 1px;
    min-width: 0;
  }

  .title {
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    min-width: 0;
  }

  .ts {
    font-size: 10.5px;
    color: var(--text-faint);
    line-height: 1;
  }

  .item-btn.active .ts { color: var(--accent); opacity: 0.7; }

  .dot {
    width: 5px;
    height: 5px;
    border-radius: 50%;
    background: var(--border);
    flex-shrink: 0;
    transition: background 0.12s;
  }

  .item-btn:hover .dot,
  .item-btn.active .dot { background: var(--accent); }

  .pin-icon { flex-shrink: 0; color: var(--accent); opacity: 0.8; }

  /* Action buttons */
  .actions {
    position: absolute;
    right: 6px;
    display: flex;
    align-items: center;
    gap: 1px;
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.12s;
    background: var(--bg-subtle);
    border-radius: var(--r-sm);
    padding: 1px;
  }

  .action-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 20px;
    height: 20px;
    background: none;
    border: none;
    border-radius: var(--r-sm);
    cursor: pointer;
    color: var(--text-faint);
    transition: background 0.1s, color 0.1s;
    flex-shrink: 0;
  }

  .action-btn:hover       { background: var(--border); color: var(--text-body); }
  .action-btn.pinned      { color: var(--accent); }
  .action-btn.danger:hover { color: #9B3030; background: rgba(155,48,48,0.1); }

  /* Rename input */
  .rename-input {
    flex: 1;
    margin: 2px 6px 2px 38px;
    padding: 3px 6px;
    font-family: var(--font-sans);
    font-size: 12.5px;
    color: var(--text-body);
    background: var(--bg-canvas);
    border: 1px solid var(--accent);
    border-radius: var(--r-sm);
    outline: none;
    box-shadow: 0 0 0 2px rgba(77,125,110,0.15);
  }

  /* Modal */
  .modal-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.35);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 100;
  }

  .modal {
    background: var(--bg-canvas);
    border: 1px solid var(--border);
    border-radius: var(--r-md);
    padding: 20px 22px;
    width: 280px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.18);
  }

  .modal-title {
    font-family: var(--font-sans);
    font-size: 14px;
    font-weight: 600;
    color: var(--text-ink);
    margin: 0 0 6px;
  }

  .modal-body {
    font-family: var(--font-sans);
    font-size: 12.5px;
    color: var(--text-muted);
    margin: 0 0 18px;
    line-height: 1.5;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .modal-actions {
    display: flex;
    justify-content: flex-end;
    gap: 8px;
  }

  .modal-cancel, .modal-delete {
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

  .modal-cancel:hover { background: var(--bg-surface); }

  .modal-delete {
    background: rgba(155,48,48,0.08);
    border-color: rgba(155,48,48,0.3);
    color: #9B3030;
  }

  .modal-delete:hover { background: rgba(155,48,48,0.15); }
</style>
