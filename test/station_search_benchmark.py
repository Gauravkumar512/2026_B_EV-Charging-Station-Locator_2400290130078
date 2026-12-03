"""Measure the local SmartCharge demo API with a synthetic station catalog."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
from statistics import mean
from threading import Barrier, Thread
from time import perf_counter
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

from src.backend.server import StationSearchServer
from src.backend.station_search import Station

CATALOG_SIZE = 10_000
ROUNDS = 3
STAGES = (
    ("LT01", 1), ("LT02", 4), ("LT03", 8),
    ("ST01", 16), ("ST02", 24), ("ST03", 32),
)


def make_catalog():
    return tuple(
        Station(f"B{i:05}", f"Benchmark station {i}",
                16.9 + (i // 100) * 0.01, 78.0 + (i % 100) * 0.01, ("CCS2",))
        for i in range(CATALOG_SIZE)
    )


def timed_request(url):
    start = perf_counter()
    try:
        with urlopen(url, timeout=5) as response:
            body = json.load(response)
            outcome = "OK" if body["count"] == len(body["stations"]) > 0 else "invalid body"
    except HTTPError as error:
        with error:
            outcome = f"HTTP {error.code}"
    except (OSError, URLError, ValueError, KeyError) as error:
        outcome = type(error).__name__
    return (perf_counter() - start) * 1000, outcome


def run_stage(url, clients):
    barrier = Barrier(clients, timeout=10)

    def request_wave():
        results = []
        for _ in range(ROUNDS):
            barrier.wait()
            results.append(timed_request(url))
        return results

    with ThreadPoolExecutor(max_workers=clients) as pool:
        results = [
            result for wave in pool.map(lambda _: request_wave(), range(clients))
            for result in wave
        ]
    latencies = [elapsed for elapsed, _ in results]
    outcomes = Counter(outcome for _, outcome in results)
    successful = outcomes.pop("OK", 0)
    errors = ", ".join(f"{error}: {count}" for error, count in outcomes.items()) or "-"
    return len(results), mean(latencies), max(latencies), 100 * successful / len(results), errors


def main():
    with StationSearchServer(0, make_catalog(), quiet=True) as server:
        thread = Thread(target=server.serve_forever)
        thread.start()
        try:
            url = (f"http://127.0.0.1:{server.server_port}/api/stations"
                   "?lat=17.385&lon=78.4867&radius_km=5&connector=CCS2")
            if timed_request(url)[1] != "OK":
                raise RuntimeError("Benchmark warm-up failed")
            print(f"Catalog: {CATALOG_SIZE:,} synthetic stations | {ROUNDS} requests per client")
            print("ID    Clients  Requests   Mean ms    Max ms  Success %  Errors")
            for case, clients in STAGES:
                requests, avg, maximum, success, errors = run_stage(url, clients)
                print(f"{case:5} {clients:7} {requests:9} {avg:9.2f} {maximum:9.2f}"
                      f" {success:10.2f}  {errors}")
        finally:
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    main()
