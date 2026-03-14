from __future__ import annotations

import os
from decimal import Decimal
from typing import Any

import boto3

from ..models import ResumeProfile, RunLogEvent, RunRecord, RunStatus


class DynamoDbStore:
    def __init__(
        self,
        *,
        profiles_table_name: str,
        runs_table_name: str,
        region_name: str | None = None,
        endpoint_url: str | None = None,
    ) -> None:
        session = boto3.session.Session(region_name=region_name or None)
        dynamodb = session.resource("dynamodb", endpoint_url=endpoint_url or None)
        self._profiles_table = dynamodb.Table(profiles_table_name)
        self._runs_table = dynamodb.Table(runs_table_name)

    def create_profile(self, profile: ResumeProfile) -> str:
        profile_id = os.urandom(6).hex()
        item = {
            "profile_id": profile_id,
            "profile": _to_dynamo_value(profile.model_dump()),
        }
        self._profiles_table.put_item(Item=item)
        return profile_id

    def get_profile(self, profile_id: str) -> ResumeProfile | None:
        out = self._profiles_table.get_item(Key={"profile_id": profile_id})
        item = out.get("Item")
        if not item:
            return None
        return ResumeProfile.model_validate(_from_dynamo_value(item["profile"]))

    def create_run(self, profile_id: str, job_url: str, mode: str) -> RunRecord:
        now = _now()
        run = RunRecord(
            run_id=os.urandom(6).hex(),
            profile_id=profile_id,
            job_url=job_url,
            created_at=now,
            updated_at=now,
            status=RunStatus.queued,
            mode=mode,  # type: ignore[arg-type]
        )
        item = {
            "run_id": run.run_id,
            "run": _to_dynamo_value(run.model_dump()),
        }
        self._runs_table.put_item(Item=item)
        return run

    def get_run(self, run_id: str) -> RunRecord | None:
        out = self._runs_table.get_item(Key={"run_id": run_id})
        item = out.get("Item")
        if not item:
            return None
        return _run_from_item(item)

    def update_run_status(
        self,
        run_id: str,
        status: RunStatus,
        *,
        result: dict | None = None,
        error: str | None = None,
    ) -> None:
        run = self.get_run(run_id)
        if not run:
            return

        run.status = status
        run.updated_at = _now()
        if result is not None:
            run.result = result
        if error is not None:
            run.error = error

        self._runs_table.put_item(
            Item={"run_id": run_id, "run": _to_dynamo_value(run.model_dump())}
        )

    def append_run_log(
        self,
        run_id: str,
        message: str,
        *,
        level: str = "info",
        data: dict | None = None,
    ) -> None:
        run = self.get_run(run_id)
        if not run:
            return

        run.logs.append(
            RunLogEvent(ts=_now(), level=level, message=message, data=data)
        )
        run.updated_at = _now()
        self._runs_table.put_item(
            Item={"run_id": run_id, "run": _to_dynamo_value(run.model_dump())}
        )


def _run_from_item(item: dict[str, Any]) -> RunRecord:
    return RunRecord.model_validate(_from_dynamo_value(item["run"]))


def _now() -> float:
    import time

    return time.time()


def _to_dynamo_value(value: Any) -> Any:
    if isinstance(value, float):
        return Decimal(str(value))
    if isinstance(value, dict):
        return {k: _to_dynamo_value(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_to_dynamo_value(v) for v in value]
    return value


def _from_dynamo_value(value: Any) -> Any:
    if isinstance(value, Decimal):
        if value % 1 == 0:
            return int(value)
        return float(value)
    if isinstance(value, dict):
        return {k: _from_dynamo_value(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_from_dynamo_value(v) for v in value]
    return value
