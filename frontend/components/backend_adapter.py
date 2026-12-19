from collections.abc import Mapping
from typing import Any


def get_analysis_result(state: Mapping[str, Any], incident_id: str | None = None) -> dict | None:
    """Frontend integration seam: read a backend-provided analysis payload from session state."""
    payload = state.get("backend_analysis")
    if isinstance(payload, dict):
        if incident_id is None or payload.get("incident_id") in (None, incident_id):
            return payload
    return None


def get_similar_incidents(state: Mapping[str, Any]) -> list[dict] | None:
    """Frontend integration seam: read similar-incident results supplied by a backend adapter."""
    payload = state.get("backend_similar_incidents")
    return payload if isinstance(payload, list) else None


def get_recommendations(state: Mapping[str, Any]) -> dict | None:
    """Frontend integration seam: read troubleshooting content supplied by a backend adapter."""
    payload = state.get("backend_recommendations")
    return payload if isinstance(payload, dict) else None
