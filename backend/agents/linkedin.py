"""TinyFish agent: scan LinkedIn for companies hiring in Sales/GTM roles."""
import asyncio
import os

try:
    from tinyfish import AsyncTinyFish, BrowserProfile
    TINYFISH_AVAILABLE = True
except ImportError:
    TINYFISH_AVAILABLE = False

AGENT_TIMEOUT = 120


async def scan_linkedin_jobs(icp: dict, push_event=None) -> list[dict]:
    if push_event:
        push_event("agent_start", "Scanning LinkedIn for hiring signals...", {"source": "linkedin"})

    if not TINYFISH_AVAILABLE or not os.getenv("TINYFISH_API_KEY"):
        if push_event:
            push_event("agent_result", "LinkedIn: using demo data (no API key)", {"source": "linkedin"})
        return _demo_linkedin_results()

    client = AsyncTinyFish()
    titles = ", ".join(icp.get("target_titles", ["VP Sales", "Head of Sales"]))

    goal = f"""
Search LinkedIn Jobs for the following criteria:
- Job titles: {titles}
- Industry: {icp.get("industry", "SaaS")}
- Location: {icp.get("geography", "United States")}
- Posted within: last 14 days

Steps:
1. Go to the LinkedIn jobs search page
2. Search for "{icp.get("target_titles", ["VP Sales"])[0]}" jobs
3. Apply the "Past 2 weeks" date filter if visible
4. Scroll down to load all visible results
5. Extract the first 15 unique results

For each job posting extract ONLY:
- company_name: exact company name
- job_title: exact job title
- posted_date: how long ago (e.g. "3 days ago")
- job_url: full URL to posting

Close any sign-in popups or banners.
Do NOT click any job to open it — extract from list view only.
Stop after 15 results.

Return as JSON:
{{"results": [{{"company_name": "string", "job_title": "string", "posted_date": "string", "job_url": "string"}}]}}
"""

    try:
        result = await asyncio.wait_for(
            client.agent.run(
                url="https://www.linkedin.com/jobs/search/",
                goal=goal,
                browser_profile=BrowserProfile.STEALTH,
            ),
            timeout=AGENT_TIMEOUT,
        )
        raw = result.result or {}
        items = raw.get("results", [])
        if push_event:
            push_event("agent_result", f"LinkedIn: found {len(items)} hiring signals", {"source": "linkedin", "count": len(items)})
        return [
            {
                "company_name": item.get("company_name", ""),
                "signal_type": "hiring",
                "signal_text": f"Hiring {item.get('job_title', 'Sales role')} ({item.get('posted_date', 'recently')})",
                "source": "linkedin",
                "source_url": item.get("job_url", ""),
                "domain": "",
            }
            for item in items if item.get("company_name")
        ]
    except asyncio.TimeoutError:
        if push_event:
            push_event("agent_error", "LinkedIn scan timed out — using demo data", {"source": "linkedin"})
        return _demo_linkedin_results()
    except Exception as e:
        if push_event:
            push_event("agent_error", f"LinkedIn scan error: {str(e)[:80]}", {"source": "linkedin"})
        return _demo_linkedin_results()


def _demo_linkedin_results():
    """Demo data when no API key is set."""
    return [
        {"company_name": "Vesper Analytics", "signal_type": "hiring", "signal_text": "Hiring VP Sales (8 days ago)", "source": "linkedin", "source_url": "", "domain": "vesperanalytics.com"},
        {"company_name": "Stackform", "signal_type": "hiring", "signal_text": "Hiring Head of Sales (5 days ago)", "source": "linkedin", "source_url": "", "domain": "stackform.io"},
        {"company_name": "Meridian AI", "signal_type": "hiring", "signal_text": "Hiring 3x Account Executive (2 days ago)", "source": "linkedin", "source_url": "", "domain": "meridian.ai"},
        {"company_name": "Pulsar Data", "signal_type": "hiring", "signal_text": "Hiring Sales Director (11 days ago)", "source": "linkedin", "source_url": "", "domain": "pulsardata.com"},
        {"company_name": "Forvia Inc", "signal_type": "hiring", "signal_text": "Hiring VP of Revenue (1 day ago)", "source": "linkedin", "source_url": "", "domain": "forvia.com"},
    ]
