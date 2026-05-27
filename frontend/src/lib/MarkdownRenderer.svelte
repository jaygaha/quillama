<script>
  import { marked } from 'marked';
  import hljs from 'highlight.js/lib/core';
  import python     from 'highlight.js/lib/languages/python';
  import javascript from 'highlight.js/lib/languages/javascript';
  import typescript from 'highlight.js/lib/languages/typescript';
  import bash       from 'highlight.js/lib/languages/bash';
  import json       from 'highlight.js/lib/languages/json';
  import html       from 'highlight.js/lib/languages/xml';   // covers html/xml
  import css        from 'highlight.js/lib/languages/css';
  import java       from 'highlight.js/lib/languages/java';
  import go         from 'highlight.js/lib/languages/go';
  import rust       from 'highlight.js/lib/languages/rust';
  import cpp        from 'highlight.js/lib/languages/cpp';
  import sql        from 'highlight.js/lib/languages/sql';
  import yaml       from 'highlight.js/lib/languages/yaml';
  import markdown   from 'highlight.js/lib/languages/markdown';
  import ruby       from 'highlight.js/lib/languages/ruby';
  import swift      from 'highlight.js/lib/languages/swift';
  import kotlin     from 'highlight.js/lib/languages/kotlin';
  import plaintext  from 'highlight.js/lib/languages/plaintext';

  hljs.registerLanguage('python',     python);
  hljs.registerLanguage('javascript', javascript);
  hljs.registerLanguage('js',         javascript);
  hljs.registerLanguage('typescript', typescript);
  hljs.registerLanguage('ts',         typescript);
  hljs.registerLanguage('bash',       bash);
  hljs.registerLanguage('sh',         bash);
  hljs.registerLanguage('shell',      bash);
  hljs.registerLanguage('json',       json);
  hljs.registerLanguage('html',       html);
  hljs.registerLanguage('xml',        html);
  hljs.registerLanguage('css',        css);
  hljs.registerLanguage('java',       java);
  hljs.registerLanguage('go',         go);
  hljs.registerLanguage('rust',       rust);
  hljs.registerLanguage('cpp',        cpp);
  hljs.registerLanguage('c',          cpp);
  hljs.registerLanguage('sql',        sql);
  hljs.registerLanguage('yaml',       yaml);
  hljs.registerLanguage('yml',        yaml);
  hljs.registerLanguage('markdown',   markdown);
  hljs.registerLanguage('ruby',       ruby);
  hljs.registerLanguage('swift',      swift);
  hljs.registerLanguage('kotlin',     kotlin);
  hljs.registerLanguage('plaintext',  plaintext);
  hljs.registerLanguage('txt',        plaintext);
  hljs.registerLanguage('text',       plaintext);

  export let content = '';

  // ── Configure marked once (module-level singleton) ──────────────────────────
  let _configured = false;
  function configureMarked() {
    if (_configured) return;
    _configured = true;

    marked.use({
      gfm: true,
      breaks: true,
      renderer: {
        // Code block with language label + copy button
        code(token) {
          const raw  = token.text ?? token;
          const lang = token.lang ?? '';
          const language = lang && hljs.getLanguage(lang) ? lang : 'plaintext';
          const highlighted = hljs.highlight(raw, { language }).value;
          return `<div class="md-code-block">
            <div class="md-code-header">
              <span class="md-code-lang">${lang || 'text'}</span>
              <button class="md-copy-btn" aria-label="Copy code">Copy</button>
            </div>
            <pre><code class="hljs language-${language}">${highlighted}</code></pre>
          </div>`;
        },
      },
    });
  }

  configureMarked();

  $: renderedHtml = content ? /** @type {string} */ (marked.parse(content)) : '';

  // ── Copy button via event delegation ────────────────────────────────────────
  function handleClick(e) {
    const btn = e.target.closest('.md-copy-btn');
    if (!btn) return;

    // Read raw text from the rendered <code> element — textContent decodes HTML entities
    const code = btn.closest('.md-code-block')?.querySelector('code')?.textContent ?? '';
    navigator.clipboard.writeText(code).then(() => {
      btn.textContent = 'Copied!';
      btn.classList.add('copied');
      setTimeout(() => {
        btn.textContent = 'Copy';
        btn.classList.remove('copied');
      }, 2000);
    });
  }
</script>

<!-- svelte-ignore a11y-click-events-have-key-events a11y-no-static-element-interactions -->
<div class="markdown" on:click={handleClick}>
  {@html renderedHtml}
</div>

