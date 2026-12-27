"""Validation tests for telemetry batch idempotency keys.

Regression coverage for the automated code review merged in PR #3:
blank or whitespace-only event_id values must be rejected, because a
whitespace string is truthy in Python and would otherwise slip through
as a supposedly stable idempotency key.
"""

import pytest
from pydantic import ValidationError

from app.schemas import TelemetryBatchIn


def _record(event_id):
    return {
        "sensor_code": "LEVEL-001",
        "observed_at": "2026-12-22T10:00:00Z",
        "value": 12.4,
        "unit": "m",
        "event_id": event_id,
    }


@pytest.mark.parametrize("event_id", [None, "", "   ", "\t \n"])
def test_batch_rejects_missing_or_blank_event_id(event_id):
    with pytest.raises(ValidationError):
        TelemetryBatchIn(records=[_record(event_id)])


def test_batch_accepts_stable_event_id():
    batch = TelemetryBatchIn(records=[_record("operator-000001")])
    assert batch.records[0].event_id == "operator-000001"
