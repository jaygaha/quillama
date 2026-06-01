<script>
  import { createEventDispatcher } from 'svelte';
  import { fade } from 'svelte/transition';
  import ChatItem from './ChatItem.svelte';

  export let activeSection  = 'translation';
  export let activeSubItem  = 'translate';
  export let activeChatId   = null;
  export let user           = null; // { username, display_name, ... }
  export let chats          = [];   // Array<{ id, title, is_pinned, last_message_at }>

  const dispatch = createEventDispatcher();

  let expanded = { translation: activeSection === 'translation', chat: activeSection === 'chat' };
  let confirmingLogout = false;

  function requestLogout()  { confirmingLogout = true; }
  function cancelLogout()   { confirmingLogout = false; }
  function confirmLogout()  { confirmingLogout = false; dispatch('logout'); }


  // Keep expanded in sync when activeSection changes externally (URL nav / back-forward)
  $: if (activeSection === 'chat' && !expanded.chat) {
    expanded = { translation: false, chat: true };
  } else if (activeSection === 'translation' && !expanded.translation) {
    expanded = { translation: true, chat: false };
  } else if (activeSection === 'prompt') {
    expanded = { translation: false, chat: false };
  }

  $: pinnedChats  = chats.filter(c => c.is_pinned);
  $: regularChats = chats.filter(c => !c.is_pinned);

  const TIME_GROUPS = [
    { key: 'today',     label: 'Today' },
    { key: 'yesterday', label: 'Yesterday' },
    { key: 'week',      label: 'Last 7 days' },
    { key: 'month',     label: 'Last 30 days' },
    { key: 'older',     label: 'Older' },
  ];

  function buildGroups(list) {
    const now  = new Date();
    const sod  = d => new Date(d.getFullYear(), d.getMonth(), d.getDate());
    const today     = sod(now);
    const yesterday = new Date(+today - 86400000);
    const weekAgo   = new Date(+today - 6 * 86400000);
    const monthAgo  = new Date(+today - 29 * 86400000);
    const g = { today: [], yesterday: [], week: [], month: [], older: [] };
    for (const c of list) {
      const d = c.last_message_at ? sod(new Date(c.last_message_at)) : new Date(0);
      if      (+d >= +today)     g.today.push(c);
      else if (+d >= +yesterday) g.yesterday.push(c);
      else if (+d >= +weekAgo)   g.week.push(c);
      else if (+d >= +monthAgo)  g.month.push(c);
      else                       g.older.push(c);
    }
    return g;
  }

  $: chatGroups = buildGroups(regularChats);

  function toggleSection(section) {
    Object.keys(expanded).forEach(k => {
      expanded[k] = k === section ? !expanded[k] : false;
    });
    expanded = { ...expanded };

    if (expanded[section]) {
      dispatch('navigate', { section });
      if (section === 'translation') {
        dispatch('navigate', { section, subItem: activeSubItem || 'translate' });
      }
    } else {
      dispatch('navigate', { section });
    }
  }

  function selectSub(section, subItem) {
    expanded[section] = true;
    expanded = { ...expanded };
    dispatch('navigate', { section, subItem });
  }

  function selectChat(id) {
    dispatch('navigate', { section: 'chat', chatId: id });
  }

  $: initial = (user?.display_name ?? user?.username ?? '?')[0].toUpperCase();
  $: displayName = user?.display_name ?? user?.username ?? 'User';

  const navItems = [
    {
      id: 'translation',
      label: 'Translation',
      icon: `<svg width="15" height="15" viewBox="0 0 15 15" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M2 3h5M4.5 3v-.5M1 6c.5-1 1.5-2.5 3.5-2.5S7.5 5 7.5 6M7 3h6M10 3v-.5M9 6c.5-1 1.5-2.5 3-2.5s2.5 1 2.5 2.5M3 9.5l2 3 2-3M3 11.5h4M8.5 12.5H13M10.75 9.5L13 12.5l-2.25-3" stroke="currentColor" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
      children: [
        { id: 'translate', label: 'Translate Text' },
        { id: 'rewrite',   label: 'Rewrite' },
        { id: 'summarize', label: 'Summarize' },
      ],
    },
    {
      id: 'prompt',
      label: 'Generate Prompt',
      icon: `<svg width="15" height="15" viewBox="0 0 15 15" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="7.5" cy="7.5" r="6" stroke="currentColor" stroke-width="1.2"/><path d="M7.5 4.5v3M7.5 9v.5" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/><path d="M5 3l1 1M10 3l-1 1M7.5 1.5V1" stroke="currentColor" stroke-width="1.1" stroke-linecap="round"/></svg>`,
      children: [],
    },
    {
      id: 'models',
      label: 'Model Manager',
      icon: `<svg width="15" height="15" viewBox="0 0 15 15" fill="none" xmlns="http://www.w3.org/2000/svg"><ellipse cx="7.5" cy="3.5" rx="4.5" ry="1.5" stroke="currentColor" stroke-width="1.2"/><path d="M3 3.5v3c0 .83 2.015 1.5 4.5 1.5S12 7.33 12 6.5v-3" stroke="currentColor" stroke-width="1.2"/><path d="M3 6.5v3C3 10.33 5.015 11 7.5 11S12 10.33 12 9.5v-3" stroke="currentColor" stroke-width="1.2"/></svg>`,
      children: [],
    },
    {
      id: 'chat',
      label: 'Chat',
      icon: `<svg width="15" height="15" viewBox="0 0 15 15" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M2 3.5A1.5 1.5 0 013.5 2h8A1.5 1.5 0 0113 3.5v6A1.5 1.5 0 0111.5 11H8l-2.5 2.5V11H3.5A1.5 1.5 0 012 9.5v-6z" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round"/><path d="M4.5 5.5h6M4.5 7.5h4" stroke="currentColor" stroke-width="1.2" stroke-linecap="round"/></svg>`,
      children: [],
    },
  ];

</script>

<aside class="sidebar" aria-label="Navigation">
  <nav>
    <ul class="nav-list" role="menubar">
      {#each navItems as item}
        <li class="nav-item" role="none">
          <button
            class="nav-trigger"
            class:active={activeSection === item.id}
            class:expanded={expanded[item.id]}
            role="menuitem"
            aria-expanded={expanded[item.id]}
            aria-haspopup="true"
            on:click={() => {
              if (item.children.length > 0 || item.id === 'chat') {
                toggleSection(item.id);
              } else {
                activeSection = item.id;
                dispatch('navigate', { section: item.id });
              }
            }}
          >
            <span class="nav-icon" aria-hidden="true">{@html item.icon}</span>
            <span class="nav-label">{item.label}</span>
            {#if item.children.length > 0 || item.id === 'chat'}
              <span class="nav-chevron" aria-hidden="true">
                <svg width="9" height="6" viewBox="0 0 9 6" fill="none">
                  <path d="M1 1.5l3.5 3 3.5-3" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
              </span>
            {/if}
          </button>

          {#if item.children.length > 0 && expanded[item.id]}
            <ul class="sub-list" role="menu" aria-label="{item.label} submenu">
              {#each item.children as child}
                <li role="none">
                  <button
                    class="sub-trigger"
                    class:active={activeSection === item.id && activeSubItem === child.id}
                    role="menuitem"
                    on:click={() => selectSub(item.id, child.id)}
                  >
                    <span class="sub-dot" aria-hidden="true"></span>
                    {child.label}
                  </button>
                </li>
              {/each}
            </ul>
          {/if}

          {#if item.id === 'chat' && expanded[item.id]}
            <ul class="sub-list chat-list" role="menu" aria-label="Chat history">
              <!-- New Chat -->
              <li role="none">
                <button
                  class="new-chat-btn"
                  role="menuitem"
                  on:click={() => dispatch('navigate', { section: 'chat', chatId: null })}
                >
                  <svg width="11" height="11" viewBox="0 0 11 11" fill="none" aria-hidden="true">
                    <path d="M5.5 1v9M1 5.5h9" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
                  </svg>
                  New Chat
                </button>
              </li>

              {#if pinnedChats.length > 0}
                <li class="chat-group-label" aria-hidden="true">Pinned</li>
                {#each pinnedChats as chat (chat.id)}
                  <li role="none">
                    <ChatItem
                      {chat}
                      active={activeChatId === chat.id}
                      on:select={() => selectChat(chat.id)}
                      on:rename={({ detail }) => dispatch('chatUpdated', { chatId: chat.id, patch: { title: detail.title } })}
                      on:pin={({ detail }) => dispatch('chatUpdated', { chatId: chat.id, patch: { is_pinned: detail.is_pinned } })}
                      on:delete={() => dispatch('chatDeleted', { chatId: chat.id })}
                    />
                  </li>
                {/each}
              {/if}

              {#each TIME_GROUPS as grp}
                {#if chatGroups[grp.key].length > 0}
                  <li class="chat-group-label" aria-hidden="true">{grp.label}</li>
                  {#each chatGroups[grp.key] as chat (chat.id)}
                    <li role="none">
                      <ChatItem
                        {chat}
                        active={activeChatId === chat.id}
                        on:select={() => selectChat(chat.id)}
                        on:rename={({ detail }) => dispatch('chatUpdated', { chatId: chat.id, patch: { title: detail.title } })}
                        on:pin={({ detail }) => dispatch('chatUpdated', { chatId: chat.id, patch: { is_pinned: detail.is_pinned } })}
                        on:delete={() => dispatch('chatDeleted', { chatId: chat.id })}
                      />
                    </li>
                  {/each}
                {/if}
              {/each}

              {#if chats.length === 0}
                <li class="chat-empty" aria-live="polite">No chats yet</li>
              {/if}
            </ul>
          {/if}
        </li>
      {/each}
    </ul>
  </nav>

  <!-- ── Sidebar footer: user card + logout ── -->
  <div class="sidebar-foot">
    {#if user}
      <div class="user-card">
        <div class="user-avatar" aria-hidden="true">{initial}</div>
        <div class="user-info">
          <span class="user-display">{displayName}</span>
          {#if user.username && user.username !== displayName}
            <span class="user-handle">@{user.username}</span>
          {/if}
        </div>
        <button
          class="logout-btn"
          on:click={requestLogout}
          aria-label="Sign out"
          title="Sign out"
        >
          <svg viewBox="0 0 16 16" fill="none" aria-hidden="true">
            <path d="M6 2H3a1 1 0 0 0-1 1v10a1 1 0 0 0 1 1h3"
                  stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>
            <path d="M10.5 5.5L13 8l-2.5 2.5M13 8H6"
                  stroke="currentColor" stroke-width="1.4"
                  stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </button>
      </div>
    {:else}
      <span class="version-tag">v0.1.0</span>
    {/if}
  </div>
</aside>

<!-- Sign-out modal -->
{#if confirmingLogout}
  <div class="modal-backdrop" transition:fade={{ duration: 120 }} on:click={cancelLogout}>
    <div class="modal" on:click|stopPropagation role="dialog" aria-modal="true">
      <p class="modal-title">Sign out?</p>
      <p class="modal-body">You'll need to log in again to continue.</p>
      <div class="modal-actions">
        <button class="modal-cancel" on:click={cancelLogout}>Cancel</button>
        <button class="modal-confirm" on:click={confirmLogout}>Sign out</button>
      </div>
    </div>
  </div>
{/if}

<style>
  .sidebar {
    width: var(--sidebar-w);
    flex-shrink: 0;
    background: var(--bg-surface);
    border-right: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    overflow-y: auto;
    padding: 12px 0 0;
  }

  nav {
    flex: 1;
  }

  /* ── Nav list ─────────────────────────── */
  .nav-list,
  .sub-list {
    list-style: none;
    padding: 0;
    margin: 0;
  }

  .nav-item {
    margin-bottom: 1px;
  }

  /* ── Section trigger ──────────────────── */
  .nav-trigger {
    width: 100%;
    display: flex;
    align-items: center;
    gap: 9px;
    padding: 9px 14px 9px 16px;
    background: none;
    border: none;
    cursor: pointer;
    font-family: var(--font-sans);
    font-size: 13px;
    font-weight: 500;
    color: var(--text-body);
    text-align: left;
    border-radius: 0;
    transition: background 0.12s, color 0.12s;
    position: relative;
  }

  .nav-trigger:hover {
    background: var(--bg-subtle);
    color: var(--text-ink);
  }

  .nav-trigger.active {
    color: var(--accent);
    background: var(--accent-bg);
  }

  .nav-trigger.active .nav-icon {
    color: var(--accent);
  }

  .nav-icon {
    display: flex;
    align-items: center;
    color: var(--text-muted);
    flex-shrink: 0;
    transition: color 0.12s;
  }

  .nav-trigger:hover .nav-icon {
    color: var(--text-body);
  }

  .nav-label {
    flex: 1;
  }

  .nav-chevron {
    display: flex;
    align-items: center;
    color: var(--text-faint);
    transition: transform 0.2s ease;
  }

  .nav-trigger.expanded .nav-chevron {
    transform: rotate(180deg);
  }

  /* ── Sub-items ────────────────────────── */
  .sub-list {
    padding: 2px 0 6px 0;
    background: transparent;
  }

  .sub-trigger {
    width: 100%;
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 7px 14px 7px 38px;
    background: none;
    border: none;
    cursor: pointer;
    font-family: var(--font-sans);
    font-size: 12.5px;
    font-weight: 400;
    color: var(--text-muted);
    text-align: left;
    transition: background 0.12s, color 0.12s;
  }

  .sub-trigger:hover {
    background: var(--bg-subtle);
    color: var(--text-body);
  }

  .sub-trigger.active {
    color: var(--accent);
    font-weight: 500;
  }

  .sub-trigger.active .sub-dot {
    background: var(--accent);
    transform: scale(1.2);
  }

  .sub-dot {
    width: 5px;
    height: 5px;
    border-radius: 50%;
    background: var(--border);
    flex-shrink: 0;
    transition: background 0.12s, transform 0.12s;
  }

  .sub-trigger:hover .sub-dot {
    background: var(--text-muted);
  }

  /* ── Chat list ────────────────────────── */
  .chat-list {
    padding-bottom: 4px;
    max-height: calc(100vh - 180px);
    overflow-y: auto;
    scrollbar-width: thin;
    scrollbar-color: var(--border) transparent;
  }

  .new-chat-btn {
    width: 100%;
    display: flex;
    align-items: center;
    gap: 7px;
    padding: 6px 14px 6px 38px;
    background: none;
    border: none;
    cursor: pointer;
    font-family: var(--font-sans);
    font-size: 12px;
    font-weight: 500;
    color: var(--accent);
    text-align: left;
    transition: background 0.12s, color 0.12s;
    opacity: 0.85;
  }

  .new-chat-btn:hover {
    background: var(--accent-bg);
    opacity: 1;
  }

  .chat-group-label {
    padding: 5px 14px 2px 38px;
    font-family: var(--font-sans);
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 0.07em;
    text-transform: uppercase;
    color: var(--text-faint);
    user-select: none;
    list-style: none;
  }

  .chat-empty {
    padding: 6px 14px 6px 38px;
    font-family: var(--font-sans);
    font-size: 12px;
    color: var(--text-faint);
    font-style: italic;
    list-style: none;
  }

  /* ── Footer ───────────────────────────── */
  .sidebar-foot {
    padding: 10px 12px;
    border-top: 1px solid var(--border);
    margin-top: auto;
    flex-shrink: 0;
  }

  /* User card */
  .user-card {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .user-avatar {
    width: 30px;
    height: 30px;
    border-radius: 50%;
    background: var(--accent-bg);
    border: 1px solid rgba(77, 125, 110, 0.25);
    color: var(--accent);
    font-family: var(--font-sans);
    font-size: 12px;
    font-weight: 600;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    letter-spacing: 0;
    user-select: none;
  }

  .user-info {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 1px;
    min-width: 0;
  }

  .user-display {
    font-family: var(--font-sans);
    font-size: 12.5px;
    font-weight: 500;
    color: var(--text-ink);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    line-height: 1.3;
  }

  .user-handle {
    font-family: var(--font-sans);
    font-size: 11px;
    color: var(--text-faint);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    line-height: 1.3;
  }

  /* Logout icon button */
  .logout-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 28px;
    height: 28px;
    background: none;
    border: none;
    border-radius: var(--r-sm);
    cursor: pointer;
    color: var(--text-faint);
    flex-shrink: 0;
    transition: color 0.15s, background 0.15s, transform 0.2s cubic-bezier(0.4, 0, 0.2, 1);
  }

  .logout-btn svg {
    width: 14px;
    height: 14px;
  }

  .logout-btn:hover {
    color: #9B3030;
    background: rgba(155, 48, 48, 0.07);
    transform: translateX(1px);
  }

  /* Modal */
  .modal-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(0,0,0,0.35);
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
  }

  .modal-actions {
    display: flex;
    justify-content: flex-end;
    gap: 8px;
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

  .modal-cancel:hover { background: var(--bg-surface); }

  .modal-confirm {
    background: rgba(155,48,48,0.08);
    border-color: rgba(155,48,48,0.3);
    color: #9B3030;
  }

  .modal-confirm:hover { background: rgba(155,48,48,0.15); }

  /* Fallback version tag */
  .version-tag {
    font-size: 11px;
    color: var(--text-faint);
    letter-spacing: 0.04em;
  }
</style>
