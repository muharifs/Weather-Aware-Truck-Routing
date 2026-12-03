"""Route summary and ranking. Pure logic: no network access."""
from .risk import SCORES


def summarize(entries: list[dict]) -> dict:
    """Summary of one route from its checkpoint entries.

    Each entry is {'segment_mi': float, 'level': str, 'score': int}, where segment_mi is the length
    of the segment ending at that checkpoint (see services/checkpoints.py).
    """
    severe = sum((e['segment_mi'] for e in entries if e['level'] == 'SEVERE'), 0.0)
    high = sum((e['segment_mi'] for e in entries if e['level'] == 'HIGH'), 0.0)
    scores = [e['score'] for e in entries]
    max_level = max((e['level'] for e in entries), key=SCORES.__getitem__)
    return {
        'severe_miles': round(severe, 1),
        'high_miles': round(high, 1),
        'avg_risk_score': round(sum(scores) / len(scores), 1),
        'max_risk_level': max_level,
        'has_no_travel': any(e['level'] == 'NO_TRAVEL' for e in entries),
    }


def _sort_key(route: dict):
    s = route['summary']
    return (s['has_no_travel'], s['severe_miles'], s['high_miles'], s['avg_risk_score'], route['duration_min'])


def _reason(route: dict) -> str:
    s = route['summary']
    return (
        f"Severe {s['severe_miles']:g} mi, High {s['high_miles']:g} mi, "
        f"rata-rata risiko {s['avg_risk_score']:g}, {route['duration_min']} menit"
    )


def rank(routes: list[dict]) -> tuple[list[dict], str, str]:
    """Return (routes sorted best first, recommended route id, recommendation reason)."""
    ordered = sorted(routes, key=_sort_key)
    return ordered, ordered[0]['id'], _reason(ordered[0])
