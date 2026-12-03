"""Checkpoints along a route polyline: positions every interval, ETA, and segment length.

Pure logic: no network access.
"""
from bisect import bisect_left
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone

import polyline
from geopy.distance import great_circle

MIN_TAIL_MI = 0.05  # a checkpoint closer than this to the destination is merged into it


class DegenerateRoute(ValueError):
    """The route geometry is too short to place checkpoints on."""


@dataclass(frozen=True)
class CheckpointPoint:
    index: int
    mile: float  # distance from the origin
    segment_mi: float  # distance from the previous checkpoint (from the origin for the first one)
    lat: float
    lng: float
    eta: datetime | None = None  # UTC, rounded to the minute


def decode(encoded: str) -> list[tuple[float, float]]:
    """Decode a precision-5 polyline into [(lat, lng), ...]."""
    return polyline.decode(encoded, precision=5)


def _cumulative_miles(points):
    total = 0.0
    cumulative = [0.0]
    for a, b in zip(points, points[1:]):
        total += great_circle(a, b).miles
        cumulative.append(total)
    return cumulative


def place_checkpoints(points, total_miles: float, interval_mi: int) -> list[CheckpointPoint]:
    """Checkpoints every interval_mi miles (first at mile=interval); the last one is the destination.

    Each checkpoint carries segment_mi, the length from the previous checkpoint (from the origin for the first).

    Distances along the line are scaled so the end of the line equals the provider's total_miles.
    """
    if len(points) < 2 or total_miles <= 0:
        raise DegenerateRoute('route geometry needs at least two points and a positive length')
    cumulative = _cumulative_miles(points)
    line_total = cumulative[-1]

    targets = []
    k = 1
    while interval_mi * k < total_miles - MIN_TAIL_MI:
        targets.append(interval_mi * k)
        k += 1

    checkpoints = []
    previous_mile = 0.0
    for target in targets:
        d = target * line_total / total_miles
        i = bisect_left(cumulative, d)
        i = min(max(i, 1), len(points) - 1)
        span = cumulative[i] - cumulative[i - 1]
        frac = (d - cumulative[i - 1]) / span if span > 0 else 0.0
        lat = points[i - 1][0] + (points[i][0] - points[i - 1][0]) * frac
        lng = points[i - 1][1] + (points[i][1] - points[i - 1][1]) * frac
        checkpoints.append(CheckpointPoint(
            index=len(checkpoints) + 1, mile=float(target), segment_mi=target - previous_mile, lat=lat, lng=lng,
        ))
        previous_mile = float(target)

    last = points[-1]
    checkpoints.append(CheckpointPoint(
        index=len(checkpoints) + 1, mile=total_miles, segment_mi=total_miles - previous_mile,
        lat=last[0], lng=last[1],
    ))
    return checkpoints


def _round_to_minute(moment: datetime) -> datetime:
    return datetime.fromtimestamp(round(moment.timestamp() / 60) * 60, tz=timezone.utc)


def build_checkpoints(geometry: str, distance_mi: float, duration_s: float, departure: datetime,
                      interval_mi: int) -> list[CheckpointPoint]:
    """Checkpoints of one route with ETA and segment length; time is distributed proportionally to distance."""
    start = departure.astimezone(timezone.utc)
    return [
        replace(cp, eta=_round_to_minute(start + timedelta(seconds=duration_s * cp.mile / distance_mi)))
        for cp in place_checkpoints(decode(geometry), distance_mi, interval_mi)
    ]
