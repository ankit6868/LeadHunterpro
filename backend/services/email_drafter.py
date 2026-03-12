"""
Draft personalized cold emails using OpenRouter (FREE).
Primary model:  deepseek/deepseek-chat-v3-0324:free
Fallback model: meta-llama/llama-4-maverick:free
Last-resort:    mistralai/mistral-small-3.1-24b-instruct:free

All models are 100% free via OpenRouter.
"""
import json
import os

try:
    from openai import AsyncOpenAI
    OPENAI_SDK_AVAILABLE = True
except ImportError:
    OPENAI_SDK_AVAILABLE = False

OPENROUTER_BASE = "https://openrouter.ai/api/v1"

FREE_MODELS = [
    "deepseek/deepseek-chat-v3-0324:free",
    "meta-llama/llama-4-maverick:free",
    "mistralai/mistral-small-3.1-24b-instruct:free",
    "openrouter/optimus-alpha",
]

SYSTEM_PROMPT = """You write cold outreach emails for B2B sales teams.

Rules:
- Max 130 words total
- Subject: 6 words or fewer, no clickbait, no question marks
- First sentence: reference the SPECIFIC buying signal (company just raised / just hired / just launched)
- 2-3 sentences: connect their current moment to a pain, then your value prop with a real result
- Final line: soft CTA like "Worth a 15-min call?" or "Open to a quick chat?"
- Never say "I hope this finds you well", "synergy", "leverage", or "touch base"
- Sound like a senior AE who did their homework, not a bot
- Return ONLY valid JSON — no markdown, no preamble, no explanation
- JSON format: {"subject": "string", "body": "string"}"""

_client: "AsyncOpenAI | None" = None


def _get_client() -> "AsyncOpenAI | None":
    global _client
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key or not OPENAI_SDK_AVAILABLE:
        return None
    if _client is None:
        _client = AsyncOpenAI(
            base_url=OPENROUTER_BASE,
            api_key=api_key,
            default_headers={
                "HTTP-Referer": "https://leadhunter.pro",
                "X-Title": "LeadHunter Pro",
            },
        )
    return _client


async def draft_email(lead: dict, product_ctx: dict) -> dict:
    client = _get_client()
    if not client:
        return _demo_email(lead)

    # Build enriched context if available
    enrichment = lead.get("enrichment", {})
    company_context = ""
    if enrichment:
        if enrichment.get("company_description"):
            company_context += f"\nCompany Context: {enrichment['company_description']}"
        if enrichment.get("target_market"):
            company_context += f"\nTheir Market: {enrichment['target_market']}"

    user_msg = f"""Company: {lead.get("company_name", "this company")}
Buying Signal: {lead.get("signal_type", "interest")} — {lead.get("signal_text", "")}
Decision Maker Title: {lead.get("target_title", "VP Sales")}
{company_context}
Our Product: {product_ctx.get("name", "our platform")}
Our Value Prop: {product_ctx.get("value_prop", "we help sales teams close more deals faster")}
Customer Proof: {product_ctx.get("case_study", "customers see 40% improvement in qualified pipeline")}"""

    for model in FREE_MODELS:
        try:
            response = await client.chat.completions.create(
                model=model,
                max_tokens=350,
                temperature=0.7,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_msg},
                ],
            )
            text = response.choices[0].message.content.strip()

            # Strip markdown code fences if present
            if "```" in text:
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
                text = text.strip()

            result = json.loads(text)
            if "subject" in result and "body" in result:
                return result

        except json.JSONDecodeError:
            continue
        except Exception:
            continue

    return _demo_email(lead)


def _demo_email(lead: dict) -> dict:
    company = lead.get("company_name", "your company")
    signal = lead.get("signal_type", "hiring")

    if signal == "funding":
        return {
            "subject": "Congrats on the raise",
            "body": (
                f"Saw {company} just closed a new round — congrats.\n\n"
                "Post-raise, pipeline generation usually can't keep up with new AE headcount. "
                "We help Series A/B teams fix that — Prism Revenue doubled qualified pipeline in 60 days "
                "using our live-signal approach.\n\n"
                "Worth a 15-min call this week?"
            ),
        }
    elif signal == "hiring":
        return {
            "subject": f"Re: {company}'s sales hiring push",
            "body": (
                f"Noticed {company} is actively building out the sales team.\n\n"
                "When you're scaling AEs, the biggest risk is pipeline not keeping up — "
                "reps end up self-sourcing which kills quota attainment. "
                "Stackform 3x'd outbound pipeline in their first quarter with us.\n\n"
                "Open to a quick chat?"
            ),
        }
    elif signal == "expansion":
        return {
            "subject": f"{company}'s expansion timing",
            "body": (
                f"Noticed {company} is expanding — exciting time.\n\n"
                "New markets usually mean aggressive revenue targets. "
                "The teams that hit those targets fastest find buyers already in-market. "
                "We surface those buyers in real time — Relay Commerce hit 120% of quota in Q1.\n\n"
                "Worth 15 minutes?"
            ),
        }
    else:
        return {
            "subject": f"After the {company} launch",
            "body": (
                f"Saw the news about {company}'s launch — great timing for the enterprise market.\n\n"
                "New launches usually mean aggressive sales targets. "
                "The teams that hit those targets fastest find buyers already in-market. "
                "We surface those buyers in real time.\n\n"
                "Worth 15 minutes?"
            ),
        }
