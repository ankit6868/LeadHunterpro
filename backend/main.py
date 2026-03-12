import asyncio
import json
import os
import uuid
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from models.schemas import ICPConfig, RunResponse, EmailRequest
from services.scanner import run_full_scan
from services.email_drafter import draft_email
from services.lead_scorer import score_leads
from db.store import RunStore

load_dotenv()

store = RunStore()


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("LeadHunter Pro API started")
    yield


app = FastAPI(title="LeadHunter Pro API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"service": "LeadHunter Pro", "status": "running", "docs": "/docs"}


@app.post("/api/runs")
async def create_run(icp: ICPConfig):
    run_id = str(uuid.uuid4())
    store.create_run(run_id, icp.model_dump())
    asyncio.create_task(_execute_run(run_id, icp))
    return {"run_id": run_id, "status": "running"}


@app.get("/api/runs/{run_id}/stream")
async def stream_run(run_id: str):
    if not store.run_exists(run_id):
        raise HTTPException(status_code=404, detail="Run not found")

    async def event_generator():
        last_index = 0
        while True:
            events = store.get_events(run_id, last_index)
            for event in events:
                yield f"data: {json.dumps(event)}\n\n"
                last_index += 1
            run = store.get_run(run_id)
            if run and run["status"] in ("completed", "failed"):
                break
            await asyncio.sleep(0.5)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.get("/api/runs/{run_id}")
async def get_run(run_id: str):
    run = store.get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return {"run_id": run_id, "status": run["status"], "leads": run.get("leads", [])}


@app.post("/api/leads/{lead_id}/regenerate-email")
async def regenerate_email(lead_id: str, req: EmailRequest):
    lead = store.get_lead(lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    email = await draft_email(lead, req.product_context)
    store.update_lead_email(lead_id, email)
    return {"lead_id": lead_id, "email": email}


@app.get("/api/runs/{run_id}/export")
async def export_leads(run_id: str):
    run = store.get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    leads = run.get("leads", [])
    lines = ["Company,Signal Type,Score,Email Subject,Domain"]
    for lead in leads:
        email = lead.get("email_draft", {})
        lines.append(f'"{lead.get("company_name","")}", "{lead.get("signal_type","")}", {lead.get("score",0)}, "{email.get("subject","")}", "{lead.get("domain","")}"')
    return StreamingResponse(
        iter(["\n".join(lines)]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=leads_{run_id[:8]}.csv"},
    )


async def _execute_run(run_id: str, icp: ICPConfig):
    def push(event_type: str, message: str, data: dict = None):
        store.push_event(run_id, {"type": event_type, "message": message, **(data or {})})

    try:
        push("status", "Scanning LinkedIn for hiring signals...", {"source": "linkedin"})
        all_leads = await run_full_scan(icp, push_event=push)

        if not all_leads:
            push("warning", "No leads found. Try broadening your ICP filters.")
            store.update_run(run_id, {"status": "completed", "leads": []})
            return

        push("status", f"Found {len(all_leads)} companies. Scoring...", {"source": "system"})
        scored = score_leads(all_leads)

        push("status", f"Drafting emails for top {min(len(scored), 15)} leads...", {"source": "claude"})
        icp_dict = icp.model_dump()
        product_ctx = {
            "name": icp_dict.get("product_name", "our product"),
            "value_prop": icp_dict.get("value_prop", ""),
            "case_study": icp_dict.get("case_study", ""),
        }

        email_tasks = [draft_email(lead, product_ctx) for lead in scored[:15]]
        emails = await asyncio.gather(*email_tasks, return_exceptions=True)

        for i, lead in enumerate(scored[:15]):
            if i < len(emails) and not isinstance(emails[i], Exception):
                lead["email_draft"] = emails[i]
            else:
                lead["email_draft"] = {"subject": "Quick question", "body": "Hi, I came across your company and wanted to connect."}
            lead_id = str(uuid.uuid4())
            lead["lead_id"] = lead_id
            store.store_lead(lead_id, lead)

        store.update_run(run_id, {"status": "completed", "leads": scored[:15]})
        push("complete", f"Done! {min(len(scored), 15)} leads with personalized emails.", {"lead_count": min(len(scored), 15)})

    except Exception as e:
        push("error", f"Scan failed: {str(e)}")
        store.update_run(run_id, {"status": "failed", "error": str(e)})
