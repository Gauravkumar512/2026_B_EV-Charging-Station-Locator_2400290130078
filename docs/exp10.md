# Experiment 10 — Software Metrics and Complexity Analysis

**Project:** SmartCharge EV Charging Station Locator  
**Course:** CS311P — Software Engineering and Design Principles Lab  
**Deliverable:** Metrics Calculation Report

### Aim and scope

Measure the size, functional scope, and control-flow complexity of the Station Search & Filtering prototype used in Experiments 11 and 12. The counting boundary is the local `GET /api/stations` feature. The source-size counts cover the API and its search module. Halstead metrics use the `distance_km` routine, and the control-flow analysis uses `validate_radius`.

[Search module](../src/backend/station_search.py) · [HTTP API](../src/backend/server.py)

### Size-oriented metrics

Physical lines include blank lines and the module docstrings. Source lines exclude blank lines, standalone comment lines, and docstrings. Continuation lines are counted as physical source lines. Tests, benchmark scripts, and third-party code are outside this count.

| Source file | Physical lines | Blank lines | Docstring lines | Comment lines | Source lines |
| --- | ---: | ---: | ---: | ---: | ---: |
| `station_search.py` | 77 | 15 | 1 | 0 | 61 |
| `server.py` | 89 | 16 | 1 | 0 | 72 |
| **Total** | **166** | **31** | **2** | **0** | **133** |

### Halstead metrics

For `distance_km`, count assignments, arithmetic symbols, and each named call in the function body as operators. Count identifiers and numeric literals as operands. Exclude the declaration, punctuation used for grouping or separation, and the `return` keyword under this convention. The two-target assignment counts as one assignment. [Halstead effort formulas](https://www.ibm.com/docs/en/raa/6.1.0?topic=metrics-halstead-effort)

| Category | Token frequencies | Distinct | Total |
| --- | --- | ---: | ---: |
| Operators | `=` ×4, `*` ×4, `radians()` ×3, `-`, `**`, `sin()`, `/`, `cos()` ×2 each, `+`, `asin()`, `sqrt()`, `min()` ×1 each | 12 | 25 |
| Operands | `2` ×5, `lat1` and `lat2` ×3 each, `delta_lat`, `delta_lon`, and `haversine` ×2 each, `lat`, `lon`, `other_lat`, `other_lon`, `EARTH_RADIUS_KM`, and `1.0` ×1 each | 12 | 23 |

| Metric | Calculation | Result |
| --- | --- | ---: |
| Vocabulary `n` | 12 + 12 | 24 |
| Observed length `N` | 25 + 23 | 48 |
| Volume `V` | 48 × log₂(24) | 220.08 |
| Difficulty `D` | (12 ÷ 2) × (23 ÷ 12) | 11.50 |
| Effort | `D × V` using unrounded volume | 2530.90 |

### Function point analysis

Count one user-visible search transaction at the HTTP boundary. Search is an External Output (EO) because it calculates distance and derives the result count. The request parameters are part of that same process. The four station fixtures are treated as demo data embedded in the code, so the prototype contributes no user-managed logical file or external data interface. [IFPUG guidance on derived data](https://ifpug.org/wp-content/uploads/2022/06/iTip07DerivedData.pdf)

| Count item | Basis | Total |
| --- | --- | ---: |
| Input data element types (DETs) | Query latitude, query longitude, radius, connector filter | 4 |
| Output DETs | Station ID, name, station latitude, station longitude, supported connector type, computed distance, result count | 7 |
| Control DETs | Search invocation and the ability to return an error message | 2 |
| File types referenced (FTRs) | The prototype uses embedded fixtures | 0 |

The echoed radius is counted once. Repeated station rows and repeated connector values do not add new field types. With **13 DETs and 0 FTRs**, the EO is low complexity under the IFPUG transaction matrix. The other function categories (EI, EQ, ILF, and EIF) contribute zero. **Unadjusted function points = 1 × 4 = 4** for the measured prototype. [IFPUG Counting Practices Manual](https://epmc2.fr/wp-content/uploads/2023/12/IFPUG-Pratcice-manual-4_2_1.pdf#page=86)

### Control-flow graph and cyclomatic complexity

The graph models the radius validator's handled `ValueError` and both comparisons in Python's short-circuit range check. The default, explicit return, and error outcomes converge on a single exit.

```mermaid
flowchart TD
    A([A · Entry]) --> B{B · Radius omitted?}
    B -- Yes --> C[C · Return default 5 km]
    B -- No --> D[D · Convert to float]
    D -- ValueError --> E[E · Raise numeric error]
    D -- Converted --> F{F · 0 less than value?}
    F -- No --> H[H · Raise range error]
    F -- Yes --> G{G · Value at most 50?}
    G -- No --> H
    G -- Yes --> I[I · Return parsed radius]
    C --> J([J · Exit])
    E --> J
    H --> J
    I --> J
```

The graph has **10 nodes, 13 edges, and one connected component**. Cyclomatic complexity is **V(G) = E − N + 2P = 13 − 10 + 2 = 5**. Counting the four binary decisions and adding one gives the same result. [NIST structured testing methodology](https://doi.org/10.6028/NIST.SP.500-235)

| Basis path | Input | Observed outcome |
| --- | --- | --- |
| A–B–C–J | `None` | Returns 5.0 |
| A–B–D–E–J | `"far"` | Raises `ValueError` during conversion |
| A–B–D–F–H–J | `"0"` | Raises `ValueError` at the lower bound |
| A–B–D–F–G–H–J | `"51"` | Raises `ValueError` above the upper bound |
| A–B–D–F–G–I–J | `"7.5"` | Returns 7.5 |

### Result

The prototype contains 133 physical source lines under the stated counting rule and provides 4 unadjusted function points. The distance routine has a Halstead volume of 220.08. The radius validator has cyclomatic complexity 5, and the five inputs above exercise its basis paths. The functional tests in [Experiment 12](exp12.md) extend these checks to both radius boundaries over HTTP.
