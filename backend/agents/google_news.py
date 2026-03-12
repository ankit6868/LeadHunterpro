"""TinyFish agent: scan Google News for industry news and company expansions."""
import os
from agents.tinyfish_client import run_tinyfish_agent

AGENT_TIMEOUT = 150


async def scan_google_news(icp: dict, push_event=None) -> list[dict]:
    if push_event:
        push_event("agent_start", "Scanning Google News for expansion signals...", {"source": "google_news"})

    if not os.getenv("TINYFISH_API_KEY"):
        if push_event:
            push_event("agent_result", "Google News: using demo data (no API key)", {"source": "google_news"})
        return _demo_google_news_results()

    industry = icp.get("industry", "SaaS")
    geography = icp.get("geography", "United States")

    goal = f"""
Search Google News for recent {industry} company news related to expansion, new hires, and growth:

1. Go to Google News
2. Search for: "{industry} company expansion OR new office OR key hire OR partnership"
3. Filter to "Past week" if possible
4. Extract the first 8 relevant results

For each article extract:
- company_name: the main company mentioned
- headline: exact article title
- signal_text: 1-2 sentence summary of the expansion/growth signal
- article_date: when published
- source_name: which publication (e.g. "Forbes", "Business Insider")

Skip articles that are:
- About funding (covered by another agent)
- General industry analysis without a specific company
- Older than 30 days

Return JSON:
{{"results": [{{"company_name": "string", "headline": "string", "signal_text": "string", "article_date": "string", "source_name": "string"}}]}}
"""

    raw = await run_tinyfish_agent(
        url="https://news.google.com/",
        goal=goal,
        browser_profile="lite",
        timeout=AGENT_TIMEOUT,
        push_event=push_event,
        source_label="google_news",
    )

    items = raw.get("results", [])
    if not items and isinstance(raw, dict):
        for key in raw:
            if isinstance(raw[key], list) and len(raw[key]) > 0:
                items = raw[key]
                break

    if not items:
        if push_event:
            push_event("agent_error", "Google News: no results found — using demo data", {"source": "google_news"})
        return _demo_google_news_results()

    if push_event:
        push_event("agent_result", f"Google News: found {len(items)} expansion signals", {"source": "google_news", "count": len(items)})

    return [
        {
            "company_name": item.get("company_name", ""),
            "signal_type": "expansion",
            "signal_text": item.get("signal_text", item.get("headline", "")),
            "source": "google_news",
            "source_url": "",
            "domain": "",
        }
        for item in items if item.get("company_name")
    ]


def _demo_google_news_results():
    return [
        {"company_name": "NovaTech Solutions", "signal_type": "expansion", "signal_text": "Opened new EMEA headquarters in Dublin, plans to hire 200 staff by Q3.", "source": "google_news", "source_url": "", "domain": "novatechsolutions.com"},
        {"company_name": "Relay Commerce", "signal_type": "expansion", "signal_text": "Announced strategic partnership with Shopify to power enterprise checkout flows.", "source": "google_news", "source_url": "", "domain": "relaycommerce.com"},
        {"company_name": "Cortex Systems", "signal_type": "expansion", "signal_text": "Named former Salesforce CRO as new Chief Revenue Officer to lead enterprise push.", "source": "google_news", "source_url": "", "domain": "cortexsystems.io"},
    ]
