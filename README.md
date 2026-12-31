# TakeNote

[Open the live demo](https://takenote-yt-karthik.alertflag65536.chatgpt.site)

Turn a YouTube link or pasted transcript into study notes, a summary, or flashcards. Try the sample transcript to see all three formats. Copy the result or download a Markdown file.

## Run locally

Use Node.js 22 or later.

```sh
cd frontend
npm ci
npm run build
npm start
```

Open http://127.0.0.1:3000. The Next.js export and the caption API run together. No API key is required. If YouTube blocks a video’s captions, paste the text from **Show transcript**.

## How it works

The public demo ranks sentences by repeated terms, preserves their order, and turns selected words into fill-in-the-blank exercises. This runs in the browser without paid model calls. The server handles caption retrieval.

For optional AI generation, set a server-side OpenRouter key as described in [the frontend guide](frontend/README.md). The Worker accepts only models with the `:free` suffix. If the quota runs out, the app displays a notice and switches to transcript excerpts.

## Python development backend

The existing FastAPI service supports Gemini through a local `.env` file. Start it with `uv run uvicorn backend.main:app --reload`, then use `npm run dev` in `frontend`. Run the Python tests with `uv run pytest`. The legacy Streamlit interface is optional and separate from the deployed app.
