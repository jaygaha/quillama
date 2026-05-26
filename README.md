# Quillama

A local dashboard for running and chatting with Ollama models. It gives you a clean UI for managing models, having conversations, translating text, and working with documents; all running on your own machine.

## What's inside

- [**backend**](./backend/README.md): FastAPI app that talks to the Ollama API and handles auth, chat sessions, and document context
- [**frontend**](./frontend/README.md): Svelte app served by Vite

## Requirements

- [Ollama](https://ollama.com) installed and running locally
- Python 3.11+
- Node.js 18+

## Running in development

There is a convenience script that starts both servers at once:

```bash
./run-dev.sh
```

- Frontend runs on http://localhost:5050
- Backend runs on http://localhost:5051

Or start them individually, see the READMEs inside `backend/` and `frontend/`.


### Default user

Use these credentials to login:

- username: admin
- password: admin123


### Screenshot

#### Login

![Login](screenshots/login.png)

#### Translate

![Translate](screenshots/translate.png)

#### New Chat

![New Chat](screenshots/new-chat.png)

# Contributing

Star the project if you find it useful :)

Fork and PR is welcome.

Happy coding 🚀
