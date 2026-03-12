"""
In-memory store for hackathon.
Swap with Supabase by replacing RunStore methods with supabase-py calls.
"""
from datetime import datetime, timezone
from threading import Lock
from typing import Optional


class RunStore:
    def __init__(self):
        self._runs: dict = {}
        self._leads: dict = {}
        self._events: dict = {}
        self._lock = Lock()

    def create_run(self, run_id: str, icp: dict):
        with self._lock:
            self._runs[run_id] = {
                "status": "running",
                "icp": icp,
                "leads": [],
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
            self._events[run_id] = []

    def run_exists(self, run_id: str) -> bool:
        return run_id in self._runs

    def get_run(self, run_id: str) -> Optional[dict]:
        return self._runs.get(run_id)

    def update_run(self, run_id: str, updates: dict):
        with self._lock:
            if run_id in self._runs:
                self._runs[run_id].update(updates)
                if "status" in updates and updates["status"] in ("completed", "failed"):
                    self._runs[run_id]["finished_at"] = datetime.now(timezone.utc).isoformat()

    def push_event(self, run_id: str, event: dict):
        with self._lock:
            if run_id in self._events:
                self._events[run_id].append(event)

    def get_events(self, run_id: str, from_index: int = 0) -> list:
        events = self._events.get(run_id, [])
        return events[from_index:]

    def store_lead(self, lead_id: str, lead: dict):
        with self._lock:
            self._leads[lead_id] = lead

    def get_lead(self, lead_id: str) -> Optional[dict]:
        return self._leads.get(lead_id)

    def update_lead_email(self, lead_id: str, email: dict):
        with self._lock:
            if lead_id in self._leads:
                self._leads[lead_id]["email_draft"] = email

    def list_runs(self) -> list[dict]:
        """Return metadata for all runs (for history view)."""
        runs = []
        for run_id, run in self._runs.items():
            runs.append({
                "run_id": run_id,
                "status": run["status"],
                "created_at": run.get("created_at", ""),
                "finished_at": run.get("finished_at", ""),
                "lead_count": len(run.get("leads", [])),
                "industry": run.get("icp", {}).get("industry", ""),
            })
        return sorted(runs, key=lambda x: x.get("created_at", ""), reverse=True)

    def get_analytics(self) -> dict:
        """Return aggregate analytics across all runs."""
        total_runs = len(self._runs)
        total_leads = len(self._leads)
        completed_runs = sum(1 for r in self._runs.values() if r["status"] == "completed")

        # Signal distribution
        signal_counts = {"hiring": 0, "funding": 0, "product_launch": 0, "expansion": 0}
        score_sum = 0
        high_score_count = 0

        for lead in self._leads.values():
            st = lead.get("signal_type", "")
            if st in signal_counts:
                signal_counts[st] += 1
            score = lead.get("score", 0)
            score_sum += score
            if score >= 75:
                high_score_count += 1

        return {
            "total_runs": total_runs,
            "completed_runs": completed_runs,
            "total_leads": total_leads,
            "high_score_leads": high_score_count,
            "avg_score": round(score_sum / total_leads, 1) if total_leads else 0,
            "signal_distribution": signal_counts,
        }
