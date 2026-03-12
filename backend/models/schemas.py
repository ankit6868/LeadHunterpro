from pydantic import BaseModel
from typing import Optional, List


class ICPConfig(BaseModel):
    # Target company profile
    industry: str = "SaaS"
    company_size: str = "50-500"
    geography: str = "United States"
    target_titles: List[str] = ["VP Sales", "Head of Sales", "Sales Director"]
    
    # Signal preferences
    signals: List[str] = ["hiring", "funding", "product_launch"]
    
    # Your product (for email drafting)
    product_name: str = ""
    value_prop: str = ""
    case_study: str = ""


class EmailRequest(BaseModel):
    product_context: dict


class RunResponse(BaseModel):
    run_id: str
    status: str
    leads: List[dict] = []
