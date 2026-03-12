"""Orchestrates all TinyFish agents in parallel and deduplicates results."""
import asyncio
from agents.linkedin import scan_linkedin_jobs
from agents.crunchbase import scan_crunchbase_funding
from agents.techcrunch import scan_techcrunch_news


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

    results = await asyncio.gather(*tasks, return_exceptions=True)

    all_leads = []
    for r in results:
        if isinstance(r, Exception):
            continue
        all_leads.extend(r)

    return _deduplicate(all_leads)


def _deduplicate(leads: list[dict]) -> list[dict]:
    """Merge leads from the same company, combining their signals."""
    seen: dict[str, dict] = {}
    for lead in leads:
        name = lead.get("company_name", "").lower().strip()
        if not name:
            continue
        if name in seen:
            # Append signal info
            existing = seen[name]
            existing["signal_count"] = existing.get("signal_count", 1) + 1
            existing["signal_text"] += f" | Also: {lead.get('signal_text', '')}"
            if lead.get("signal_type") not in existing.get("all_signals", []):
                existing.setdefault("all_signals", [existing["signal_type"]]).append(lead["signal_type"])
        else:
            lead["signal_count"] = 1
            lead["all_signals"] = [lead.get("signal_type", "")]
            seen[name] = lead

    return list(seen.values())
