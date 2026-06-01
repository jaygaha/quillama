<script>
  import { onMount } from 'svelte';
  import { fade } from 'svelte/transition';
  import Header from './lib/Header.svelte';
  import Sidebar from './lib/Sidebar.svelte';
  import TranslationPanel from './lib/panels/TranslationPanel.svelte';
  import PromptGeneratorPanel from './lib/panels/PromptGeneratorPanel.svelte';
  import ChatPanel from './lib/panels/ChatPanel.svelte';
  import ModelManagerPanel from './lib/panels/ModelManagerPanel.svelte';
  import Auth from './lib/Auth.svelte';

  import { getModels, getChats, updateChat, deleteChat, ApiError } from './lib/api/index.js';
  import { loadSession, clearSession } from './lib/api/auth.js';

  // Auth state
  let session = loadSession(); // { token, user } | null

  // Model state — populated after login or on mount if already authenticated
  let models = [];
  let selectedModel = '';
  let modelsError = '';

  $: if (selectedModel) localStorage.setItem('quillama_model', selectedModel);

  async function loadModels() {
    modelsError = '';
    try {
      models = await getModels();
      const saved = localStorage.getItem('quillama_model');
      selectedModel = (saved && models.includes(saved)) ? saved : models[0] ?? '';
    } catch (err) {
      modelsError = err instanceof ApiError
        ? `Could not load models (${err.status}): ${err.message}`
        : 'Could not reach the backend. Is it running?';
    }
  }

  // Chat list state
  let chats = [];

  async function loadChats() {
    try {
      chats = await getChats();
    } catch {
      chats = [];
    }
  }

  function handleAuthenticated({ detail }) {
    session = { token: detail.token, user: detail.user };
    loadModels();
    loadChats();
  }

  function handleLogout() {
    clearSession();
    session = null;
    models = [];
    selectedModel = '';
    modelsError = '';
    chats = [];
    activeChatId = null;
    pushUrl('translation', 'translate', null);
  }

  onMount(() => {
    if (session) {
      loadModels();
      loadChats();
    }

    function onUnauthorized() {
      session = null;
      models = [];
      selectedModel = '';
      modelsError = '';
      chats = [];
      activeChatId = null;
      pushUrl('translation', 'translate', null);
    }

    function onPopState() {
      parseUrl();
    }

    window.addEventListener('quillama:unauthorized', onUnauthorized);
    window.addEventListener('popstate', onPopState);
    return () => {
      window.removeEventListener('quillama:unauthorized', onUnauthorized);
      window.removeEventListener('popstate', onPopState);
    };
  });

  // Navigation state — initialized synchronously from the URL so Sidebar
  // renders with the correct expanded section on first paint (avoids the
  // flicker/mismatch when reloading a deep-linked URL like /chat/1).
  const TRANSLATION_SUBS = new Set(['translate', 'rewrite', 'summarize']);

  function _navFromPath(path) {
    const chatMatch = path.match(/^\/chat\/(\d+)$/);
    if (chatMatch) {
      return { section: 'chat', subItem: 'translate', chatId: parseInt(chatMatch[1], 10) };
    } else if (path === '/chat') {
      return { section: 'chat', subItem: 'translate', chatId: null };
    } else if (path === '/prompt') {
      return { section: 'prompt', subItem: 'translate', chatId: null };
    } else if (path === '/models') {
      return { section: 'models', subItem: 'translate', chatId: null };
    } else {
      const sub = path.replace(/^\//, '');
      return { section: 'translation', subItem: TRANSLATION_SUBS.has(sub) ? sub : 'translate', chatId: null };
    }
  }

  // Initialize nav state synchronously from the current URL
  const _init = _navFromPath(window.location.pathname);
  let activeSection = _init.section;
  let activeSubItem  = _init.subItem;
  let activeChatId   = _init.chatId;

  function parseUrl() {
    const nav = _navFromPath(window.location.pathname);
    activeSection = nav.section;
    activeSubItem = nav.subItem;
    activeChatId  = nav.chatId;
  }

  function pushUrl(section, subItem, chatId) {
    let path;
    if (section === 'chat') {
      path = chatId != null ? `/chat/${chatId}` : '/chat';
    } else if (section === 'prompt') {
      path = '/prompt';
    } else if (section === 'models') {
      path = '/models';
    } else {
      path = `/${subItem || 'translate'}`;
    }
    if (window.location.pathname !== path) {
      history.pushState({}, '', path);
    }
  }

  function handleNav({ detail }) {
    if (detail.section) activeSection = detail.section;
    if (detail.subItem)  activeSubItem  = detail.subItem;
    if (detail.section === 'chat') {
      activeChatId = detail.chatId ?? null;
    }
    pushUrl(activeSection, activeSubItem, activeChatId);
  }

  function handleChatCreated({ detail }) {
    activeChatId = detail.chatId;
    pushUrl('chat', activeSubItem, activeChatId);
    loadChats();
  }

  async function handleChatUpdated({ detail }) {
    await updateChat(detail.chatId, detail.patch);
    loadChats();
  }

  async function handleChatDeleted({ detail }) {
    await deleteChat(detail.chatId);
    if (activeChatId === detail.chatId) {
      activeChatId = null;
      pushUrl('chat', activeSubItem, null);
    }
    loadChats();
  }

  let chatPrefill = '';

  function handleUseInChat({ detail }) {
    chatPrefill = detail.prompt;
    activeSection = 'chat';
    activeChatId  = null;
    pushUrl('chat', activeSubItem, null);
  }
</script>

{#if !session}
  <div transition:fade={{ duration: 200 }}>
    <Auth on:authenticated={handleAuthenticated} />
  </div>
{:else}
  <div class="shell" transition:fade={{ duration: 200 }}>
    {#if modelsError}
      <div class="error-banner" role="alert">{modelsError}</div>
    {/if}
    <Header {models} bind:selectedModel />

    <div class="body">
      <Sidebar
        {activeSection}
        {activeSubItem}
        {activeChatId}
        {chats}
        user={session?.user}
        on:navigate={handleNav}
        on:logout={handleLogout}
        on:chatUpdated={handleChatUpdated}
        on:chatDeleted={handleChatDeleted}
      />

      <main class="main-panel">
        {#if activeSection === 'translation'}
          <TranslationPanel
            {activeSubItem}
            {selectedModel}
            on:switchSub={(e) => (activeSubItem = e.detail)}
          />
        {:else if activeSection === 'prompt'}
          <PromptGeneratorPanel {selectedModel} on:useInChat={handleUseInChat} />
        {:else if activeSection === 'models'}
          <ModelManagerPanel
            on:modelPulled={loadModels}
            on:modelDeleted={() => {
              const prevSelected = selectedModel;
              loadModels().then(() => {
                if (prevSelected && !models.includes(prevSelected)) {
                  selectedModel = models[0] ?? '';
                }
              });
            }}
          />
        {:else if activeSection === 'chat'}
          <ChatPanel
            {selectedModel}
            {activeChatId}
            prefill={chatPrefill}
            on:chatCreated={handleChatCreated}
            on:titleUpdated={loadChats}
            on:prefillConsumed={() => (chatPrefill = '')}
          />
        {/if}
      </main>
    </div>
  </div>
{/if}

<style>
  .shell {
    display: flex;
    flex-direction: column;
    height: 100vh;
    overflow: hidden;
  }

  .body {
    display: flex;
    flex: 1;
    overflow: hidden;
  }

  .main-panel {
    flex: 1;
    overflow-y: auto;
    background: var(--bg-canvas);
  }

  .error-banner {
    background: #FEF2F2;
    border-bottom: 1px solid #FECACA;
    color: #991B1B;
    font-size: 12.5px;
    padding: 8px 20px;
    flex-shrink: 0;
  }
</style>
