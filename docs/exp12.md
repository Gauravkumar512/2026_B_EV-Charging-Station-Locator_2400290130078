# Experiment 12 — Functional and Performance Testing

**Project:** SmartCharge EV Charging Station Locator  
**Module:** Station Search & Filtering  
**Deliverable:** Testing Report

### Scope

The black-box cases send HTTP requests to `GET /api/stations` and check the status and JSON response. The functional tests use four synthetic stations. Default test coordinates are `17.385, 78.4867`. The local prototype takes radii greater than 0 km and up to the SRS maximum of 50 km.

### Functional testing

| ID | Input | Expected | Actual | Status |
| --- | --- | --- | --- | --- |
| FT01 | Default search | HTTP 200, SC001 then SC002 | HTTP 200, SC001 then SC002 | Pass |
| FT02 | `connector=CHAdeMO` | HTTP 200, SC002 only | HTTP 200, SC002 only | Pass |
| FT03 | `connector=unknown` | HTTP 400, connector error | HTTP 400, connector error | Pass |
| FT04 | `lat=91` | HTTP 400, latitude error | HTTP 400, latitude error | Pass |
| FT05 | `connector=Tesla NACS` | HTTP 200, empty list and count 0 | HTTP 200, empty list and count 0 | Pass |
| FT06 | Default search with result count | HTTP 200, count 2 for two stations | HTTP 200, count 2 for two stations | Pass |

### Equivalence partitioning and boundary values

The edge probes use increments of 0.01 km. The six boundary cases run as subtests.

| ID | Partition or boundary | Radius (km) | Expected | Actual | Status |
| --- | --- | ---: | --- | --- | --- |
| EP01 | Below range | −10 | HTTP 400 | HTTP 400 | Pass |
| EP02 | Within range | 25 | HTTP 200 | HTTP 200 | Pass |
| EP03 | Above range | 75 | HTTP 400 | HTTP 400 | Pass |
| BVA01 | Just below lower bound | −0.01 | HTTP 400 | HTTP 400 | Pass |
| BVA02 | At exclusive lower bound | 0 | HTTP 400 | HTTP 400 | Pass |
| BVA03 | Just above lower bound | 0.01 | HTTP 200 | HTTP 200 | Pass |
| BVA04 | Just below upper bound | 49.99 | HTTP 200 | HTTP 200 | Pass |
| BVA05 | At inclusive upper bound | 50 | HTTP 200 | HTTP 200 | Pass |
| BVA06 | Just above upper bound | 50.01 | HTTP 400 | HTTP 400 | Pass |

### Load and stress testing

The benchmark uses Windows, Python 3.13.1, loopback HTTP and 10,000 synthetic stations. After one warm-up request, each stage sends three synchronized waves of the same 5 km CCS2 search. Latency includes HTTP transfer and JSON decoding. Success requires HTTP 200 with a nonempty station list and a matching count. The lab load target is eight concurrent clients. Stress stages exceed this target.

| ID | Workload | Clients | Requests | Mean (ms) | Max (ms) | Success | Errors |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| LT01 | Load | 1 | 3 | 47.91 | 60.38 | 100% | 0 |
| LT02 | Load | 4 | 12 | 130.01 | 241.83 | 100% | 0 |
| LT03 | Load | 8 | 24 | 143.17 | 237.13 | 100% | 0 |
| ST01 | Stress | 16 | 48 | 278.22 | 530.18 | 100% | 0 |
| ST02 | Stress | 24 | 72 | 344.95 | 653.64 | 100% | 0 |
| ST03 | Stress | 32 | 96 | 440.17 | 1092.58 | 100% | 0 |

All 255 requests succeeded. At 32 clients, mean latency reached 440.17 ms and the slowest request took 1092.58 ms. Failure capacity was beyond the tested range. The PostGIS deployment and the [SRS target at 500 simultaneous requests](exp4.md#51-performance-requirements) remain unverified.

### Regression testing

A small change added the `count` field to successful responses. The same three tests ran before and after the change. FT05 and FT06 check the new field.

| ID | Existing behavior | Before | After | Status |
| --- | --- | --- | --- | --- |
| RT01 | Default radius and result order | HTTP 200, 5 km, SC001 then SC002 | HTTP 200, 5 km, SC001 then SC002 | Pass |
| RT02 | Connector filter | HTTP 200, SC002 only | HTTP 200, SC002 only | Pass |
| RT03 | Radius above limit | HTTP 400, radius error | HTTP 400, same radius error | Pass |

### Evidence and result

```powershell
python -m unittest discover -s test -v -k FunctionalTests -k RegressionTests
python -m test.station_search_benchmark
```

All six functional cases, three partition cases, six boundary subcases and three regression cases passed. All six benchmark stages completed.

- Functional, partition, boundary and after-change regression run. [Log](evidence/practical12-tests.txt) · [Output image](evidence/practical12-tests.png)
- Before-change regression run. [Log](evidence/practical12-regression-before.txt) · [Output image](evidence/practical12-regression-before.png)
- Load and stress run. [Log](evidence/practical12-performance.txt) · [Output image](evidence/practical12-performance.png)
