"""Artifact writer adapter: serializes analysis results to the JSON the dashboard
reads. The only place the analysis layer touches the dashboard's file space."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

# Repo root = two levels up from this file (analysis/adapters/artifacts.py).
ROOT = Path(__file__).resolve().parents[2]
PUBLIC_DATA = ROOT / "public" / "data"


def write_artifact(name: str, results: list[dict], meta: dict) -> Path:
    """Write public/data/<name>.json wrapped with provenance metadata."""
    PUBLIC_DATA.mkdir(parents=True, exist_ok=True)
    envelope = {
        "meta": {**meta, "pulled_at": datetime.now(timezone.utc).isoformat(timespec="seconds")},
        "results": results,
    }
    out = PUBLIC_DATA / f"{name}.json"
    out.write_text(json.dumps(envelope, indent=2), encoding="utf-8")
    return out