<style>
  /* ── Markdown base ────────────────────────────────────────────────────────── */
  .markdown {
    font-size: 13.5px;
    line-height: 1.7;
    color: var(--text-body);
    word-break: break-word;
  }

  .markdown :global(p)            { margin: 0 0 0.75em; }
  .markdown :global(p:last-child) { margin-bottom: 0; }

  .markdown :global(h1),
  .markdown :global(h2),
  .markdown :global(h3),
  .markdown :global(h4) {
    font-family: var(--font-serif);
    font-weight: 500;
    color: var(--text-ink);
    margin: 1em 0 0.4em;
    line-height: 1.3;
  }
  .markdown :global(h1) { font-size: 1.4em; }
  .markdown :global(h2) { font-size: 1.2em; }
  .markdown :global(h3) { font-size: 1.05em; }
  .markdown :global(h4) { font-size: 1em; }

  .markdown :global(ul),
  .markdown :global(ol) {
    margin: 0.4em 0 0.75em;
    padding-left: 1.5em;
  }
  .markdown :global(li) { margin-bottom: 0.2em; }

  .markdown :global(strong) { font-weight: 600; color: var(--text-ink); }
  .markdown :global(em)     { font-style: italic; }

  .markdown :global(a) {
    color: var(--accent);
    text-decoration: underline;
    text-underline-offset: 2px;
  }

  .markdown :global(blockquote) {
    margin: 0.6em 0;
    padding: 0.4em 0.75em;
    border-left: 3px solid var(--accent);
    background: var(--accent-bg);
    border-radius: 0 var(--r-sm) var(--r-sm) 0;
    color: var(--text-muted);
    font-style: italic;
  }

  .markdown :global(hr) {
    border: none;
    border-top: 1px solid var(--border);
    margin: 0.75em 0;
  }

  .markdown :global(table) {
    width: 100%;
    border-collapse: collapse;
    font-size: 13px;
    margin: 0.6em 0;
  }
  .markdown :global(th),
  .markdown :global(td) {
    padding: 6px 10px;
    border: 1px solid var(--border);
    text-align: left;
  }
  .markdown :global(th) {
    background: var(--bg-subtle);
    font-weight: 600;
    color: var(--text-ink);
  }
  .markdown :global(tr:nth-child(even) td) { background: var(--bg-surface); }

  /* ── Inline code ──────────────────────────────────────────────────────────── */
  .markdown :global(code:not(.hljs)) {
    font-family: 'SF Mono', 'Fira Code', 'Cascadia Code', monospace;
    font-size: 0.875em;
    background: var(--bg-subtle);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 1px 5px;
    color: #B85C38;
  }

  /* ── Code block container ─────────────────────────────────────────────────── */
  .markdown :global(.md-code-block) {
    margin: 0.6em 0;
    border: 1px solid var(--border);
    border-radius: var(--r-md);
    overflow: hidden;
    font-size: 12.5px;
  }

  .markdown :global(.md-code-header) {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 6px 12px;
    background: #EDE8E1;
    border-bottom: 1px solid var(--border);
  }

  .markdown :global(.md-code-lang) {
    font-family: 'SF Mono', 'Fira Code', monospace;
    font-size: 11px;
    font-weight: 500;
    color: var(--text-muted);
    letter-spacing: 0.04em;
    text-transform: lowercase;
  }

  .markdown :global(.md-copy-btn) {
    font-family: var(--font-sans);
    font-size: 11px;
    font-weight: 500;
    color: var(--text-muted);
    background: none;
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 2px 8px;
    cursor: pointer;
    transition: all 0.13s;
    line-height: 1.5;
  }

  .markdown :global(.md-copy-btn:hover) {
    color: var(--text-body);
    border-color: var(--border-focus);
    background: #fff;
  }

  .markdown :global(.md-copy-btn.copied) {
    color: var(--accent);
    border-color: var(--accent);
    background: var(--accent-bg);
  }

  .markdown :global(.md-code-block pre) {
    margin: 0;
    padding: 14px 16px;
    overflow-x: auto;
    background: #F8F4EF;
  }

  .markdown :global(.md-code-block code) {
    font-family: 'SF Mono', 'Fira Code', 'Cascadia Code', 'Menlo', monospace;
    font-size: 12.5px;
    line-height: 1.65;
    background: none !important;
    border: none !important;
    padding: 0 !important;
    color: #2D2926;
  }

  /* ── Custom hljs theme (warm editorial) ────────────────────────────────────── */
  .markdown :global(.hljs)              { background: #F8F4EF; color: #2D2926; }
  .markdown :global(.hljs-keyword),
  .markdown :global(.hljs-selector-tag),
  .markdown :global(.hljs-tag)          { color: #4D7D6E; font-weight: 500; }
  .markdown :global(.hljs-string),
  .markdown :global(.hljs-attr),
  .markdown :global(.hljs-attribute)    { color: #8B5A2B; }
  .markdown :global(.hljs-comment),
  .markdown :global(.hljs-quote)        { color: #ABA7A2; font-style: italic; }
  .markdown :global(.hljs-number),
  .markdown :global(.hljs-literal)      { color: #B85C38; }
  .markdown :global(.hljs-title),
  .markdown :global(.hljs-title.class_){ color: #3A6090; font-weight: 500; }
  .markdown :global(.hljs-built_in),
  .markdown :global(.hljs-class)        { color: #7B5EA7; }
  .markdown :global(.hljs-type)         { color: #2D6B87; }
  .markdown :global(.hljs-variable),
  .markdown :global(.hljs-name)         { color: #2D2926; }
  .markdown :global(.hljs-params)       { color: #6B5744; }
  .markdown :global(.hljs-operator),
  .markdown :global(.hljs-punctuation)  { color: #7A7570; }
  .markdown :global(.hljs-meta)         { color: #9E7B50; }
  .markdown :global(.hljs-addition)     { color: #2E7D52; background: #EBF5EE; }
  .markdown :global(.hljs-deletion)     { color: #991B1B; background: #FEF2F2; }
  .markdown :global(.hljs-emphasis)     { font-style: italic; }
  .markdown :global(.hljs-strong)       { font-weight: bold; }
</style>
