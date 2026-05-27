<script>
  import { afterUpdate, tick, createEventDispatcher } from 'svelte';
  import { ApiError } from '../api/index.js';
  import { getChatMessages, streamNewChat, streamGenerate, createContextChat } from '../api/chats.js';
  import MarkdownRenderer from '../MarkdownRenderer.svelte';

  const dispatch = createEventDispatcher();

  export let selectedModel = '';
  export let activeChatId  = null;
  export let prefill       = '';

  let messages     = [];
  let chatTitle    = '';
  let input        = '';
  let isStreaming  = false;
  let isLoading    = false;
  let isUploading  = false;
  let error        = '';
  let messagesEl;
  let fileInput;
  let abortController = null;
  let contextInfo  = null; // { filename, length }

  function stopStreaming() {
    abortController?.abort();
  }

  // Consume prefill when it arrives (navigated from Generate Prompt)
  $: if (prefill) { input = prefill; dispatch('prefillConsumed'); }

  // Reload whenever the active chat changes
  $: activeChatId, onChatChanged();

  function onChatChanged() {
    if (activeChatId != null) {
      loadHistory(activeChatId);
    } else {
      messages     = [];
      chatTitle    = '';
      contextInfo  = null;
      error        = '';
      isLoading    = false;
    }
  }

  async function loadHistory(id) {
    if (isStreaming) return;
    isLoading = true;
    error     = '';
    messages  = [];
    chatTitle = '';

    try {
      const data = await getChatMessages(id);
      chatTitle = data.chat?.title ?? '';
      contextInfo = data.chat?.context_filename
        ? { filename: data.chat.context_filename, length: null }
        : null;
      messages  = (data.messages ?? []).map(m => ({
        role:    m.role,
        content: m.content,
      }));
      await tick();
      scrollToBottom(false);
    } catch (err) {
      error = err instanceof ApiError
        ? `Failed to load chat (${err.status}): ${err.message}`
        : 'Failed to load chat history.';
    } finally {
      isLoading = false;
    }
  }

  function scrollToBottom(smooth = true) {
    if (!messagesEl) return;
    messagesEl.scrollTo({ top: messagesEl.scrollHeight, behavior: smooth ? 'smooth' : 'instant' });
  }

  afterUpdate(() => {
    if (messagesEl && isStreaming) scrollToBottom(false);
  });

  async function sendMessage() {
    const text = input.trim();
    if (!text || isStreaming || isLoading) return;

    error = '';
    input = '';
    isStreaming = true;
    abortController = new AbortController();
    const { signal } = abortController;

    // Optimistically push user bubble
    messages = [...messages, { role: 'user', content: text }];
    const assistantIdx = messages.length;
    messages = [...messages, { role: 'assistant', content: '', streaming: true }];

    try {
      if (activeChatId != null) {
        // Existing chat — stream via /chats/{id}/generate
        await streamGenerate(activeChatId, selectedModel, text, {
          signal,
          onChunk(chunk) {
            messages[assistantIdx].content += chunk;
            messages = messages;
          },
          onDone() {
            messages[assistantIdx].streaming = false;
            messages = messages;
          },
        });
      } else {
        // New chat — create session in DB and stream first response
        await streamNewChat(selectedModel, text, {
          signal,
          onChatCreated(chatId, title) {
            chatTitle = title;
            dispatch('chatCreated', { chatId });
          },
          onTitleUpdated(title) {
            chatTitle = title;
            dispatch('titleUpdated', { title });
          },
          onChunk(chunk) {
            messages[assistantIdx].content += chunk;
            messages = messages;
          },
          onDone() {
            messages[assistantIdx].streaming = false;
            messages = messages;
          },
        });
      }
    } catch (err) {
      if (err.name === 'AbortError') {
        messages[assistantIdx].streaming = false;
        messages = messages;
      } else {
        error = err instanceof ApiError
          ? `Error ${err.status}: ${err.message}`
          : 'Connection failed. Is the backend running?';
        messages = messages.slice(0, -1);
      }
    } finally {
      isStreaming = false;
      abortController = null;
    }
  }

  async function handleFileUpload(e) {
    const file = e.target.files?.[0];
    if (!file) return;
    isUploading = true;
    error = '';
    try {
      const result = await createContextChat(file, selectedModel);
      contextInfo = { filename: result.context_filename, length: result.context_length };
      chatTitle = result.title;
      dispatch('chatCreated', { chatId: result.chat_id });
    } catch (err) {
      error = err instanceof ApiError
        ? `Upload failed (${err.status}): ${err.message}`
        : 'Upload failed. Is the backend running?';
    } finally {
      isUploading = false;
      if (fileInput) fileInput.value = '';
    }
  }

  function handleKeydown(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  }

  function clearNewChat() {
    if (activeChatId == null) {
      messages = [];
      error    = '';
    }
  }

  function fmtDuration(s) {
    return s < 60 ? `${s.toFixed(1)}s` : `${(s / 60).toFixed(1)}m`;
  }

  function fmtSpeed(tps) {
    return `${Math.round(tps)} tok/s`;
  }

  let copiedIdx = null;

  async function copyMessage(content, idx) {
    await navigator.clipboard.writeText(content);
    copiedIdx = idx;
    setTimeout(() => { copiedIdx = null; }, 1500);
  }

  const SUGGESTED_PROMPTS = [
    { label: 'Explain a concept', text: 'Explain how ' },
    { label: 'Write some code', text: 'Write a ' },
    { label: 'Summarize text', text: 'Summarize the following:\n\n' },
    { label: 'Compare options', text: 'Compare and contrast ' },
    { label: 'Debug my code', text: 'Help me debug this code:\n\n```\n\n```' },
    { label: 'Brainstorm ideas', text: 'Brainstorm ideas for ' },
  ];

  function usePrompt(text) {
    input = text;
  }
