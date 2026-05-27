# Frontend

Svelte frontend for Quillama, bundled with Vite.

## Stack

- Svelte 4
- Vite 5
- marked + highlight.js for rendering model responses

## Setup

Install dependencies:

```bash
npm install
```

## Running

```bash
npm run dev -- --port 5050
```

The app will be available at http://localhost:5050. It expects the backend to be running at http://localhost:5051.

## Building

```bash
npm run build
```

The production build goes into the `dist/` folder.
