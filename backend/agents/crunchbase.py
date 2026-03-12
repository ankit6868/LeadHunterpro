"""TinyFish agent: scan Crunchbase for recently funded companies."""
import asyncio
import os

try:
    from tinyfish import AsyncTinyFish, BrowserProfile
    TINYFISH_AVAILABLE = True
except ImportError:
    TINYFISH_AVAILABLE = False

AGENT_TIMEOUT = 120


async def scan_crunchbase_funding(icp: dict, push_event=None) -> list[dict]:
    if push_event:
        push_event("agent_start", "Scanning Crunchbase for funding signals...", {"source": "crunchbase"})

    if not TINYFISH_AVAILABLE or not os.getenv("TINYFISH_API_KEY"):
        if push_event:
            push_event("agent_result", "Crunchbase: using demo data (no API key)", {"source": "crunchbase"})
        return _demo_crunchbase_results()

    client = AsyncTinyFish()

    goal = f"""
Find recently funded {icp.get("industry", "SaaS")} companies on Crunchbase:

1. Go to https://www.crunchbase.com/discover/organization.companies
2. Look for filter options for:
   - Industry/Category: {icp.get("industry", "SaaS")}
   - Last funding type: Seed, Series A, or Series B
3. Extract the first 12 companies shown

For each company extract:
- company_name: exact name
- funding_amount: e.g. "$5M" — if not shown, use "undisclosed"
- funding_round: Seed, Series A, Series B, etc.
- funding_date: when announced — approximate is fine
- company_description: one-line description

Close any paywall modals or sign-in prompts.
Do NOT attempt to log in.
Return only companies that appear to be B2B tech companies.

Return JSON:
{{"results": [{{"company_name": "string", "funding_amount": "string", "funding_round": "string", "funding_date": "string", "company_description": "string"}}]}}
"""

    try:
        result = await asyncio.wait_for(
            client.agent.run(
                url="https://www.crunchbase.com/discover/organization.companies",
                goal=goal,
                browser_profile=BrowserProfile.STEALTH,
            ),
            timeout=AGENT_TIMEOUT,
        )
        raw = result.result or {}
        items = raw.get("results", [])
        if push_event:
            push_event("agent_result", f"Crunchbase: found {len(items)} funding signals", {"source": "crunchbase", "count": len(items)})
        return [
            {
                "company_name": item.get("company_name", ""),
                "signal_type": "funding",
                "signal_text": f"Raised {item.get('funding_amount', 'funding')} {item.get('funding_round', '')} ({item.get('funding_date', 'recently')}). {item.get('company_description', '')}",
                "source": "crunchbase",
                "source_url": "",
                "domain": "",
            }
            for item in items if item.get("company_name")
        ]
    except asyncio.TimeoutError:
        if push_event:
            push_event("agent_error", "Crunchbase scan timed out — using demo data", {"source": "crunchbase"})
        return _demo_crunchbase_results()
    except Exception as e:
        if push_event:
            push_event("agent_error", f"Crunchbase scan error: {str(e)[:80]}", {"source": "crunchbase"})
        return _demo_crunchbase_results()


def _demo_crunchbase_results():
    return [
        {"company_name": "Vesper Analytics", "signal_type": "funding", "signal_text": "Raised $8M Series A (3 weeks ago). AI-powered business analytics platform.", "source": "crunchbase", "source_url": "", "domain": "vesperanalytics.com"},
        {"company_name": "Cortex Systems", "signal_type": "funding", "signal_text": "Raised $3.2M Seed (6 days ago). Workflow automation for enterprise teams.", "source": "crunchbase", "source_url": "", "domain": "cortexsystems.io"},
        {"company_name": "Aether Cloud", "signal_type": "funding", "signal_text": "Raised $15M Series B (2 months ago). Cloud infrastructure management.", "source": "crunchbase", "source_url": "", "domain": "aethercloud.com"},
        {"company_name": "Prism Revenue", "signal_type": "funding", "signal_text": "Raised $5.5M Series A (1 month ago). Revenue intelligence and forecasting.", "source": "crunchbase", "source_url": "", "domain": "prismrevenue.com"},
    ]