</script>

<div class="chat-panel">
  <!-- Header -->
  <div class="chat-header">
    <div class="chat-title-row">
      <svg width="14" height="14" viewBox="0 0 14 14" fill="none" aria-hidden="true">
        <path d="M2 3.5A1.5 1.5 0 013.5 2h7A1.5 1.5 0 0112 3.5v5A1.5 1.5 0 0110.5 10H7.5L5 12.5V10H3.5A1.5 1.5 0 012 8.5v-5z" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round"/>
        <path d="M4 5h6M4 7h4" stroke="currentColor" stroke-width="1.2" stroke-linecap="round"/>
      </svg>
      <span class="chat-heading">
        {#if chatTitle}
          {chatTitle}
        {:else}
          New Chat
        {/if}
      </span>
    </div>
    {#if contextInfo}
      <div class="context-badge" title="Context: {contextInfo.filename}">
        <svg width="11" height="11" viewBox="0 0 11 11" fill="none" aria-hidden="true">
          <rect x="1.5" y="1" width="8" height="9" rx="1" stroke="currentColor" stroke-width="1.1"/>
          <path d="M3.5 3.5h4M3.5 5.5h4M3.5 7.5h2" stroke="currentColor" stroke-width="1" stroke-linecap="round"/>
        </svg>
        <span>{contextInfo.filename}{contextInfo.length != null ? ` · ${(contextInfo.length / 1024).toFixed(0)} KB` : ''}</span>
      </div>
    {/if}
    {#if messages.length > 0 && activeChatId == null}
      <button class="hdr-btn" on:click={clearNewChat} disabled={isStreaming}>Clear</button>
    {/if}
    {#if isLoading}
      <span class="loading-label" aria-live="polite">Loading…</span>
    {/if}
  </div>

  <!-- Error banner -->
  {#if error}
    <div class="error-bar" role="alert">{error}</div>
  {/if}

  <!-- Message list -->
  <div class="messages" bind:this={messagesEl} aria-live="polite" aria-label="Chat messages">
    {#if isLoading}
      <!-- Skeleton loader for history -->
      <div class="skeleton-wrap" aria-hidden="true">
        {#each [70, 50, 85, 45, 65] as w, i}
          <div class="skeleton-row" class:right={i % 2 === 0} style="--w:{w}%">
            <div class="skeleton-bubble" style="animation-delay:{i * 80}ms"></div>
          </div>
        {/each}
      </div>
    {:else if messages.length === 0}
      <div class="empty-state">
        <div class="empty-icon" aria-hidden="true">◈</div>
        <p>Start a conversation with <strong>{selectedModel || 'a model'}</strong></p>
        <input
          type="file"
          bind:this={fileInput}
          on:change={handleFileUpload}
          accept=".txt,.md,.csv,.json,.pdf,.py,.js,.ts,.html,.css,.yaml,.yml,.toml,.xml"
          style="display:none"
          aria-hidden="true"
        />
        <button class="upload-btn" on:click={() => fileInput.click()} disabled={isUploading}>
          {#if isUploading}
            <span class="upload-spinner"></span>
            Uploading…
          {:else}
            <svg width="12" height="12" viewBox="0 0 12 12" fill="none" aria-hidden="true">
              <path d="M6 8V2M3 5l3-3 3 3" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M1.5 9.5v.5a.5.5 0 00.5.5h8a.5.5 0 00.5-.5v-.5" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>
            </svg>
            Upload context file
          {/if}
        </button>
        <div class="prompt-grid">
          {#each SUGGESTED_PROMPTS as p}
            <button class="prompt-chip" on:click={() => usePrompt(p.text)}>{p.label}</button>
          {/each}
        </div>
        <p class="hint">Enter to send · Shift+Enter for newline</p>
      </div>
    {:else}
      {#each messages as msg, i}
        <div
          class="message"
          class:user={msg.role === 'user'}
          class:assistant={msg.role === 'assistant'}
          style="animation-delay:{Math.min(i, 12) * 30}ms"
        >
          <div class="msg-meta">
            {msg.role === 'user' ? 'You' : (selectedModel || 'Assistant')}
          </div>

          {#if msg.role === 'assistant'}
            {#if msg.streaming && !msg.content}
              <div class="thinking-bubble" aria-label="Generating response">
                <span class="thinking-dot"></span>
                <span class="thinking-label">Thinking…</span>
              </div>
            {:else}
              <div class="msg-body" class:streaming={msg.streaming}>
                {#if msg.streaming && msg.content}
                  <div class="streaming-badge">
                    <span class="streaming-dot"></span>
                    <span>Generating</span>
                  </div>
                {/if}
                <MarkdownRenderer content={msg.content} />
              </div>
              {#if !msg.streaming && msg.content}
                <button
                  class="copy-btn"
                  on:click={() => copyMessage(msg.content, i)}
                  aria-label="Copy response"
                  title="Copy"
                >
                  {#if copiedIdx === i}
                    <svg width="11" height="11" viewBox="0 0 11 11" fill="none" aria-hidden="true">
                      <path d="M1.5 5.5l3 3 5-5" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>
                    </svg>
                  {:else}
                    <svg width="11" height="11" viewBox="0 0 11 11" fill="none" aria-hidden="true">
                      <rect x="1" y="3.5" width="6.5" height="7" rx="1" stroke="currentColor" stroke-width="1.1"/>
                      <path d="M3.5 3.5V2a1 1 0 011-1h4.5a1 1 0 011 1v6a1 1 0 01-1 1H7.5" stroke="currentColor" stroke-width="1.1"/>
                    </svg>
                  {/if}
                </button>
              {/if}
            {/if}
          {:else}
            <div class="msg-body user-body">{msg.content}</div>
          {/if}

          {#if msg.stats}
            <div class="msg-stats" aria-label="Response stats">
              <span class="stat">
                <svg width="10" height="10" viewBox="0 0 10 10" fill="none" aria-hidden="true">
                  <circle cx="5" cy="5" r="4" stroke="currentColor" stroke-width="1.2"/>
                  <path d="M5 3v2.5l1.5 1" stroke="currentColor" stroke-width="1.2" stroke-linecap="round"/>
                </svg>
                {fmtDuration(msg.stats.duration)}
              </span>
              <span class="stat-sep">·</span>
              <span class="stat">{msg.stats.inputTokens} in / {msg.stats.outputTokens} out</span>
              <span class="stat-sep">·</span>
              <span class="stat">{fmtSpeed(msg.stats.tokensPerSec)}</span>
            </div>
          {/if}
        </div>
      {/each}
    {/if}
  </div>

  <!-- Input -->
  <div class="input-bar">
    <textarea
      class="chat-input"
      placeholder={activeChatId != null ? `Continue "${chatTitle || 'this chat'}"…` : `Message ${selectedModel || 'model'}…`}
      bind:value={input}
      on:keydown={handleKeydown}
      rows="1"
      aria-label="Chat message input"
      disabled={isLoading}
    ></textarea>
    {#if isStreaming}
      <button class="stop-btn" on:click={stopStreaming} aria-label="Stop generating">
        <svg width="12" height="12" viewBox="0 0 12 12" fill="none" aria-hidden="true">
          <rect x="2" y="2" width="8" height="8" rx="1.5" fill="currentColor"/>
        </svg>
      </button>
    {:else}
      <button
        class="send-btn"
        on:click={sendMessage}
        disabled={!input.trim() || isLoading}
        aria-label="Send message"
      >
        <svg width="14" height="14" viewBox="0 0 14 14" fill="none" aria-hidden="true">
          <path d="M12 7H2M8 3l4 4-4 4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      </button>
    {/if}
  </div>
</div>

<style>
  .chat-panel {
    display: flex;
    flex-direction: column;
    height: 100%;
    overflow: hidden;
  }

  /* ── Header ───────────────────────────── */
  .chat-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 14px 20px 13px;
    border-bottom: 1px solid var(--border);
    flex-shrink: 0;
    gap: 10px;
  }

  .chat-title-row {
    display: flex;
    align-items: center;
    gap: 7px;
    min-width: 0;
    flex: 1;
    color: var(--text-body);
  }

  .chat-title-row svg {
    flex-shrink: 0;
    color: var(--text-muted);
  }

  .chat-heading {
    font-size: 13px;
    font-weight: 500;
    color: var(--text-body);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .hdr-btn {
    background: none;
    border: 1px solid var(--border);
    border-radius: var(--r-sm);
    padding: 4px 10px;
    font-family: var(--font-sans);
    font-size: 12px;
    color: var(--text-muted);
    cursor: pointer;
    flex-shrink: 0;
    transition: all 0.13s;
  }

  .hdr-btn:hover:not(:disabled) {
    background: var(--bg-subtle);
    border-color: var(--border-focus);
    color: var(--text-body);
  }

  .hdr-btn:disabled { opacity: 0.4; cursor: default; }

  .loading-label {
    font-size: 11.5px;
    color: var(--text-faint);
    font-style: italic;
    flex-shrink: 0;
  }

  /* ── Error bar ────────────────────────── */
  .error-bar {
    background: #FEF2F2;
    border-bottom: 1px solid #FECACA;
    color: #991B1B;
    font-size: 12.5px;
    padding: 8px 20px;
    flex-shrink: 0;
  }

  /* ── Messages ─────────────────────────── */
  .messages {
    flex: 1;
    overflow-y: auto;
    padding: 20px;
    display: flex;
    flex-direction: column;
    gap: 18px;
  }

  /* ── Skeleton loader ──────────────────── */
  .skeleton-wrap {
    display: flex;
    flex-direction: column;
    gap: 16px;
    padding: 4px 0;
  }

  .skeleton-row {
    display: flex;
  }

  .skeleton-row.right { justify-content: flex-end; }

  .skeleton-bubble {
    width: var(--w, 60%);
    height: 48px;
    border-radius: var(--r-md);
    background: linear-gradient(
      90deg,
      var(--bg-subtle) 25%,
      var(--border) 50%,
      var(--bg-subtle) 75%
    );
    background-size: 200% 100%;
    animation: shimmer 1.4s ease-in-out infinite;
    opacity: 0.7;
  }

  @keyframes shimmer {
    0%   { background-position: 200% center; }
    100% { background-position: -200% center; }
  }

  /* ── Empty state ──────────────────────── */
  .empty-state {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 10px;
    text-align: center;
    padding: 40px 20px;
  }

  .empty-icon {
    font-size: 28px;
    color: var(--border);
    line-height: 1;
    margin-bottom: 4px;
  }

  .empty-state p {
    font-size: 14px;
    color: var(--text-muted);
  }

  .empty-state strong {
    color: var(--text-body);
    font-weight: 500;
  }

  .hint {
    font-size: 12px !important;
    color: var(--text-faint) !important;
  }

  .prompt-grid {
    display: flex;
    flex-wrap: wrap;
    gap: 7px;
    justify-content: center;
    max-width: 420px;
    margin: 4px 0 2px;
  }

  .prompt-chip {
    padding: 6px 13px;
    font-family: var(--font-sans);
    font-size: 12.5px;
    color: var(--text-muted);
    background: var(--bg-surface);
    border: 1px solid var(--border);
    border-radius: 20px;
    cursor: pointer;
    transition: background 0.12s, border-color 0.12s, color 0.12s;
    white-space: nowrap;
  }

  .prompt-chip:hover {
    background: var(--bg-subtle);
    border-color: var(--accent);
    color: var(--text-body);
  }

  /* ── Message bubble ───────────────────── */
  .message {
    display: flex;
    flex-direction: column;
    gap: 4px;
    max-width: 82%;
    animation: msg-in 0.22s ease both;
  }

  @keyframes msg-in {
    from { opacity: 0; transform: translateY(6px); }
    to   { opacity: 1; transform: translateY(0); }
  }

  .message.user      { align-self: flex-end;   align-items: flex-end; }
  .message.assistant { align-self: flex-start; align-items: flex-start; }

  .msg-meta {
    font-size: 11px;
    font-weight: 500;
    letter-spacing: 0.04em;
    color: var(--text-faint);
    text-transform: uppercase;
  }

  .msg-body {
    padding: 10px 14px;
    border-radius: var(--r-md);
    font-size: 13.5px;
    line-height: 1.65;
    word-break: break-word;
  }

  .user-body {
    background: var(--accent);
    color: #fff;
    border-bottom-right-radius: 3px;
    white-space: pre-wrap;
  }

  .message.assistant .msg-body {
    background: var(--bg-surface);
    border: 1px solid var(--border);
    color: var(--text-body);
    border-bottom-left-radius: 3px;
  }

  /* Blinking cursor while streaming */
  .msg-body.streaming::after {
    content: '▍';
    display: inline-block;
    color: var(--accent);
    animation: blink 0.7s step-end infinite;
    margin-left: 1px;
    font-size: 12px;
    vertical-align: middle;
  }

  @keyframes blink {
    0%, 100% { opacity: 1; }
    50%       { opacity: 0; }
  }

  /* ── Thinking bubble ──────────────────── */
  .thinking-bubble {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 10px 16px;
    background: var(--bg-surface);
    border: 1px solid var(--border);
    border-radius: var(--r-md);
    border-bottom-left-radius: 3px;
    color: var(--text-muted);
  }

  .thinking-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--accent);
    animation: pulse-dot 1.4s ease-in-out infinite;
    flex-shrink: 0;
  }

  .thinking-label {
    font-size: 13px;
    font-style: italic;
    color: var(--text-muted);
    animation: fade-text 1.4s ease-in-out infinite;
  }

  @keyframes pulse-dot {
    0%, 100% { transform: scale(1);    opacity: 0.6; box-shadow: 0 0 0 0 rgba(77,125,110,0.4); }
    50%       { transform: scale(1.15); opacity: 1;   box-shadow: 0 0 0 5px rgba(77,125,110,0); }
  }

  @keyframes fade-text {
    0%, 100% { opacity: 0.55; }
    50%       { opacity: 0.9; }
  }

  /* ── Streaming badge ──────────────────── */
  .streaming-badge {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-size: 11px;
    color: var(--text-faint);
    margin-bottom: 6px;
    font-style: italic;
  }

  .streaming-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--accent);
    animation: pulse-dot 1s ease-in-out infinite;
    flex-shrink: 0;
  }

  /* ── Copy button ─────────────────────── */
  .copy-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 24px;
    height: 24px;
    background: none;
    border: 1px solid var(--border);
    border-radius: var(--r-sm);
    cursor: pointer;
    color: var(--text-faint);
    opacity: 0;
    transition: opacity 0.15s, background 0.12s, color 0.12s, border-color 0.12s;
    margin-top: 4px;
    flex-shrink: 0;
    align-self: flex-start;
  }

  .message:hover .copy-btn { opacity: 1; }

  .copy-btn:hover {
    background: var(--bg-subtle);
    border-color: var(--border-focus);
    color: var(--text-body);
  }

  /* ── Stats row ────────────────────────── */
  .msg-stats {
    display: flex;
    align-items: center;
    gap: 5px;
    margin-top: 2px;
    padding: 0 2px;
  }

  .stat {
    display: inline-flex;
    align-items: center;
    gap: 3px;
    font-size: 11px;
    color: var(--text-faint);
    font-variant-numeric: tabular-nums;
  }

  .stat-sep { color: var(--border); font-size: 11px; line-height: 1; }

  /* ── Input bar ────────────────────────── */
  .input-bar {
    display: flex;
    align-items: flex-end;
    gap: 8px;
    padding: 12px 16px 16px;
    border-top: 1px solid var(--border);
    background: var(--bg-canvas);
    flex-shrink: 0;
  }

  .chat-input {
    flex: 1;
    resize: none;
    border: 1px solid var(--border);
    border-radius: var(--r-md);
    padding: 9px 13px;
    font-family: var(--font-sans);
    font-size: 13.5px;
    line-height: 1.5;
    color: var(--text-body);
    background: var(--bg-surface);
    outline: none;
    transition: border-color 0.14s, box-shadow 0.14s;
    min-height: 40px;
    max-height: 160px;
    overflow-y: auto;
    field-sizing: content;
  }

  .chat-input::placeholder { color: var(--text-faint); }

  .chat-input:focus {
    border-color: var(--accent);
    box-shadow: 0 0 0 3px rgba(77,125,110,0.12);
    background: var(--bg-canvas);
  }

  .chat-input:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .send-btn {
    width: 36px;
    height: 36px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--accent);
    border: none;
    border-radius: var(--r-md);
    color: #fff;
    cursor: pointer;
    flex-shrink: 0;
    transition: background 0.13s, box-shadow 0.13s;
  }

  .send-btn:hover:not(:disabled) {
    background: var(--accent-hover);
    box-shadow: 0 2px 8px rgba(77,125,110,0.28);
  }

  .send-btn:disabled { opacity: 0.5; cursor: default; }

  .stop-btn {
    width: 36px;
    height: 36px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--bg-surface);
    border: 1px solid var(--border);
    border-radius: var(--r-md);
    color: var(--text-muted);
    cursor: pointer;
    flex-shrink: 0;
    transition: background 0.13s, border-color 0.13s, color 0.13s;
  }

  .stop-btn:hover {
    background: #FEF2F2;
    border-color: #FECACA;
    color: #991B1B;
  }

  /* ── Upload button ────────────────────── */
  .upload-btn {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 7px 16px;
    font-family: var(--font-sans);
    font-size: 12.5px;
    color: var(--text-muted);
    background: var(--bg-surface);
    border: 1px dashed var(--border);
    border-radius: var(--r-md);
    cursor: pointer;
    transition: background 0.12s, border-color 0.12s, color 0.12s;
  }

  .upload-btn:hover:not(:disabled) {
    background: var(--bg-subtle);
    border-color: var(--accent);
    color: var(--text-body);
  }

  .upload-btn:disabled {
    opacity: 0.6;
    cursor: default;
  }

  .upload-spinner {
    width: 10px;
    height: 10px;
    border: 1.5px solid var(--border);
    border-top-color: var(--accent);
    border-radius: 50%;
    animation: spin 0.7s linear infinite;
    flex-shrink: 0;
  }

  @keyframes spin {
    to { transform: rotate(360deg); }
  }

  /* ── Context badge ────────────────────── */
  .context-badge {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 3px 8px;
    background: var(--bg-subtle);
    border: 1px solid var(--border);
    border-radius: 20px;
    font-size: 11.5px;
    color: var(--text-muted);
    flex-shrink: 0;
    max-width: 200px;
    overflow: hidden;
  }

  .context-badge svg { flex-shrink: 0; }

  .context-badge span {
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
</style>
