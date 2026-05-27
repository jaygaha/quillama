<script>
  import { createEventDispatcher } from 'svelte';
  import { fade, fly } from 'svelte/transition';
  import { cubicIn, cubicOut } from 'svelte/easing';
  import { login as apiLogin, register as apiRegister, saveSession } from './api/auth.js';
  import { ApiError } from './api/client.js';

  const dispatch = createEventDispatcher();

  // `mode`        — the form actually rendered
  // `pendingMode` — the tab that's "active" (updates immediately on click)
  // `visible`     — drives the out→in sequence
  let mode        = 'login';
  let pendingMode = 'login';
  let visible     = true;

  // Login state
  let loginUsername = '';
  let loginPassword = '';
  let loginError    = '';
  let loginLoading  = false;

  // Register state
  let regUsername    = '';
  let regPassword    = '';
  let regDisplayName = '';
  let regEmail       = '';
  let regError       = '';
  let regLoading     = false;

  $: strengthScore = (() => {
    let s = 0;
    if (regPassword.length >= 8)          s++;
    if (/[A-Z]/.test(regPassword))        s++;
    if (/[0-9]/.test(regPassword))        s++;
    if (/[^A-Za-z0-9]/.test(regPassword)) s++;
    return s;
  })();

  $: strengthLabel = ['', 'Weak', 'Fair', 'Good', 'Strong'][strengthScore] ?? '';

  function switchMode(m) {
    if (m === pendingMode) return;
    loginError   = '';
    regError     = '';
    pendingMode  = m;   // tab indicator updates immediately
    visible      = false; // triggers out-transition
  }

  // Called when the out-transition finishes — swap content and fade in
  function onOutroEnd() {
    mode    = pendingMode;
    visible = true;
  }

  async function handleLogin() {
    if (!loginUsername || !loginPassword) return;
    loginLoading = true;
    loginError   = '';
    try {
      const data = await apiLogin(loginUsername, loginPassword);
      saveSession(data.access_token, data.user);
      dispatch('authenticated', { token: data.access_token, user: data.user });
    } catch (err) {
      loginError = err instanceof ApiError ? err.message : 'Login failed. Please try again.';
    } finally {
      loginLoading = false;
    }
  }

  async function handleRegister() {
    if (!regUsername || !regPassword) return;
    regLoading = true;
    regError   = '';
    try {
      const data = await apiRegister(regUsername, regPassword, regDisplayName, regEmail);
      saveSession(data.access_token, data.user);
      dispatch('authenticated', { token: data.access_token, user: data.user });
    } catch (err) {
      regError = err instanceof ApiError ? err.message : 'Registration failed. Please try again.';
    } finally {
      regLoading = false;
    }
  }
</script>

