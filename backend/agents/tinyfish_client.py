"""
Shared TinyFish REST client for all agents.

Uses the actual TinyFish API at https://agent.tinyfish.ai/v1/automation/run-sse
with SSE streaming instead of a non-existent Python SDK.
"""
import json
import os
from typing import Callable, Optional

import httpx

TINYFISH_URL = "https://agent.tinyfish.ai/v1/automation/run-sse"
DEFAULT_TIMEOUT = 180  # seconds


async def run_tinyfish_agent(
    url: str,
    goal: str,
    *,
    browser_profile: str = "lite",
    proxy_country: Optional[str] = None,
    timeout: int = DEFAULT_TIMEOUT,
    push_event: Optional[Callable] = None,
    source_label: str = "agent",
) -> dict:
    """
    Call the TinyFish Web Agent API and return parsed JSON results.

    Args:
        url: Target website to automate
        goal: Natural language task description (should request JSON output)
        browser_profile: "lite" or "stealth"
        proxy_country: Optional country code (US, GB, etc.)
        timeout: Max seconds to wait
        push_event: Callback for streaming status updates
        source_label: Label for event source identification

    Returns:
        Parsed dict from TinyFish resultJson, or empty dict on failure.
    """
    api_key = os.getenv("TINYFISH_API_KEY")
    if not api_key:
        return {}

    payload: dict = {
        "url": url,
        "goal": goal,
        "browser_profile": browser_profile,
    }
    if proxy_country:
        payload["proxy_config"] = {"enabled": True, "country_code": proxy_country}

    headers = {
        "X-API-Key": api_key,
        "Content-Type": "application/json",
    }

    result_data: dict = {}

    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(timeout)) as client:
            async with client.stream(
                "POST", TINYFISH_URL, json=payload, headers=headers
            ) as response:
                if response.status_code != 200:
                    error_text = ""
                    async for chunk in response.aiter_text():
                        error_text += chunk
                    if push_event:
                        push_event(
                            "agent_error",
                            f"{source_label}: API error {response.status_code} - {error_text[:100]}",
                            {"source": source_label},
                        )
                    return {}

                buffer = ""
                async for chunk in response.aiter_text():
                    buffer += chunk
                    while "\n" in buffer:
                        line, buffer = buffer.split("\n", 1)
                        line = line.strip()
                        if not line or not line.startswith("data: "):
                            continue

                        try:
                            event = json.loads(line[6:])
                        except json.JSONDecodeError:
                            continue

                        event_type = event.get("type", "")

                        if event_type == "PROGRESS":
                            purpose = event.get("purpose", "")
                            if push_event and purpose:
                                push_event(
                                    "status",
                                    f"{source_label}: {purpose}",
                                    {"source": source_label},
                                )

                        elif event_type == "COMPLETE":
                            status = event.get("status", "")
                            if status == "COMPLETED":
                                raw_json = event.get("resultJson")
                                if raw_json:
                                    if isinstance(raw_json, str):
                                        try:
                                            result_data = json.loads(raw_json)
                                        except json.JSONDecodeError:
                                            result_data = {"raw": raw_json}
                                    elif isinstance(raw_json, dict):
                                        result_data = raw_json
                                    elif isinstance(raw_json, list):
                                        result_data = {"results": raw_json}
                            else:
                                error_msg = event.get("error", "Unknown failure")
                                if push_event:
                                    push_event(
                                        "agent_error",
                                        f"{source_label}: Agent failed - {str(error_msg)[:80]}",
                                        {"source": source_label},
                                    )

                        elif event_type == "STREAMING_URL":
                            streaming_url = event.get("streamingUrl", "")
                            if push_event and streaming_url:
                                push_event(
                                    "status",
                                    f"{source_label}: Browser session active",
                                    {"source": source_label, "streaming_url": streaming_url},
                                )

    except httpx.TimeoutException:
        if push_event:
            push_event(
                "agent_error",
                f"{source_label}: Timed out after {timeout}s",
                {"source": source_label},
            )
    except Exception as e:
        if push_event:
            push_event(
                "agent_error",
                f"{source_label}: {str(e)[:100]}",
                {"source": source_label},
            )

    return result_data
