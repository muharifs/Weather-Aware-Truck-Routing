"""Pure unit tests for summary and ranking: hand-made data, no mocks, no network."""
import pytest

from routing.services import recommend, risk

from .imports import assert_no_network_imports


def entry(segment_mi, level):
    return {'segment_mi': segment_mi, 'level': level, 'score': risk.SCORES[level]}


def route(route_id, severe=0.0, high=0.0, avg=0.0, minutes=600, no_travel=False):
    return {
        'id': route_id,
        'duration_min': minutes,
        'summary': {'severe_miles': severe, 'high_miles': high, 'avg_risk_score': avg, 'has_no_travel': no_travel},
    }


def test_summary_sums_segment_lengths_per_level():
    summary = recommend.summarize([entry(25, 'SEVERE'), entry(25, 'HIGH'), entry(25, 'LOW'), entry(5.4, 'SEVERE')])
    assert summary == {
        'severe_miles': 30.4,  # 25 + 5.4
        'high_miles': 25.0,
        'avg_risk_score': 2.0,  # (3 + 2 + 0 + 3) / 4
        'max_risk_level': 'SEVERE',
        'has_no_travel': False,
    }


def test_summary_flags_no_travel_and_does_not_count_it_as_severe_miles():
    summary = recommend.summarize([entry(25, 'NO_TRAVEL'), entry(25, 'MODERATE')])
    assert summary['has_no_travel'] is True
    assert summary['max_risk_level'] == 'NO_TRAVEL'
    assert summary['severe_miles'] == 0


def test_miles_stay_floats_even_when_no_segment_matches():
    summary = recommend.summarize([entry(25, 'LOW')])
    assert summary['severe_miles'] == 0 and isinstance(summary['severe_miles'], float)
    assert summary['high_miles'] == 0 and isinstance(summary['high_miles'], float)


@pytest.mark.parametrize('better, worse', [
    (dict(severe=0, high=90, avg=3, minutes=900), dict(severe=1, high=0, avg=0, minutes=100)),
    (dict(high=10, avg=3, minutes=900), dict(high=11, avg=0, minutes=100)),
    (dict(avg=0.5, minutes=900), dict(avg=0.6, minutes=100)),
    (dict(minutes=600), dict(minutes=601)),
])
def test_ranking_order_severe_then_high_then_average_then_duration(better, worse):
    ordered, recommended_id, _ = recommend.rank([route('route_1', **worse), route('route_2', **better)])
    assert recommended_id == 'route_2'
    assert [r['id'] for r in ordered] == ['route_2', 'route_1']


def test_no_travel_route_ranks_last_even_if_otherwise_better():
    ordered, recommended_id, _ = recommend.rank([
        route('route_1', minutes=100, no_travel=True),
        route('route_2', severe=500, high=100, avg=3, minutes=900),
    ])
    assert recommended_id == 'route_2'
    assert ordered[-1]['id'] == 'route_1'


def test_when_every_route_has_no_travel_the_usual_order_applies():
    _, recommended_id, _ = recommend.rank([
        route('route_1', minutes=700, no_travel=True), route('route_2', minutes=600, no_travel=True),
    ])
    assert recommended_id == 'route_2'


@pytest.mark.parametrize('kwargs, expected', [
    (dict(severe=0.0, high=25.0, avg=1.2, minutes=742), 'Severe 0 mi, High 25 mi, rata-rata risiko 1.2, 742 menit'),
    (dict(severe=12.5, high=0.0, avg=2.0, minutes=60), 'Severe 12.5 mi, High 0 mi, rata-rata risiko 2, 60 menit'),
])
def test_recommendation_reason_format(kwargs, expected):
    assert recommend.rank([route('route_1', **kwargs)])[2] == expected


def test_ranking_does_not_reorder_the_input_list():
    routes = [route('route_1', minutes=900), route('route_2', minutes=100)]
    recommend.rank(routes)
    assert [r['id'] for r in routes] == ['route_1', 'route_2']


def test_recommend_module_does_not_touch_the_network():
    assert_no_network_imports('services/recommend.py')
