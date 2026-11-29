import pytest

from routing.services import risk

from .imports import assert_no_network_imports


@pytest.mark.parametrize('wind, level', [
    (0, 'LOW'), (19.9, 'LOW'), (20, 'MODERATE'), (34.9, 'MODERATE'),
    (35, 'HIGH'), (44.9, 'HIGH'), (45, 'SEVERE'), (59.9, 'SEVERE'), (60, 'NO_TRAVEL'),
])
def test_wind_levels(wind, level):
    assert risk.evaluate(wind, 0, 0, load_weight_lb=1000).level == level


@pytest.mark.parametrize('rain, level', [(0.09, 'LOW'), (0.10, 'MODERATE'), (0.30, 'HIGH'), (0.50, 'SEVERE'), (3, 'SEVERE')])
def test_rain_levels(rain, level):
    assert risk.evaluate(0, rain, 0, 1000).level == level


@pytest.mark.parametrize('snow, level', [
    (0, 'LOW'), (0.1, 'MODERATE'), (0.25, 'HIGH'), (0.50, 'SEVERE'), (1.0, 'NO_TRAVEL'),
])
def test_snow_levels(snow, level):
    assert risk.evaluate(0, 0, snow, 1000).level == level


def test_heavy_load_escalates_wind_band_to_severe():
    result = risk.evaluate(38, 0, 0, load_weight_lb=42000)
    assert (result.level, result.score) == ('SEVERE', 3)
    assert result.reasons == ['Wind 38 mph = HIGH', 'Wind 35-44 mph and load > 40,000 lb -> SEVERE']


def test_heavy_load_rule_needs_more_than_40000_lb_and_the_wind_band():
    assert risk.evaluate(38, 0, 0, load_weight_lb=40000).level == 'HIGH'
    assert risk.evaluate(30, 0, 0, load_weight_lb=80000).level == 'MODERATE'
    assert risk.evaluate(45, 0, 0, load_weight_lb=80000).reasons == ['Wind 45 mph = SEVERE']


def test_level_is_highest_across_factors_and_calm_weather_has_no_reasons():
    result = risk.evaluate(25, 0.6, 0.3, 1000)
    assert result.level == 'SEVERE'
    assert result.reasons == ['Wind 25 mph = MODERATE', 'Rain 0.6 in/hr = SEVERE', 'Snow 0.3 in/hr = HIGH']
    calm = risk.evaluate(3, 0, 0, 1000)
    assert (calm.level, calm.score, calm.reasons) == ('LOW', 0, [])


def test_risk_module_does_not_touch_the_network():
    assert_no_network_imports('services/risk.py')
