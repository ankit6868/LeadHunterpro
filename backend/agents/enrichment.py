"""
TinyFish agent: enrich leads by visiting their company website.

Extracts company description, key products, team size hints, and domain info
to improve email personalization and lead scoring.
"""
import os
from agents.tinyfish_client import run_tinyfish_agent

AGENT_TIMEOUT = 90


async def enrich_company(company_name: str, domain: str = "", push_event=None) -> dict:
    """Visit a company's website and extract enrichment data."""
    if not os.getenv("TINYFISH_API_KEY"):
        return {}

    # Try to find the company website
    if domain:
        url = f"https://{domain}"
    else:
        url = f"https://www.google.com/search?q={company_name}+official+website"

    goal = f"""
Find and visit the official website for "{company_name}".

Extract the following information from their homepage and about page:
- company_description: 2-3 sentence summary of what the company does
- products: list of main products or services
- target_market: who their customers are (enterprise, SMB, consumers, etc.)
- company_size_hint: any indication of company size (team page count, office locations, etc.)
- tech_stack_hints: any technologies mentioned (AI, cloud, etc.)
- recent_news: any recent announcements visible on the homepage
- domain: the company's actual domain name

Return JSON:
{{"company_description": "string", "products": ["string"], "target_market": "string", "company_size_hint": "string", "tech_stack_hints": ["string"], "recent_news": "string", "domain": "string"}}
"""

    result = await run_tinyfish_agent(
        url=url,
        goal=goal,
        browser_profile="lite",
        timeout=AGENT_TIMEOUT,
        push_event=push_event,
        source_label="enrichment",
    )

    return result


async def batch_enrich(leads: list[dict], push_event=None, max_enrichments: int = 5) -> list[dict]:
    """Enrich the top N leads with company website data."""
    import asyncio

    if not os.getenv("TINYFISH_API_KEY"):
        return leads

    if push_event:
        push_event("status", f"Enriching top {min(len(leads), max_enrichments)} companies via web...", {"source": "enrichment"})

    tasks = []
    for lead in leads[:max_enrichments]:
        tasks.append(enrich_company(
            lead.get("company_name", ""),
            lead.get("domain", ""),
            push_event=push_event,
        ))

    results = await asyncio.gather(*tasks, return_exceptions=True)

    for i, result in enumerate(results):
        if i < len(leads) and isinstance(result, dict) and result:
            leads[i]["enrichment"] = result
            if result.get("domain") and not leads[i].get("domain"):
                leads[i]["domain"] = result["domain"]
            if result.get("company_description"):
                leads[i]["company_description"] = result["company_description"]

    if push_event:
        enriched_count = sum(1 for r in results if isinstance(r, dict) and r)
        push_event("agent_result", f"Enriched {enriched_count} companies with website data", {"source": "enrichment", "count": enriched_count})

    return leads
