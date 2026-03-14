from __future__ import annotations

from typing import Protocol

from ..models import ResumeProfile, RunRecord, RunStatus


class StoreBackend(Protocol):
    def create_profile(self, profile: ResumeProfile) -> str: ...

    def get_profile(self, profile_id: str) -> ResumeProfile | None: ...

    def create_run(self, profile_id: str, job_url: str, mode: str) -> RunRecord: ...

    def get_run(self, run_id: str) -> RunRecord | None: ...

    def update_run_status(
        self,
        run_id: str,
        status: RunStatus,
        *,
        result: dict | None = None,
        error: str | None = None,
    ) -> None: ...

    def append_run_log(
        self,
        run_id: str,
        message: str,
        *,
        level: str = "info",
        data: dict | None = None,
    ) -> None: ...
