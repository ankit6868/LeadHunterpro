# LeadHunter Pro 🎯

> **TinyFish Hackathon 2026** — AI sales intelligence that browses the live web to find companies actively buying, right now.

## What It Does

LeadHunter Pro runs TinyFish web agents in parallel to scan:
- **LinkedIn** — companies posting Sales/GTM jobs (hiring signal)
- **Crunchbase** — companies that just raised funding (funding signal)
- **TechCrunch** — companies that just launched a product (launch signal)

Then a **free AI model via OpenRouter** drafts a personalized email for each lead referencing the specific buying signal.

## Free AI Models Used

| Model | Provider | Why |
|-------|----------|-----|
| `deepseek/deepseek-chat-v3-0324:free` | DeepSeek | Best structured JSON output (primary) |
| `meta-llama/llama-4-maverick:free` | Meta | Strong general model (fallback) |
| `mistralai/mistral-small-3.1-24b-instruct:free` | Mistral | Reliable fallback |

All models are **100% free** via OpenRouter — no credit card required.

## Quick Start

### 1. Get your free API keys

| Service | Where | Cost |
|---------|-------|------|
| TinyFish | https://agent.tinyfish.ai/api-keys | 500 free steps included |
| OpenRouter | https://openrouter.ai/keys | 100% free, no card needed |

### 2. Configure

```bash
cp .env.example backend/.env
# Edit backend/.env with your keys
```

### 3. Run

```bash
bash start.sh
```

- Frontend: http://localhost:3000
- Backend: http://localhost:8000/docs

## Replit Deployment

1. Upload this ZIP to Replit
2. Add **Secrets**:
   - `TINYFISH_API_KEY`
   - `OPENROUTER_API_KEY`
3. Set `NEXT_PUBLIC_API_URL` in `frontend/.env.local` to your backend Replit URL
4. Click **Run**

## Demo Mode

No API keys? The app works with **demo data automatically** — all agents fall back to realistic sample leads so you can test the full UI without any setup.

## Tech Stack

| Layer | Tech |
|-------|------|
| Frontend | Next.js 14, Tailwind CSS |
| Backend | FastAPI, Python 3.11+ |
| Agents | TinyFish Web Agent API |
| AI (free) | DeepSeek V3 / Llama 4 via OpenRouter |
| Storage | In-memory (hackathon) |

## Architecture

```
User → Next.js → FastAPI → asyncio.gather([
  TinyFish → LinkedIn jobs,
  TinyFish → Crunchbase funding,
  TinyFish → TechCrunch news
]) → merge + score → OpenRouter(DeepSeek/Llama free) → emails → SSE → UI
```
