# Experiment 11 — Unit and Integration Testing

**Project:** SmartCharge EV Charging Station Locator  
**Module:** Station Search & Filtering  
**Deliverable:** Test Case Document

### Aim and source

Verify individual search functions, the integration between the HTTP API and station search, and the branches of the radius validator. The prototype uses four synthetic Hyderabad stations and applies the radius and connector rules in [FR-2.2 and FR-3.1](exp4.md#42-interactive-geospatial-station-discovery).

[Search source](../src/backend/station_search.py) · [API and demo data](../src/backend/server.py) · [Executable cases](../test/test_station_search.py)

### Unit testing

| ID | Function and input | Expected | Actual | Status |
| --- | --- | --- | --- | --- |
| UT01 | `validate_radius(None)` | 5 km | 5 km | Pass |
| UT02 | `validate_radius("50")` | 50 km | 50 km | Pass |
| UT03 | `distance_km(0, 0, 0, 1)` | 111.195 km to three decimals | 111.195 km to three decimals | Pass |
| UT04 | `matches_connector` for SC001 and CCS2 | True | True | Pass |
| UT05 | `matches_connector` for SC001 and CHAdeMO | False | False | Pass |

### Integration testing

Each request uses the reference coordinates `17.385, 78.4867` and goes through the running HTTP API.

| ID | Components and input | Expected | Actual | Status |
| --- | --- | --- | --- | --- |
| IT01 | HTTP API and distance search, default radius | HTTP 200, 5 km, SC001 then SC002 at 0 and 4.537 km | HTTP 200, 5 km, SC001 then SC002 at 0 and 4.537 km | Pass |
| IT02 | HTTP API and combined filters, 15 km and `ccs2` | HTTP 200, SC001 then SC003 | HTTP 200, SC001 then SC003 | Pass |
| IT03 | HTTP API and radius validation, 51 km | HTTP 400, maximum radius error | HTTP 400, maximum radius error | Pass |

### White box testing

The selected conditional is the range check in `validate_radius`. The suite covers both outcomes, the omitted-value default and the parsing error.

| ID | Path and input | Expected | Actual | Status |
| --- | --- | --- | --- | --- |
| WB01 | Omitted, `None` | 5 km | 5 km | Pass |
| WB02 | Parsed within range, `"7.5"` | 7.5 km | 7.5 km | Pass |
| WB03 | Parsed outside range, `"51"` | ValueError with radius limit | ValueError with radius limit | Pass |
| WB04 | Parsing fails, `"far"` | ValueError with numeric-radius message | ValueError with numeric-radius message | Pass |

### Evidence and result

```powershell
python -m unittest discover -s test -v -k UnitTests -k IntegrationTests -k WhiteBoxTests
```

All 12 cases passed. The integration cases used a loopback server on an OS-assigned port.

[Raw execution log](evidence/practical11-tests.txt) · [Execution output image](evidence/practical11-tests.png)
