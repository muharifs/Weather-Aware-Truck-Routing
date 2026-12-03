"""Route planning: geocode -> routes -> checkpoints/ETA -> weather -> risk -> recommendation."""
from zoneinfo import ZoneInfo

from ..exceptions import NoRouteFound
from ..serializers import PlanRequest
from . import checkpoints, http, recommend, risk
from .geocoding import NominatimGeocoder
from .routing import OsrmRouter
from .weather import OpenMeteoWeather


def plan_routes(req: PlanRequest, geocoder=None, router=None, weather=None) -> dict:
    """Plan routes for a validated request. Missing clients are created with a shared HTTP client."""
    if geocoder and router and weather:
        return _plan(req, geocoder, router, weather)
    with http.build_http_client() as client:
        return _plan(
            req,
            geocoder or NominatimGeocoder(client),
            router or OsrmRouter(client),
            weather or OpenMeteoWeather(client),
        )


def _plan(req: PlanRequest, geocoder, router, weather) -> dict:
    origin = geocoder.resolve(req.origin)
    destination = geocoder.resolve(req.destination)

    drafts = []  # (route id, provider route, checkpoints with ETA)
    for n, provider_route in enumerate(router.routes(origin, destination), start=1):
        try:
            points = checkpoints.build_checkpoints(
                provider_route.geometry,
                provider_route.distance_mi,
                provider_route.duration_s,
                req.departure_time,
                req.checkpoint_interval_mi,
            )
        except checkpoints.DegenerateRoute as exc:
            raise NoRouteFound() from exc
        drafts.append((f'route_{n}', provider_route, points))

    # One batched weather lookup for every checkpoint of every route.
    readings = iter(weather.readings([(cp.lat, cp.lng, cp.eta) for _, _, points in drafts for cp in points]))

    routes = [
        _build_route(route_id, provider_route, [(cp, next(readings)) for cp in points], req.load_weight_lb)
        for route_id, provider_route, points in drafts
    ]
    ordered, recommended_id, reason = recommend.rank(routes)
    return {'recommended_route_id': recommended_id, 'recommendation_reason': reason, 'routes': ordered}


def _build_route(route_id, provider_route, points_with_weather, load_weight_lb) -> dict:
    items = []
    entries = []  # per-checkpoint input for the route summary
    for cp, reading in points_with_weather:
        result = risk.evaluate(reading.wind_mph, reading.rain_in_hr, reading.snow_in_hr, load_weight_lb)
        items.append({
            'index': cp.index,
            'mile': round(cp.mile, 1),
            'lat': round(cp.lat, 5),
            'lng': round(cp.lng, 5),
            'eta': cp.eta.astimezone(ZoneInfo(reading.timezone)).isoformat(),
            'weather': {
                'wind_mph': round(reading.wind_mph, 1),
                'rain_in_hr': round(reading.rain_in_hr, 2),
                'snow_in_hr': round(reading.snow_in_hr, 2),
            },
            'risk': {'level': result.level, 'score': result.score, 'reasons': result.reasons},
        })
        entries.append({'segment_mi': cp.segment_mi, 'level': result.level, 'score': result.score})
    return {
        'id': route_id,
        'distance_mi': round(provider_route.distance_mi, 1),
        'duration_min': round(provider_route.duration_s / 60),
        'arrival_time': items[-1]['eta'],
        'geometry': provider_route.geometry,
        'summary': recommend.summarize(entries),
        'checkpoints': items,
    }
