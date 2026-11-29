"""The planner wired to plain fake clients: no HTTP, no mock transport."""
from datetime import datetime, timedelta, timezone

import polyline
import pytest

from routing.exceptions import NoRouteFound, RateLimited
from routing.serializers import PlanRequest
from routing.services import planner
from routing.services.geocoding import Place
from routing.services.routing import ProviderRoute
from routing.services.weather import WeatherReading

from .imports import assert_no_imports

DEPARTURE = datetime(2026, 11, 20, 8, 0, tzinfo=timezone(timedelta(hours=-6)))
LINE = polyline.encode([(32.0, -97.0), (33.0, -97.0)], precision=5)


class FakeGeocoder:
    def __init__(self):
        self.asked = []

    def resolve(self, location):
        self.asked.append(location)
        return Place(32.0, -97.0)


class FakeRouter:
    def __init__(self, routes=None, error=None):
        self.result = routes if routes is not None else [
            ProviderRoute(60.0, 3600, LINE), ProviderRoute(80.0, 5400, LINE),
        ]
        self.error = error

    def routes(self, origin, destination):
        if self.error:
            raise self.error
        return self.result


class FakeWeather:
    def __init__(self, zone='America/Denver'):
        self.zone = zone
        self.batches = []

    def readings(self, points):
        self.batches.append(points)
        return [WeatherReading(10.0, 0.0, 0.0, self.zone) for _ in points]


def request(interval=25):
    return PlanRequest({'query': 'A'}, {'query': 'B'}, DEPARTURE, 42000, interval)


def test_planner_combines_the_steps_with_one_weather_batch():
    geocoder, weather = FakeGeocoder(), FakeWeather()
    result = planner.plan_routes(request(), geocoder, FakeRouter(), weather)
    assert geocoder.asked == [{'query': 'A'}, {'query': 'B'}]
    assert len(weather.batches) == 1
    assert len(weather.batches[0]) == 3 + 4  # miles 25, 50, 60 and 25, 50, 75, 80
    assert result['recommended_route_id'] == 'route_1'  # same risk, shorter duration
    assert [r['id'] for r in result['routes']] == ['route_1', 'route_2']
    assert result['routes'][0]['duration_min'] == 60


def test_planner_shows_eta_in_the_zone_reported_by_the_weather_client():
    result = planner.plan_routes(request(), FakeGeocoder(), FakeRouter(), FakeWeather('America/Denver'))
    route = result['routes'][0]
    # 08:00-06:00 plus 25 of 60 miles in one hour = 14:25 UTC = 07:25 in Denver (UTC-7).
    assert route['checkpoints'][0]['eta'] == '2026-11-20T07:25:00-07:00'
    assert route['arrival_time'] == '2026-11-20T08:00:00-07:00'


@pytest.mark.parametrize('bad_route', [ProviderRoute(0.0, 0, LINE), ProviderRoute(5.0, 60, polyline.encode([(1, 1)]))])
def test_degenerate_provider_route_is_no_route_found(bad_route):
    with pytest.raises(NoRouteFound):
        planner.plan_routes(request(), FakeGeocoder(), FakeRouter([bad_route]), FakeWeather())


def test_client_errors_pass_through_unchanged():
    error = RateLimited()
    with pytest.raises(RateLimited) as caught:
        planner.plan_routes(request(), FakeGeocoder(), FakeRouter(error=error), FakeWeather())
    assert caught.value is error


def test_views_stay_thin():
    assert_no_imports(
        'views.py',
        ('httpx', 'services.http', 'geocoding', 'routing', 'weather', 'risk', 'recommend', 'checkpoints'),
    )
