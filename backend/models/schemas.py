from pydantic import BaseModel
from typing import Optional, List


class ICPConfig(BaseModel):
    # Target company profile
    industry: str = "SaaS"
    company_size: str = "50-500"
    geography: str = "United States"
    target_titles: List[str] = ["VP Sales", "Head of Sales", "Sales Director"]

    # Signal preferences (expanded with new sources)
    signals: List[str] = ["hiring", "funding", "product_launch"]

    # Your product (for email drafting)
    product_name: str = ""
    value_prop: str = ""
    case_study: str = ""

    # Advanced options
    enrich: bool = True  # Enable company website enrichment


class EmailRequest(BaseModel):
    product_context: dict


class RunResponse(BaseModel):
    run_id: str
    status: str
    leads: List[dict] = []


class WebhookConfig(BaseModel):
    url: str
    event: str = "run_completed"  # run_completed, lead_found, high_score_lead
    min_score: int = 0
