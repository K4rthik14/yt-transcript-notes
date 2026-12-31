# TakeNote

Run `npm ci && npm run build && npm start` with Node 22 or later. Open http://127.0.0.1:3000. The production build bundles the Next.js export and caption API into one Worker. No key is required for extractive notes.

To enable optional AI, set OPENROUTER_API_KEY in the server environment. OPENROUTER_MODEL can override the default Llama model with another model ending in `:free`. When the provider has no capacity or the quota runs out, the browser ranks transcript sentences locally.

For development against the Python API, run `npm run dev` with FastAPI listening on localhost:8000. NEXT_PUBLIC_API_BASE_URL overrides the API address at build time.
