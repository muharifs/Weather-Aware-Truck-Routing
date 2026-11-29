"""Route summary and ranking. Pure logic: no network access."""
from .risk import SCORES


def summarize(checkpoints: list[dict]) -> dict:
    """Summary of one route from its checkpoints ({'mile', 'risk': {'level', 'score'}})."""
    severe = high = 0.0
    previous_mile = 0.0
    for cp in checkpoints:
        segment = cp['mile'] - previous_mile
        previous_mile = cp['mile']
        if cp['risk']['level'] == 'SEVERE':
            severe += segment
        elif cp['risk']['level'] == 'HIGH':
            high += segment
    scores = [cp['risk']['score'] for cp in checkpoints]
    max_level = max((cp['risk']['level'] for cp in checkpoints), key=SCORES.__getitem__)
    return {
        'severe_miles': round(severe, 1),
        'high_miles': round(high, 1),
        'avg_risk_score': round(sum(scores) / len(scores), 1),
        'max_risk_level': max_level,
        'has_no_travel': any(cp['risk']['level'] == 'NO_TRAVEL' for cp in checkpoints),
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