<div class="auth-shell">

  <!-- ── Left: brand panel ─────────────────────────────── -->
  <aside class="brand">
    <div class="brand-grain" aria-hidden="true"></div>
    <div class="brand-arc brand-arc--outer" aria-hidden="true"></div>
    <div class="brand-arc brand-arc--inner" aria-hidden="true"></div>

    <header class="brand-header">
      <svg class="brand-quill" viewBox="0 0 24 24" fill="none" aria-hidden="true">
        <path d="M20.24 12.24a6 6 0 0 0-8.49-8.49L5 10.5V19h8.5z"
              stroke="currentColor" stroke-width="1.4"
              stroke-linecap="round" stroke-linejoin="round"/>
        <line x1="16" y1="8"  x2="2"  y2="22" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>
        <line x1="17.5" y1="15" x2="9" y2="15" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>
      </svg>
      <span class="brand-wordmark">Quillama</span>
    </header>

    <div class="brand-body">
      <p class="brand-eyebrow">Your local AI workspace</p>
      <h1 class="brand-headline">
        Think<br>
        without<br>
        <em>limits.</em>
      </h1>
      <p class="brand-tagline">
        Private inference. No telemetry.<br>Entirely yours.
      </p>
    </div>

    <footer class="brand-foot">
      <span class="pulse-dot" aria-hidden="true"></span>
      <span>Ollama · localhost:11434</span>
    </footer>
  </aside>

  <!-- ── Right: form panel ─────────────────────────────── -->
  <main class="form-pane">
    <div class="form-wrap">

      <!-- Mode tabs — active state follows pendingMode for instant feedback -->
      <nav class="mode-nav" aria-label="Authentication mode">
        <button class="mode-tab" class:active={pendingMode === 'login'}
                on:click={() => switchMode('login')}>
          Sign in
        </button>
        <button class="mode-tab" class:active={pendingMode === 'register'}
                on:click={() => switchMode('register')}>
          Create account
        </button>
      </nav>

      <!-- Single wrapper: out-transition completes, then mode swaps, then in-transition plays -->
      {#if visible}
        <div class="form-section"
             in:fly={{ y: 10, duration: 280, easing: cubicOut }}
             out:fly={{ y: -8, duration: 170, easing: cubicIn }}
             on:outroend={onOutroEnd}>

          <!-- ── Login form ── -->
          {#if mode === 'login'}
            <h2 class="form-heading">Welcome back.</h2>
            <p class="form-desc">Access your Quillama workspace.</p>

            <form on:submit|preventDefault={handleLogin} novalidate>
              <fieldset class="fields" disabled={loginLoading}>
                <div class="field">
                  <label for="l-user">Username</label>
                  <input id="l-user" type="text"
                         bind:value={loginUsername}
                         placeholder="your_username"
                         autocomplete="username" />
                </div>
                <div class="field">
                  <label for="l-pass">Password</label>
                  <input id="l-pass" type="password"
                         bind:value={loginPassword}
                         placeholder="••••••••"
                         autocomplete="current-password" />
                </div>
              </fieldset>

              {#if loginError}
                <p class="form-error" role="alert" in:fly={{ y: -4, duration: 200 }}>{loginError}</p>
              {/if}

              <button class="submit-btn" type="submit" class:loading={loginLoading}
                      disabled={loginLoading}>
                {#if loginLoading}
                  <span class="spinner" aria-hidden="true"></span>
                  <span>Signing in…</span>
                {:else}
                  Sign in
                {/if}
              </button>
            </form>

            <p class="form-switch">
              New here?
              <button class="switch-link" type="button" on:click={() => switchMode('register')}>
                Create an account
              </button>
            </p>

          <!-- ── Register form ── -->
          {:else}
            <h2 class="form-heading">Create account.</h2>
            <p class="form-desc">Set up your Quillama workspace.</p>

            <form on:submit|preventDefault={handleRegister} novalidate>
              <fieldset class="fields" disabled={regLoading}>
                <div class="field">
                  <label for="r-user">Username</label>
                  <input id="r-user" type="text"
                         bind:value={regUsername}
                         placeholder="your_username"
                         autocomplete="username" />
                </div>
                <div class="field">
                  <label for="r-name">
                    Display name
                    <span class="optional">(optional)</span>
                  </label>
                  <input id="r-name" type="text"
                         bind:value={regDisplayName}
                         placeholder="Ada Lovelace"
                         autocomplete="name" />
                </div>
                <div class="field">
                  <label for="r-email">
                    Email
                    <span class="optional">(optional)</span>
                  </label>
                  <input id="r-email" type="email"
                         bind:value={regEmail}
                         placeholder="you@example.com"
                         autocomplete="email" />
                </div>
                <div class="field">
                  <label for="r-pass">Password</label>
                  <input id="r-pass" type="password"
                         bind:value={regPassword}
                         placeholder="min. 8 characters"
                         autocomplete="new-password" />
                  {#if regPassword}
                    <div class="strength-row" in:fade={{ duration: 150 }}>
                      <div class="strength-bar" aria-label="Password strength">
                        {#each [1, 2, 3, 4] as seg}
                          <div class="strength-seg" class:filled={strengthScore >= seg}
                               class:weak={strengthScore === 1 && seg === 1}></div>
                        {/each}
                      </div>
                      <span class="strength-label strength-{strengthScore}">{strengthLabel}</span>
                    </div>
                  {/if}
                </div>
              </fieldset>

              {#if regError}
                <p class="form-error" role="alert" in:fly={{ y: -4, duration: 200 }}>{regError}</p>
              {/if}

              <button class="submit-btn" type="submit" class:loading={regLoading}
                      disabled={regLoading}>
                {#if regLoading}
                  <span class="spinner" aria-hidden="true"></span>
                  <span>Creating account…</span>
                {:else}
                  Create account
                {/if}
              </button>
            </form>

            <p class="form-switch">
              Already registered?
              <button class="switch-link" type="button" on:click={() => switchMode('login')}>
                Sign in
              </button>
            </p>
          {/if}

        </div>
      {/if}

    </div>
  </main>
</div>

<style>
  /* ── Shell ──────────────────────────────────────────── */
  .auth-shell {
    display: grid;
    grid-template-columns: 400px 1fr;
    height: 100vh;
    overflow: hidden;
  }

  /* ── Brand panel ─────────────────────────────────── */
  .brand {
    background: #0C1C15;
    position: relative;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    padding: 44px 48px;
    color: #C2D8CB;
  }

  /* SVG noise grain */
  .brand-grain {
    position: absolute;
    inset: 0;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='300' height='300'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.75' numOctaves='4' stitchTiles='stitch'/%3E%3CfeColorMatrix type='saturate' values='0'/%3E%3C/filter%3E%3Crect width='300' height='300' filter='url(%23n)' opacity='1'/%3E%3C/svg%3E");
    opacity: 0.035;
    pointer-events: none;
  }

  /* Decorative concentric arcs (bottom-right) */
  .brand-arc {
    position: absolute;
    border-radius: 50%;
    border: 1px solid rgba(77, 125, 110, 0.15);
    pointer-events: none;
    animation: breathe 6s ease-in-out infinite;
  }

  .brand-arc--outer {
    width: 560px;
    height: 560px;
    bottom: -240px;
    right: -240px;
  }

  .brand-arc--inner {
    width: 340px;
    height: 340px;
    bottom: -130px;
    right: -130px;
    border-color: rgba(77, 125, 110, 0.22);
    animation-delay: 1.5s;
  }

  @keyframes breathe {
    0%, 100% { opacity: 0.6; transform: scale(1); }
    50%       { opacity: 1;   transform: scale(1.02); }
  }

  /* Header wordmark */
  .brand-header {
    display: flex;
    align-items: center;
    gap: 9px;
    position: relative;
    z-index: 1;
    flex-shrink: 0;
  }

  .brand-quill {
    width: 17px;
    height: 17px;
    color: #7DBFA4;
    flex-shrink: 0;
  }

  .brand-wordmark {
    font-family: var(--font-serif);
    font-weight: 400;
    font-size: 15px;
    color: rgba(194, 216, 203, 0.85);
    letter-spacing: 0.05em;
  }

  /* Center copy */
  .brand-body {
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
    position: relative;
    z-index: 1;
  }

  .brand-eyebrow {
    font-family: var(--font-sans);
    font-size: 10px;
    font-weight: 500;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: #7DBFA4;
    margin-bottom: 22px;
  }

  .brand-headline {
    font-family: var(--font-serif);
    font-weight: 300;
    font-size: 62px;
    line-height: 1.06;
    color: #E4F0E9;
    letter-spacing: -0.01em;
    margin-bottom: 28px;
  }

  .brand-headline em {
    font-style: italic;
    color: rgba(194, 216, 203, 0.78);
  }

  .brand-tagline {
    font-family: var(--font-sans);
    font-size: 12.5px;
    line-height: 1.75;
    color: rgba(194, 216, 203, 0.68);
    font-weight: 300;
  }

  /* Footer status */
  .brand-foot {
    display: flex;
    align-items: center;
    gap: 9px;
    font-family: var(--font-mono);
    font-size: 11px;
    letter-spacing: 0.06em;
    color: rgba(194, 216, 203, 0.58);
    position: relative;
    z-index: 1;
    flex-shrink: 0;
  }

  .pulse-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #4D7D6E;
    animation: pulse 2.8s ease-in-out infinite;
    flex-shrink: 0;
  }

  @keyframes pulse {
    0%, 100% { opacity: 1; box-shadow: 0 0 0 0 rgba(77, 125, 110, 0.5); }
    60%       { opacity: 0.7; box-shadow: 0 0 0 5px rgba(77, 125, 110, 0); }
  }

  /* ── Form pane ───────────────────────────────────── */
  .form-pane {
    background: var(--bg-canvas);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 60px 40px;
    overflow-y: auto;
  }

  .form-wrap {
    width: 100%;
    max-width: 400px;
  }

  /* Mode tabs */
  .mode-nav {
    display: flex;
    border-bottom: 1px solid var(--border);
    margin-bottom: 48px;
    gap: 0;
  }

  .mode-tab {
    background: none;
    border: none;
    font-family: var(--font-sans);
    font-size: 12.5px;
    font-weight: 500;
    letter-spacing: 0.03em;
    color: var(--text-muted);
    padding: 0 0 16px;
    margin-right: 28px;
    cursor: pointer;
    position: relative;
    transition: color 0.2s;
    white-space: nowrap;
  }

  .mode-tab::after {
    content: '';
    position: absolute;
    bottom: -1px;
    left: 0;
    right: 0;
    height: 2px;
    background: var(--accent);
    transform: scaleX(0);
    transform-origin: left;
    transition: transform 0.25s cubic-bezier(0.4, 0, 0.2, 1);
  }

  .mode-tab.active {
    color: var(--text-ink);
  }

  .mode-tab.active::after {
    transform: scaleX(1);
  }

  /* Form section */
  .form-section {
    /* position:relative so absolute children lay out correctly */
  }

  /* Heading */
  .form-heading {
    font-family: var(--font-serif);
    font-weight: 400;
    font-size: 34px;
    color: var(--text-ink);
    letter-spacing: -0.01em;
    line-height: 1.1;
    margin-bottom: 6px;
  }

  .form-desc {
    font-size: 13px;
    color: var(--text-muted);
    margin-bottom: 40px;
  }

  /* Field group */
  .fields {
    border: none;
    padding: 0;
    margin: 0;
    display: flex;
    flex-direction: column;
    gap: 28px;
  }

  .fields:disabled {
    opacity: 0.55;
    pointer-events: none;
  }

  .field {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .field label {
    font-family: var(--font-sans);
    font-size: 10.5px;
    font-weight: 500;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--text-muted);
    display: flex;
    align-items: baseline;
    gap: 6px;
  }

  .optional {
    font-size: 9.5px;
    font-weight: 400;
    text-transform: none;
    letter-spacing: 0;
    color: var(--text-faint);
  }

  .field input {
    background: none;
    border: none;
    border-bottom: 1px solid var(--border);
    font-family: var(--font-sans);
    font-size: 14.5px;
    color: var(--text-ink);
    padding: 0 0 11px;
    outline: none;
    width: 100%;
    transition: border-color 0.2s;
    -webkit-appearance: none;
    appearance: none;
  }

  .field input::placeholder {
    color: var(--text-faint);
  }

  .field input:focus {
    border-color: var(--accent);
  }

  /* Password strength */
  .strength-row {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-top: 8px;
  }

  .strength-bar {
    display: flex;
    gap: 4px;
    flex: 1;
  }

  .strength-seg {
    flex: 1;
    height: 2px;
    background: var(--border);
    border-radius: 2px;
    transition: background 0.3s;
  }

  .strength-seg.filled {
    background: var(--accent);
  }

  .strength-seg.weak {
    background: #C05050;
  }

  .strength-label {
    font-size: 10px;
    font-weight: 500;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    white-space: nowrap;
    min-width: 38px;
    text-align: right;
    color: var(--text-faint);
  }

  .strength-1 { color: #C05050; }
  .strength-2 { color: #B07030; }
  .strength-3 { color: var(--accent); }
  .strength-4 { color: var(--accent); }

  /* Error banner */
  .form-error {
    font-size: 12px;
    line-height: 1.45;
    color: #B03030;
    background: #FDF3F3;
    border: 1px solid #EEC8C8;
    border-radius: var(--r-sm);
    padding: 9px 13px;
    margin-top: 20px;
  }

  /* Submit button */
  .submit-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    width: 100%;
    margin-top: 32px;
    background: var(--accent);
    color: #fff;
    border: none;
    font-family: var(--font-sans);
    font-size: 12.5px;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    padding: 14px 20px;
    border-radius: var(--r-sm);
    cursor: pointer;
    position: relative;
    overflow: hidden;
    transition: background 0.2s, transform 0.12s, opacity 0.2s;
  }

  .submit-btn::before {
    content: '';
    position: absolute;
    inset: 0;
    background: rgba(255, 255, 255, 0.14);
    transform: translateX(-110%) skewX(-18deg);
    transition: transform 0.5s cubic-bezier(0.4, 0, 0.2, 1);
    pointer-events: none;
  }

  .submit-btn:not(:disabled):hover {
    background: var(--accent-hover);
  }

  .submit-btn:not(:disabled):hover::before {
    transform: translateX(120%) skewX(-18deg);
  }

  .submit-btn:not(:disabled):active {
    transform: scale(0.985);
  }

  .submit-btn.loading,
  .submit-btn:disabled {
    opacity: 0.65;
    cursor: default;
  }

  /* Spinner */
  .spinner {
    width: 14px;
    height: 14px;
    border: 2px solid rgba(255, 255, 255, 0.35);
    border-top-color: #fff;
    border-radius: 50%;
    animation: spin 0.65s linear infinite;
    flex-shrink: 0;
  }

  @keyframes spin {
    to { transform: rotate(360deg); }
  }

  /* Switch link */
  .form-switch {
    text-align: center;
    margin-top: 28px;
    font-size: 12.5px;
    color: var(--text-muted);
  }

  .switch-link {
    background: none;
    border: none;
    font-family: var(--font-sans);
    font-size: inherit;
    color: var(--accent);
    cursor: pointer;
    padding: 0;
    text-decoration: underline;
    text-underline-offset: 2px;
    transition: color 0.15s;
  }

  .switch-link:hover {
    color: var(--accent-hover);
  }

  /* ── Responsive ──────────────────────────────────── */
  @media (max-width: 800px) {
    .auth-shell {
      grid-template-columns: 1fr;
      grid-template-rows: auto 1fr;
    }

    .brand {
      padding: 28px 32px 32px;
      min-height: unset;
    }

    .brand-body {
      flex: unset;
    }

    .brand-headline {
      font-size: 40px;
      margin-bottom: 16px;
    }

    .brand-tagline {
      display: none;
    }

    .brand-arc {
      display: none;
    }

    .form-pane {
      padding: 40px 24px;
      align-items: flex-start;
    }
  }
</style>
