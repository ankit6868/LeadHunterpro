"""
Draft personalized cold emails using OpenRouter (FREE).
Primary model:  deepseek/deepseek-chat-v3-0324:free   ← best instruction following
Fallback model: meta-llama/llama-4-maverick:free       ← strong backup
Last-resort:    mistralai/mistral-small-3.1-24b-instruct:free

All models are 100% free via OpenRouter — no credit card needed.
Get your key at: https://openrouter.ai/keys
"""
import json
import os

try:
    from openai import AsyncOpenAI
    OPENAI_SDK_AVAILABLE = True
except ImportError:
    OPENAI_SDK_AVAILABLE = False

OPENROUTER_BASE = "https://openrouter.ai/api/v1"

# Best free models, in priority order
FREE_MODELS = [
    "deepseek/deepseek-chat-v3-0324:free",      # Best for structured JSON
    "meta-llama/llama-4-maverick:free",           # Strong general model
    "mistralai/mistral-small-3.1-24b-instruct:free",  # Reliable fallback
    "openrouter/optimus-alpha",                   # OpenRouter's free auto-router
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


def _get_client():
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key or not OPENAI_SDK_AVAILABLE:
        return None
    return AsyncOpenAI(
        base_url=OPENROUTER_BASE,
        api_key=api_key,
        default_headers={
            "HTTP-Referer": "https://leadhunter.pro",
            "X-Title": "LeadHunter Pro",
        },
    )


async def draft_email(lead: dict, product_ctx: dict) -> dict:
    client = _get_client()
    if not client:
        return _demo_email(lead)

    user_msg = f"""Company: {lead.get("company_name", "this company")}
Buying Signal: {lead.get("signal_type", "interest")} — {lead.get("signal_text", "")}
Decision Maker Title: {lead.get("target_title", "VP Sales")}

Our Product: {product_ctx.get("name", "our platform")}
Our Value Prop: {product_ctx.get("value_prop", "we help sales teams close more deals faster")}
Customer Proof: {product_ctx.get("case_study", "customers see 40% improvement in qualified pipeline")}"""

    # Try models in order until one works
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
            # Model didn't return clean JSON — try next
            continue
        except Exception:
            # Rate limit or model unavailable — try next
            continue

    # All models failed — use demo email
    return _demo_email(lead)


def _demo_email(lead: dict) -> dict:
    """Fallback email when no API key is set or all models fail."""
    company = lead.get("company_name", "your company")
    signal = lead.get("signal_type", "hiring")

    if signal == "funding":
        return {
            "subject": f"Congrats on the raise",
            "body": (
                f"Saw {company} just closed a new round — congrats.\n\n"
                f"Post-raise, pipeline generation usually can't keep up with new AE headcount. "
                f"We help Series A/B teams fix that — Prism Revenue doubled qualified pipeline in 60 days "
                f"using our live-signal approach.\n\n"
                f"Worth a 15-min call this week?"
            ),
        }
    elif signal == "hiring":
        return {
            "subject": f"Re: {company}'s sales hiring push",
            "body": (
                f"Noticed {company} is actively building out the sales team.\n\n"
                f"When you're scaling AEs, the biggest risk is pipeline not keeping up — "
                f"reps end up self-sourcing which kills quota attainment. "
                f"Stackform 3x'd outbound pipeline in their first quarter with us.\n\n"
                f"Open to a quick chat?"
            ),
        }
    else:
        return {
            "subject": f"After the {company} launch",
            "body": (
                f"Saw the news about {company}'s launch — great timing for the enterprise market.\n\n"
                f"New launches usually mean aggressive sales targets. "
                f"The teams that hit those targets fastest find buyers already in-market. "
                f"We surface those buyers in real time.\n\n"
                f"Worth 15 minutes?"
            ),
        }
