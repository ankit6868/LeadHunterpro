"""
In-memory store for hackathon.
Swap with Supabase by replacing RunStore methods with supabase-py calls.
"""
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
            self._runs[run_id] = {"status": "running", "icp": icp, "leads": []}
            self._events[run_id] = []

    def run_exists(self, run_id: str) -> bool:
        return run_id in self._runs

    def get_run(self, run_id: str) -> Optional[dict]:
        return self._runs.get(run_id)

    def update_run(self, run_id: str, updates: dict):
        with self._lock:
            if run_id in self._runs:
                self._runs[run_id].update(updates)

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
