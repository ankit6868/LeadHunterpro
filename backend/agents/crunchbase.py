"""
TinyFish agent: scan TechCrunch Venture section for recently funded companies.

Uses TechCrunch /category/venture/ instead of Crunchbase directly — Crunchbase
requires login so always returns 0 results. TechCrunch venture news is fully
public and updated daily with funding announcements.
"""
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
        push_event("agent_start", "Scanning TechCrunch Venture for funding signals...", {"source": "crunchbase"})

    if not TINYFISH_AVAILABLE or not os.getenv("TINYFISH_API_KEY"):
        if push_event:
            push_event("agent_result", "Funding: using demo data (no API key)", {"source": "crunchbase"})
        return _demo_crunchbase_results()

    client = AsyncTinyFish()
    industry = icp.get("industry", "SaaS")

    goal = f"""
Go to TechCrunch's venture/funding section and find recent funding announcements for {industry} companies.

Steps:
1. Navigate to https://techcrunch.com/category/venture/
2. Look through the article list for funding announcements (headlines with "raises", "funding", "Series A/B/C", "seed round", etc.)
3. Collect the first 10 relevant articles

For each funding article extract:
- company_name: the startup that raised money
- funding_amount: e.g. "$12M" — from the headline or summary
- funding_round: Seed, Series A, Series B, etc.
- funding_date: when it was published (e.g. "2 days ago", "March 10")
- company_description: one sentence about what the company does

Skip articles that are not about specific startup fundraises (e.g. skip market analysis, VC firm news, roundups).

Return JSON:
{{"results": [{{"company_name": "string", "funding_amount": "string", "funding_round": "string", "funding_date": "string", "company_description": "string"}}]}}
"""

    try:
        result = await asyncio.wait_for(
            client.agent.run(
                url="https://techcrunch.com/category/venture/",
                goal=goal,
            ),
            timeout=AGENT_TIMEOUT,
        )
        raw = result.result or {}
        items = raw.get("results", [])
        if push_event:
            push_event("agent_result", f"Funding: found {len(items)} funding signals", {"source": "crunchbase", "count": len(items)})
        return [
            {
                "company_name": item.get("company_name", ""),
                "signal_type": "funding",
                "signal_text": f"Raised {item.get('funding_amount', 'funding')} {item.get('funding_round', '')} ({item.get('funding_date', 'recently')}). {item.get('company_description', '')}".strip(),
                "source": "crunchbase",
                "source_url": "https://techcrunch.com/category/venture/",
                "domain": "",
            }
            for item in items if item.get("company_name")
        ]
    except asyncio.TimeoutError:
        if push_event:
            push_event("agent_error", "Funding scan timed out — using demo data", {"source": "crunchbase"})
        return _demo_crunchbase_results()
    except Exception as e:
        if push_event:
            push_event("agent_error", f"Funding scan error: {str(e)[:80]}", {"source": "crunchbase"})
        return _demo_crunchbase_results()


def _demo_crunchbase_results():
    return [
        {"company_name": "Vesper Analytics", "signal_type": "funding", "signal_text": "Raised $8M Series A (3 weeks ago). AI-powered business analytics platform.", "source": "crunchbase", "source_url": "", "domain": "vesperanalytics.com"},
        {"company_name": "Cortex Systems", "signal_type": "funding", "signal_text": "Raised $3.2M Seed (6 days ago). Workflow automation for enterprise teams.", "source": "crunchbase", "source_url": "", "domain": "cortexsystems.io"},
        {"company_name": "Aether Cloud", "signal_type": "funding", "signal_text": "Raised $15M Series B (2 months ago). Cloud infrastructure management.", "source": "crunchbase", "source_url": "", "domain": "aethercloud.com"},
        {"company_name": "Prism Revenue", "signal_type": "funding", "signal_text": "Raised $5.5M Series A (1 month ago). Revenue intelligence and forecasting.", "source": "crunchbase", "source_url": "", "domain": "prismrevenue.com"},
    ]
