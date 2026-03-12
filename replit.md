# LeadHunter Pro

An AI-powered lead generation tool that scans the web for buying signals (hiring, funding, product launches) and drafts personalized outreach emails.

## Architecture

- **Frontend**: Next.js 14 (TypeScript, Tailwind CSS) — runs on port 5000
- **Backend**: FastAPI (Python 3.11) — runs on port 8000
- **Location**: Monorepo — `frontend/` and `backend/` directories at root

## Running the App

Everything starts via `start.sh`:
1. Installs Python backend dependencies
2. Installs Node.js frontend dependencies
3. Starts FastAPI backend on port 8000 (background)
4. Starts Next.js frontend on port 5000 (foreground, Replit webview)

## Environment Variables / Secrets

| Variable | Description |
|---|---|
| `TINYFISH_API_KEY` | TinyFish web browsing agent API key — get at https://agent.tinyfish.ai/api-keys |
| `OPENROUTER_API_KEY` | OpenRouter API key for AI email drafting (free tier) — get at https://openrouter.ai/keys |

Without API keys, the app uses demo/mock data and still functions fully.

## Key Files

- `start.sh` — unified startup script using absolute paths
- `frontend/package.json` — Next.js scripts (port 5000, host 0.0.0.0 for Replit)
- `frontend/next.config.js` — proxies `/api/*` to the backend (server-side)
- `frontend/src/lib/api.ts` — API client uses relative URLs (proxied by Next.js)
- `frontend/src/app/globals.css` — all CSS variables and animations
- `backend/main.py` — FastAPI entry point with CORS and SSE streaming
- `backend/requirements.txt` — Python dependencies
- `backend/agents/` — TinyFish web scraping agents (LinkedIn, Crunchbase, TechCrunch)
- `backend/services/email_drafter.py` — OpenRouter AI email drafting with model fallbacks
- `backend/services/lead_scorer.py` — signal-based lead scoring algorithm
- `backend/db/store.py` — in-memory run/lead store (thread-safe)

## Dependency Versions (Critical)

- `tinyfish>=0.2.2` — uses `result.result` (not `result.result_json`)
- `openai>=1.30.0` — compatible with `httpx>=0.27.0`
- `httpx>=0.27.0` — required by tinyfish 0.2.x

## How Scanning Works

1. User configures ICP (industry, company size, geo, titles, signal types)
2. POST `/api/runs` creates a run and fires 3 async TinyFish agents in parallel
3. Each agent has a 120-second timeout; falls back to demo data on timeout/error
4. SSE stream at `/api/runs/{id}/stream` pushes progress events to the frontend
5. After scanning, leads are scored and top 15 get AI-drafted emails via OpenRouter
6. Free models: deepseek/deepseek-chat-v3-0324:free → llama-4-maverick → mistral-small

## Notes

- Port 5000 is required for Replit's webview
- Frontend API calls use relative URLs (`''`) so Next.js proxy routes to backend
- Backend CORS is open (`allow_origins=["*"]`) — suitable for development
- LinkedIn agent often times out (120s) due to login walls — falls back to demo data
- Crunchbase agent returns 0 results without login — expected behavior
