"""Distance and connector filters for SmartCharge station discovery."""

from dataclasses import dataclass
from math import asin, cos, isfinite, radians, sin, sqrt

DEFAULT_RADIUS_KM = 5.0
MAX_RADIUS_KM = 50.0
EARTH_RADIUS_KM = 6371.0088
CONNECTOR_TYPES = ("CCS2", "Type 2 AC", "CHAdeMO", "GB/T", "Tesla NACS")
CONNECTORS_BY_NAME = {name.casefold(): name for name in CONNECTOR_TYPES}


@dataclass(frozen=True)
class Station:
    id: str
    name: str
    lat: float
    lon: float
    connectors: tuple[str, ...]


def validate_radius(radius: str | None) -> float:
    if radius is None:
        return DEFAULT_RADIUS_KM
    try:
        value = float(radius)
    except ValueError:
        raise ValueError("radius_km must be a number greater than 0 and at most 50") from None
    if not 0 < value <= MAX_RADIUS_KM:
        raise ValueError("radius_km must be a number greater than 0 and at most 50")
    return value


def validate_coordinate(raw: str | None, name: str, limit: int) -> float:
    message = f"{name} must be a number between {-limit} and {limit}"
    try:
        value = float(raw) if raw is not None else float("nan")
    except ValueError:
        raise ValueError(message) from None
    if not isfinite(value) or not -limit <= value <= limit:
        raise ValueError(message)
    return value


def distance_km(lat: float, lon: float, other_lat: float, other_lon: float) -> float:
    lat1, lat2 = radians(lat), radians(other_lat)
    delta_lat = lat2 - lat1
    delta_lon = radians(other_lon - lon)
    haversine = sin(delta_lat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(delta_lon / 2) ** 2
    return 2 * EARTH_RADIUS_KM * asin(sqrt(min(1.0, haversine)))


def matches_connector(station: Station, connector: str | None) -> bool:
    return connector is None or connector in station.connectors


def search_stations(stations: tuple[Station, ...], lat: float, lon: float,
                    radius_km: float, connector: str | None) -> list[dict]:
    matches = []
    for station in stations:
        if not matches_connector(station, connector):
            continue
        distance = distance_km(lat, lon, station.lat, station.lon)
        if distance <= radius_km:
            matches.append((distance, station.id, station))

    return [
        {
            "id": station.id,
            "name": station.name,
            "lat": station.lat,
            "lon": station.lon,
            "connectors": station.connectors,
            "distance_km": round(distance, 3),
        }
        for distance, _, station in sorted(matches, key=lambda match: match[:2])
    ]
