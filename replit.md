# LeadHunter Pro

An AI-powered lead generation tool that scans the web for hiring signals and drafts personalized outreach emails.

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

## Environment Variables

Copy `.env.example` to `.env` and fill in:

| Variable | Description |
|---|---|
| `TINYFISH_API_KEY` | TinyFish web browsing agent API key — get one at https://agent.tinyfish.ai/api-keys |
| `OPENROUTER_API_KEY` | OpenRouter API key for AI email drafting (free) — get one at https://openrouter.ai/keys |
| `NEXT_PUBLIC_API_URL` | Backend URL (leave as `http://localhost:8000` for local dev) |

## Key Files

- `start.sh` — unified startup script
- `frontend/package.json` — Next.js scripts (port 5000, host 0.0.0.0 for Replit)
- `frontend/next.config.js` — proxies `/api/*` to the backend
- `backend/main.py` — FastAPI entry point
- `backend/requirements.txt` — Python dependencies
- `backend/agents/` — TinyFish web scraping agents (LinkedIn, Crunchbase, TechCrunch)
- `backend/services/` — Email drafting (OpenRouter) and lead scoring logic
- `backend/db/` — In-memory run/lead store

## Notes

- The app works without API keys using demo/mock data
- Port 5000 is required for Replit's webview
- Backend CORS is open (`allow_origins=["*"]`) — suitable for development
