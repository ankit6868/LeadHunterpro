"""TinyFish agent: scan TechCrunch for product launches and company news."""
import asyncio
import os

try:
    from tinyfish import AsyncTinyFish, BrowserProfile
    TINYFISH_AVAILABLE = True
except ImportError:
    TINYFISH_AVAILABLE = False

AGENT_TIMEOUT = 120


async def scan_techcrunch_news(icp: dict, push_event=None) -> list[dict]:
    if push_event:
        push_event("agent_start", "Scanning TechCrunch for product launch signals...", {"source": "techcrunch"})

    if not TINYFISH_AVAILABLE or not os.getenv("TINYFISH_API_KEY"):
        if push_event:
            push_event("agent_result", "TechCrunch: using demo data (no API key)", {"source": "techcrunch"})
        return _demo_techcrunch_results()

    client = AsyncTinyFish()
    industry = icp.get("industry", "SaaS")

    goal = f"""
Search TechCrunch for recent news about {industry} companies:

1. Go to https://techcrunch.com/
2. Use the search box to search for: "{industry} product launch OR expansion"
3. Extract the first 8 articles from results

For each article:
- company_name: the main company the article covers
- headline: exact article title
- signal_text: 1-2 sentence summary of what the company did
- article_date: when published

Skip articles about:
- Funding rounds (we cover those separately)
- Broad industry roundups
- Opinion pieces with no specific company focus

Return JSON:
{{"results": [{{"company_name": "string", "headline": "string", "signal_text": "string", "article_date": "string"}}]}}
"""

    try:
        result = await asyncio.wait_for(
            client.agent.run(
                url="https://techcrunch.com/",
                goal=goal,
            ),
            timeout=AGENT_TIMEOUT,
        )
        raw = result.result or {}
        items = raw.get("results", [])
        if push_event:
            push_event("agent_result", f"TechCrunch: found {len(items)} news signals", {"source": "techcrunch", "count": len(items)})
        return [
            {
                "company_name": item.get("company_name", ""),
                "signal_type": "product_launch",
                "signal_text": item.get("signal_text", item.get("headline", "")),
                "source": "techcrunch",
                "source_url": "",
                "domain": "",
            }
            for item in items if item.get("company_name")
        ]
    except asyncio.TimeoutError:
        if push_event:
            push_event("agent_error", "TechCrunch scan timed out — using demo data", {"source": "techcrunch"})
        return _demo_techcrunch_results()
    except Exception as e:
        if push_event:
            push_event("agent_error", f"TechCrunch scan error: {str(e)[:80]}", {"source": "techcrunch"})
        return _demo_techcrunch_results()


def _demo_techcrunch_results():
    return [
        {"company_name": "Meridian AI", "signal_type": "product_launch", "signal_text": "Launched Meridian 2.0 with real-time data connectors for Salesforce and HubSpot, targeting mid-market sales teams.", "source": "techcrunch", "source_url": "", "domain": "meridian.ai"},
        {"company_name": "Stackform", "signal_type": "product_launch", "signal_text": "Announced expansion into European markets, opening London office and hiring 40 go-to-market staff.", "source": "techcrunch", "source_url": "", "domain": "stackform.io"},
        {"company_name": "Lucent Labs", "signal_type": "product_launch", "signal_text": "Launched new enterprise tier after 18 months in beta — targeting Fortune 500 compliance teams.", "source": "techcrunch", "source_url": "", "domain": "lucentlabs.com"},
    ]
