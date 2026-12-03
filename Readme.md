# SmartCharge EV Charging Station Locator

**CS311P · Software Engineering and Design Principles Lab**

SmartCharge is designed to help EV drivers find compatible chargers, check availability, and reserve a slot. The lab prototype runs locally and searches four sample stations by location, radius, and connector type. The planned map, booking, payment, and live availability features are described in the [SRS](docs/exp4.md) and [system architecture](docs/architecture.md).

[Run the station search API](#run-the-station-search-api) · [Lab deliverables](#lab-deliverables) · [Run tests and benchmark](#run-tests-and-benchmark)

## Run the station search API

From the repository root, start the server with **Python 3.11 or later**. The prototype uses only the Python standard library.

```powershell
python -m src.backend.server
```

In a second terminal, search for CCS2 stations near the demo location.

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/api/stations?lat=17.385&lon=78.4867&connector=CCS2'
```

This request returns one station, **SC001 Central Charge**, within the default **5 km** radius. The response includes the radius, result count, and station list sorted by distance.

- `lat` and `lon` are required. `radius_km` is optional and accepts values greater than 0 through 50.
- `connector` is optional. Accepted values are CCS2, Type 2 AC, CHAdeMO, GB/T, and Tesla NACS. URL-encode spaces or reserved characters in query values.
- Invalid query values return HTTP 400 with a JSON error message.

## Lab deliverables

### Requirements and design

1. [Git, GitHub, and project setup](docs/exp1.md)
2. [Problem statement and feasibility](docs/exp2.md)
3. [Requirements elicitation](docs/exp3.md)
4. [Software Requirements Specification](docs/exp4.md)
5. [Use-case diagram and narratives](docs/exp5.md) · [Editable Draw.io file](docs/diagrams/smartcharge-use-cases.drawio)
6. [UML class diagram](docs/exp6.md)
7. [Sequence and activity diagrams](docs/exp7.md)
8. [Software design principles](docs/exp8.md)
9. [Architecture and design patterns](docs/exp9.md) · [System architecture](docs/architecture.md)

### Metrics, testing, and Agile workflow

10. [Software metrics and complexity report](docs/exp10.md)
11. [Unit, integration, and white-box test cases](docs/exp11.md) · [Execution log](docs/evidence/practical11-tests.txt)
12. [Functional, performance, and regression testing report](docs/exp12.md) · [Benchmark log](docs/evidence/practical12-performance.txt)
13. [Agile sprint board in Word](docs/exp13-CS311P.docx) · [Board preview](docs/evidence/practical13-board.png)

## Run tests and benchmark

Run these commands from the repository root. The test suite and benchmark start their own loopback servers.

```powershell
python -m unittest discover -s test -v
python -m test.station_search_benchmark
```

The recorded lab run passed **25 test methods**. The benchmark completed **255 successful requests** across six stages using 10,000 synthetic stations and up to 32 concurrent clients. The results apply to the local prototype. [Performance report and measured results](docs/exp12.md#load-and-stress-testing)

## Repository layout

- [`docs/`](docs/) contains the practicals, architecture, editable UML, and execution evidence.
- [`src/backend/`](src/backend/) contains the local HTTP API and station-search logic.
- [`test/`](test/) contains the automated tests and performance benchmark.
