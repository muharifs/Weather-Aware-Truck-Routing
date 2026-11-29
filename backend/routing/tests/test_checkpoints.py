from datetime import datetime, timedelta, timezone

import polyline
import pytest

from routing.services import checkpoints

from .imports import assert_no_network_imports


def meridian(degrees):
    """Points along a meridian, one per degree of latitude (about 69.1 miles each)."""
    return [(float(i), 0.0) for i in range(degrees + 1)]


def test_checkpoints_start_at_the_interval_and_end_at_the_destination():
    points = meridian(2)
    total = checkpoints._cumulative_miles(points)[-1]
    cps = checkpoints.place_checkpoints(points, total, 50)
    assert [c.index for c in cps] == [1, 2, 3]
    assert [c.mile for c in cps[:2]] == [50, 100]
    assert cps[-1].mile == pytest.approx(total)
    assert (cps[-1].lat, cps[-1].lng) == (2.0, 0.0)
    assert cps[0].lat == pytest.approx(50 / total * 2, rel=1e-6)


def test_checkpoint_near_the_destination_is_merged_into_it():
    cps = checkpoints.place_checkpoints(meridian(1), 50.0, 25)
    assert [c.mile for c in cps] == [25, 50.0]
    cps = checkpoints.place_checkpoints(meridian(1), 50.01, 25)
    assert [c.mile for c in cps] == [25, 50.01]


def test_short_route_has_only_the_destination_checkpoint():
    cps = checkpoints.place_checkpoints(meridian(1), 12.0, 25)
    assert [(c.index, c.mile) for c in cps] == [(1, 12.0)]


# --- ETA -----------------------------------------------------------------------------

def test_eta_is_proportional_to_distance_in_utc_and_rounded_to_the_minute():
    encoded = polyline.encode(meridian(2), precision=5)
    departure = datetime(2026, 11, 20, 8, 0, 20, tzinfo=timezone(timedelta(hours=-6)))
    cps = checkpoints.build_checkpoints(encoded, 100.0, 7200, departure, 25)
    assert [c.mile for c in cps] == [25, 50, 75, 100.0]
    # 08:00:20-06:00 is 14:00:20 UTC; each 25 miles takes 30 minutes; seconds round to the nearest minute.
    start = datetime(2026, 11, 20, 14, 0, tzinfo=timezone.utc)
    assert [c.eta for c in cps] == [start + timedelta(minutes=m) for m in (30, 60, 90, 120)]


@pytest.mark.parametrize('points, miles', [([(1.0, 1.0)], 10.0), ([(1.0, 1.0), (2.0, 1.0)], 0)])
def test_degenerate_routes_are_rejected(points, miles):
    with pytest.raises(checkpoints.DegenerateRoute):
        checkpoints.place_checkpoints(points, miles, 25)


def test_checkpoints_module_does_not_touch_the_network():
    assert_no_network_imports('services/checkpoints.py')
