import json
from threading import Thread
import unittest
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen

from src.backend.server import DEMO_STATIONS, StationSearchServer
from src.backend.station_search import distance_km, matches_connector, validate_radius


class UnitTests(unittest.TestCase):
    def test_UT01_default_radius(self):
        self.assertEqual(validate_radius(None), 5)

    def test_UT02_maximum_radius(self):
        self.assertEqual(validate_radius("50"), 50)

    def test_UT03_one_degree_at_equator(self):
        self.assertAlmostEqual(distance_km(0, 0, 0, 1), 111.195, places=3)

    def test_UT04_matching_connector(self):
        self.assertTrue(matches_connector(DEMO_STATIONS[0], "CCS2"))

    def test_UT05_nonmatching_connector(self):
        self.assertFalse(matches_connector(DEMO_STATIONS[0], "CHAdeMO"))


class WhiteBoxTests(unittest.TestCase):
    def test_WB01_radius_missing_uses_default(self):
        self.assertEqual(validate_radius(None), 5)

    def test_WB02_radius_inside_range_is_returned(self):
        self.assertEqual(validate_radius("7.5"), 7.5)

    def test_WB03_radius_outside_range_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "greater than 0 and at most 50"):
            validate_radius("51")

    def test_WB04_nonnumeric_radius_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "must be a number"):
            validate_radius("far")


class ApiTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = StationSearchServer(0, quiet=True)
        cls.thread = Thread(target=cls.server.serve_forever)
        cls.thread.start()
        cls.addClassCleanup(cls.server.server_close)
        cls.addClassCleanup(cls.thread.join)
        cls.addClassCleanup(cls.server.shutdown)

    def get(self, **params):
        query = urlencode({"lat": "17.385", "lon": "78.4867"} | params)
        url = f"http://127.0.0.1:{self.server.server_port}/api/stations?{query}"
        try:
            response = urlopen(url, timeout=5)
        except HTTPError as exc:
            response = exc
        with response:
            return response.status, json.load(response)

    def assert_stations(self, expected, **params):
        status, body = self.get(**params)
        self.assertEqual(status, 200)
        self.assertEqual([station["id"] for station in body["stations"]], expected)
        return body


class IntegrationTests(ApiTestCase):
    def test_IT01_default_radius_and_distance_order(self):
        body = self.assert_stations(["SC001", "SC002"])
        self.assertEqual(body["radius_km"], 5)
        self.assertEqual([row["distance_km"] for row in body["stations"]], [0, 4.537])

    def test_IT02_radius_and_connector_together(self):
        self.assert_stations(["SC001", "SC003"], radius_km="15", connector="ccs2")

    def test_IT03_reject_radius_before_search(self):
        status, body = self.get(radius_km="51")
        self.assertEqual(status, 400)
        self.assertIn("at most 50", body["error"])


class FunctionalTests(ApiTestCase):
    def test_FT01_default_radius(self):
        self.assert_stations(["SC001", "SC002"])

    def test_FT02_connector_filter(self):
        self.assert_stations(["SC002"], connector="CHAdeMO")

    def test_FT03_invalid_connector(self):
        status, body = self.get(connector="unknown")
        self.assertEqual(status, 400)
        self.assertIn("connector", body["error"])

    def test_FT04_invalid_latitude(self):
        status, body = self.get(lat="91")
        self.assertEqual(status, 400)
        self.assertIn("lat", body["error"])

    def test_FT05_no_matching_stations(self):
        body = self.assert_stations([], connector="Tesla NACS")
        self.assertEqual(body["count"], 0)

    def test_FT06_count_matches_returned_stations(self):
        body = self.assert_stations(["SC001", "SC002"])
        self.assertEqual(body["count"], 2)

    def test_EP01_below_range(self):
        self.assertEqual(self.get(radius_km="-10")[0], 400)

    def test_EP02_inside_range(self):
        self.assertEqual(self.get(radius_km="25")[0], 200)

    def test_EP03_above_range(self):
        self.assertEqual(self.get(radius_km="75")[0], 400)

    def test_radius_boundaries(self):
        cases = (
            ("BVA01", "-0.01", 400), ("BVA02", "0", 400), ("BVA03", "0.01", 200),
            ("BVA04", "49.99", 200), ("BVA05", "50", 200), ("BVA06", "50.01", 400),
        )
        for case, value, expected in cases:
            with self.subTest(case=case, radius=value):
                actual, _ = self.get(radius_km=value)
                self.assertEqual(actual, expected)


class RegressionTests(ApiTestCase):
    def test_RT01_default_radius_and_order(self):
        body = self.assert_stations(["SC001", "SC002"])
        self.assertEqual(body["radius_km"], 5)

    def test_RT02_connector_filter(self):
        self.assert_stations(["SC002"], connector="CHAdeMO")

    def test_RT03_invalid_radius(self):
        status, body = self.get(radius_km="51")
        self.assertEqual(status, 400)
        self.assertEqual(body["error"], "radius_km must be a number greater than 0 and at most 50")
