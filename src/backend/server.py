"""Run the local SmartCharge API with python -m src.backend.server."""

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from .station_search import (
    CONNECTORS_BY_NAME,
    CONNECTOR_TYPES,
    Station,
    search_stations,
    validate_coordinate,
    validate_radius,
)

DEMO_STATIONS = (
    Station("SC001", "Central Charge", 17.3850, 78.4867, ("CCS2", "Type 2 AC")),
    Station("SC002", "Hussain Sagar Charge", 17.4239, 78.4738, ("CHAdeMO",)),
    Station("SC003", "HITEC City Charge", 17.4474, 78.3762, ("CCS2", "GB/T")),
    Station("SC004", "Airport Charge", 17.2403, 78.4294, ("Tesla NACS", "CCS2")),
)


class StationSearchHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        if url.path != "/api/stations":
            self.send_json(404, {"error": "Route not found"})
            return

        try:
            query = parse_qs(url.query, keep_blank_values=True)
            allowed = {"lat", "lon", "radius_km", "connector"}
            if query.keys() - allowed or any(len(values) != 1 for values in query.values()):
                raise ValueError("Use lat, lon, radius_km and connector at most once each")
            params = {key: values[0] for key, values in query.items()}
            lat = validate_coordinate(params.get("lat"), "lat", 90)
            lon = validate_coordinate(params.get("lon"), "lon", 180)
            radius = validate_radius(params.get("radius_km"))
            raw_connector = params.get("connector")
            connector = None
            if raw_connector is not None:
                connector = CONNECTORS_BY_NAME.get(raw_connector.strip().casefold())
                if connector is None:
                    raise ValueError(f"connector must be one of: {', '.join(CONNECTOR_TYPES)}")
        except ValueError as exc:
            self.send_json(400, {"error": str(exc)})
            return

        stations = search_stations(self.server.stations, lat, lon, radius, connector)
        self.send_json(200, {"radius_km": radius, "count": len(stations), "stations": stations})

    def send_json(self, status, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        if not self.server.quiet:
            super().log_message(format, *args)


class StationSearchServer(ThreadingHTTPServer):
    request_queue_size = 128

    def __init__(self, port=8000, stations=DEMO_STATIONS, *, quiet=False):
        self.stations = stations
        self.quiet = quiet
        super().__init__(("127.0.0.1", port), StationSearchHandler)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    with StationSearchServer(parser.parse_args().port) as server:
        print(f"SmartCharge API listening on http://127.0.0.1:{server.server_port}/api/stations",
              flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
