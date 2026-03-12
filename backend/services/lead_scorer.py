"""Score and rank leads by buying signal strength."""


SIGNAL_WEIGHTS = {
    "funding": 35,
    "hiring": 30,
    "product_launch": 25,
    "expansion": 28,
    "new_product": 22,
}

RECENCY_KEYWORDS = {
    "today": 20, "hours ago": 20, "1 day": 18, "2 days": 16,
    "3 days": 15, "4 days": 14, "5 days": 13, "1 week": 12,
    "7 days": 12, "8 days": 11, "9 days": 10, "10 days": 9,
    "11 days": 8, "12 days": 7, "13 days": 6, "14 days": 5,
    "2 weeks": 5, "month": 3, "recently": 8,
}


def score_leads(leads: list[dict]) -> list[dict]:
    for lead in leads:
        score = _calculate_score(lead)
        lead["score"] = min(score, 99)

    return sorted(leads, key=lambda x: x["score"], reverse=True)


def _calculate_score(lead: dict) -> int:
    score = 0

    # Base signal score
    signal_type = lead.get("signal_type", "")
    score += SIGNAL_WEIGHTS.get(signal_type, 15)

    # Multi-signal bonus (check highest threshold first)
    signal_count = lead.get("signal_count", 1)
    if signal_count >= 4:
        score += 35
    elif signal_count >= 3:
        score += 30
    elif signal_count >= 2:
        score += 20

    # Recency bonus
    signal_text = (lead.get("signal_text", "") + " " + lead.get("posted_date", "")).lower()
    for keyword, bonus in RECENCY_KEYWORDS.items():
        if keyword in signal_text:
            score += bonus
            break

    # Funding amount bonus
    if lead.get("signal_type") == "funding":
        text = lead.get("signal_text", "").lower()
        if "series c" in text or "series d" in text:
            score += 12
        elif "series b" in text:
            score += 10
        elif "series a" in text:
            score += 8
        elif "seed" in text:
            score += 5

    # Has domain (verified) bonus
    if lead.get("domain"):
        score += 5

    # Enrichment bonus (company data verified)
    if lead.get("enrichment"):
        score += 5
        enrichment = lead["enrichment"]
        if enrichment.get("company_description"):
            score += 3

    return score
