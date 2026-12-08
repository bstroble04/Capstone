"""Versioned DGS10 evidence records for the Capstone integration.

This adapter reuses Project 2's ALFRED parsing and quarantine logic.  It adds a
serializable, immutable-at-write snapshot so later executions do not silently
substitute revised data for the decision-date vintage.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

from src.investment.project2_signal import SERIES_ID, SERIES_NAME, SOURCE_URL, evaluate_dgs10_signal, fetch_dgs10_vintage

SOURCE = "Board of Governors of the Federal Reserve System via ALFRED / Federal Reserve Bank of St. Louis"
UNITS = "percent per annum"


@dataclass(frozen=True)
class DGS10Evidence:
    value_percent: float | None
    units: str
    observation_date: str | None
    vintage_date: str
    decision_date: str
    source: str
    source_url: str
    series_id: str
    series_name: str
    verification_status: str
    governance_threshold_percent: float
    governance_decision: str
    availability_limitations: str
    record_kind: str = "actual_retrieved_evidence"
    raw_sha256: str | None = None
    retrieved_at_utc: str | None = None

    @property
    def is_verified(self) -> bool:
        return self.verification_status == "AVAILABLE WITH DATE-LEVEL LIMITATION" and self.value_percent is not None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def evidence_from_frame(frame: Any, decision_date: date, threshold_percent: float, *, record_kind: str = "mock_test_fixture") -> DGS10Evidence:
    """Build evidence from a supplied frame; tests must label fixtures explicitly."""
    signal = evaluate_dgs10_signal(frame, decision_date, threshold_percent)
    return DGS10Evidence(
        value_percent=signal["value"], units=UNITS,
        observation_date=None if signal["observation_date"] is None else signal["observation_date"].isoformat(),
        vintage_date=signal["vintage_date"].isoformat(), decision_date=signal["decision_date"].isoformat(),
        source=SOURCE, source_url=SOURCE_URL.format(series_id=SERIES_ID, vintage_date=decision_date.isoformat()), series_id=SERIES_ID, series_name=SERIES_NAME,
        verification_status=signal["status"], governance_threshold_percent=threshold_percent,
        governance_decision=signal["decision"], availability_limitations=signal["availability"],
        record_kind=record_kind,
    )


def retrieve_dgs10_evidence(decision_date: date, threshold_percent: float) -> DGS10Evidence:
    """Retrieve one actual ALFRED vintage, preserving Project 2's failure quarantine."""
    try:
        frame = fetch_dgs10_vintage(decision_date)
        evidence = evidence_from_frame(frame, decision_date, threshold_percent, record_kind="actual_retrieved_evidence")
        raw = frame.to_csv(index=False).encode("utf-8")
        return DGS10Evidence(**{**evidence.to_dict(), "raw_sha256": hashlib.sha256(raw).hexdigest(), "retrieved_at_utc": datetime.now(timezone.utc).isoformat()})
    except Exception as error:
        # Reuse the original Project 2 no-authorize behavior through its returned fields.
        from src.investment.project2_signal import unverified_signal
        signal = unverified_signal(decision_date, threshold_percent, f"Could not verify ALFRED vintage: {error}")
        return DGS10Evidence(None, UNITS, None, signal["vintage_date"].isoformat(), signal["decision_date"].isoformat(), SOURCE, SOURCE_URL.format(series_id=SERIES_ID, vintage_date=decision_date.isoformat()), SERIES_ID, SERIES_NAME, signal["status"], threshold_percent, signal["decision"], signal["availability"], "actual_retrieval_failed")


def write_snapshot(evidence: DGS10Evidence, destination: str | Path) -> Path:
    """Write a reproducible JSON record; this never labels a mock as actual evidence."""
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(evidence.to_dict(), indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def retrieve_and_snapshot(decision_date: date, threshold_percent: float, destination: str | Path) -> DGS10Evidence:
    """Persist actual normalized vintage rows plus their selected evidence record."""
    destination = Path(destination)
    try:
        frame = fetch_dgs10_vintage(decision_date)
        evidence = evidence_from_frame(frame, decision_date, threshold_percent, record_kind="actual_retrieved_evidence")
        raw = frame.to_csv(index=False).encode("utf-8")
        evidence = DGS10Evidence(**{**evidence.to_dict(), "raw_sha256": hashlib.sha256(raw).hexdigest(), "retrieved_at_utc": datetime.now(timezone.utc).isoformat()})
        destination.mkdir(parents=True, exist_ok=True)
        frame.to_csv(destination / f"dgs10_{decision_date.isoformat()}_vintage.csv", index=False)
        write_snapshot(evidence, destination / f"dgs10_{decision_date.isoformat()}_evidence.json")
        return evidence
    except Exception:
        evidence = retrieve_dgs10_evidence(decision_date, threshold_percent)
        destination.mkdir(parents=True, exist_ok=True)
        write_snapshot(evidence, destination / f"dgs10_{decision_date.isoformat()}_evidence.json")
        return evidence
