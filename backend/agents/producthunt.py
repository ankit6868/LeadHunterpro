"""TinyFish agent: scan Product Hunt for recently launched products."""
import os
from agents.tinyfish_client import run_tinyfish_agent

AGENT_TIMEOUT = 150


async def scan_producthunt_launches(icp: dict, push_event=None) -> list[dict]:
    if push_event:
        push_event("agent_start", "Scanning Product Hunt for new launches...", {"source": "producthunt"})

    if not os.getenv("TINYFISH_API_KEY"):
        if push_event:
            push_event("agent_result", "Product Hunt: using demo data (no API key)", {"source": "producthunt"})
        return _demo_producthunt_results()

    industry = icp.get("industry", "SaaS")

    goal = f"""
Go to Product Hunt and find recently launched products related to {industry}:

1. Navigate to https://www.producthunt.com/
2. Look at the featured/top products from today and recent days
3. Find products related to {industry}, sales tools, business software, or B2B
4. Extract up to 8 relevant products

For each product extract:
- company_name: the product/company name
- tagline: the product tagline
- signal_text: what the product does in 1-2 sentences
- upvotes: number of upvotes if visible
- launch_date: when it was launched

Return JSON:
{{"results": [{{"company_name": "string", "tagline": "string", "signal_text": "string", "upvotes": "string", "launch_date": "string"}}]}}
"""

    raw = await run_tinyfish_agent(
        url="https://www.producthunt.com/",
        goal=goal,
        browser_profile="lite",
        timeout=AGENT_TIMEOUT,
        push_event=push_event,
        source_label="producthunt",
    )

    items = raw.get("results", [])
    if not items and isinstance(raw, dict):
        for key in raw:
            if isinstance(raw[key], list) and len(raw[key]) > 0:
                items = raw[key]
                break

    if not items:
        if push_event:
            push_event("agent_error", "Product Hunt: no results found — using demo data", {"source": "producthunt"})
        return _demo_producthunt_results()

    if push_event:
        push_event("agent_result", f"Product Hunt: found {len(items)} new launches", {"source": "producthunt", "count": len(items)})

    return [
        {
            "company_name": item.get("company_name", ""),
            "signal_type": "product_launch",
            "signal_text": f"{item.get('tagline', '')} — {item.get('signal_text', '')}".strip(" —"),
            "source": "producthunt",
            "source_url": "",
            "domain": "",
        }
        for item in items if item.get("company_name")
    ]


def _demo_producthunt_results():
    return [
        {"company_name": "SignalStack", "signal_type": "product_launch", "signal_text": "Real-time buying intent signals for B2B sales teams. Just launched with 400+ upvotes.", "source": "producthunt", "source_url": "", "domain": "signalstack.io"},
        {"company_name": "DealFlow AI", "signal_type": "product_launch", "signal_text": "AI-powered deal scoring and pipeline management. Launched today on Product Hunt.", "source": "producthunt", "source_url": "", "domain": "dealflow.ai"},
    ]
