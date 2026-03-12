"""Orchestrates all TinyFish agents in parallel and deduplicates results."""
import asyncio
from agents.linkedin import scan_linkedin_jobs
from agents.crunchbase import scan_crunchbase_funding
from agents.techcrunch import scan_techcrunch_news
from agents.google_news import scan_google_news
from agents.producthunt import scan_producthunt_launches
from agents.enrichment import batch_enrich


async def run_full_scan(icp, push_event=None) -> list[dict]:
    icp_dict = icp.model_dump()
    signals = icp_dict.get("signals", ["hiring", "funding", "product_launch"])

    tasks = []
    if "hiring" in signals:
        tasks.append(scan_linkedin_jobs(icp_dict, push_event))
    if "funding" in signals:
        tasks.append(scan_crunchbase_funding(icp_dict, push_event))
    if "product_launch" in signals:
        tasks.append(scan_techcrunch_news(icp_dict, push_event))
    if "expansion" in signals:
        tasks.append(scan_google_news(icp_dict, push_event))
    if "new_product" in signals:
        tasks.append(scan_producthunt_launches(icp_dict, push_event))

    # Always run at least the core 3 if none specifically selected
    if not tasks:
        tasks = [
            scan_linkedin_jobs(icp_dict, push_event),
            scan_crunchbase_funding(icp_dict, push_event),
            scan_techcrunch_news(icp_dict, push_event),
        ]

    results = await asyncio.gather(*tasks, return_exceptions=True)

    all_leads = []
    for r in results:
        if isinstance(r, Exception):
            if push_event:
                push_event("agent_error", f"Agent failed: {str(r)[:80]}", {"source": "system"})
            continue
        all_leads.extend(r)

    deduped = _deduplicate(all_leads)

    # Enrich top leads with company website data
    if deduped and icp_dict.get("enrich", True):
        try:
            deduped = await batch_enrich(deduped, push_event, max_enrichments=5)
        except Exception as e:
            if push_event:
                push_event("agent_error", f"Enrichment failed: {str(e)[:80]}", {"source": "enrichment"})

    return deduped


def _deduplicate(leads: list[dict]) -> list[dict]:
    """Merge leads from the same company, combining their signals."""
    seen: dict[str, dict] = {}
    for lead in leads:
        name = lead.get("company_name", "").lower().strip()
        if not name:
            continue
        if name in seen:
            existing = seen[name]
            existing["signal_count"] = existing.get("signal_count", 1) + 1
            existing["signal_text"] += f" | Also: {lead.get('signal_text', '')}"
            if lead.get("signal_type") not in existing.get("all_signals", []):
                existing.setdefault("all_signals", [existing["signal_type"]]).append(lead["signal_type"])
            # Merge domain if missing
            if lead.get("domain") and not existing.get("domain"):
                existing["domain"] = lead["domain"]
            # Merge enrichment
            if lead.get("enrichment") and not existing.get("enrichment"):
                existing["enrichment"] = lead["enrichment"]
        else:
            lead["signal_count"] = 1
            lead["all_signals"] = [lead.get("signal_type", "")]
            seen[name] = lead

    return list(seen.values())
