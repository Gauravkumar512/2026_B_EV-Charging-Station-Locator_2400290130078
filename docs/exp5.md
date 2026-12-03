# Experiment 5: UML Use Case Modeling

## Requirements Modeling & Functional Flow Specifications

**Identify system actors and use cases, design a comprehensive UML Use Case Diagram, and prepare structured Use Case Description Narratives for the EV Charging Station Locator system.**

---

### Aim
To perform object-oriented functional modeling by identifying primary and supporting actors, defining system use case boundaries, constructing UML Use Case Diagrams using standard notations, and documenting detailed Use Case Narratives for the EV Charging Station Locator.

---

### Objectives
* Identify human and external system actors interacting with the EV Charging Station Locator.
* Identify core functional use cases spanning driver, station operator, and administrative workflows.
* Construct a UML Use Case Diagram illustrating `<<include>>` and `<<extend>>` relationships.
* Develop standardized Use Case Description Templates covering preconditions, main success scenarios, alternate flows, and postconditions.
* Validate requirements completeness against the IEEE SRS specification.

---

### Introduction
Use Case Modeling is an essential requirement modeling technique in the Unified Modeling Language (UML). It provides an outside-in, user-centric perspective of system functionality. A use case defines a sequence of interactions between one or more actors and the system to achieve an observable goal of value. 

In industrial practice, use cases serve as the foundational bridge between formal requirements (SRS) and structural/behavioral system design (Class and Sequence diagrams).

---

### Actor Identification & Categorization

| Actor Name | Type | Description |
| :--- | :--- | :--- |
| **EV Driver** | Primary (Human) | The end-user driving an electric vehicle who searches, filters, reserves, navigates to, and pays for charging sessions. |
| **Station Operator** | Primary (Human) | Franchise owner or station manager responsible for managing charger ports, pricing tariffs, and reviewing station revenue. |
| **System Administrator** | Secondary (Human) | Platform supervisor who approves operator accounts, manages dispute resolutions, and audits system logs. |
| **Payment Gateway** | Supporting (External System) | Third-party PCI-DSS compliant financial service (Razorpay/Stripe) that authorizes card/UPI transactions and triggers webhooks. |
| **Maps / Geolocation Service** | Supporting (External System) | Mapbox / Google Maps API providing vector tiles, route calculation, geocoding, and distance matrix computations. |
| **IoT Charger Telemetry Feed** | Supporting (External System) | Embedded hardware controllers transmitting port live status (Available, Charging, Faulted) via OCPP 1.6/2.0 protocols. |

---

### Use Case Identification & Summary

| Use Case ID | Use Case Name | Primary Actor | Description | Relationships |
| :--- | :--- | :--- | :--- | :--- |
| **UC-01** | Register / Login | EV Driver / Operator / Admin | Authenticates user via email/password or OAuth | Base use case |
| **UC-02** | Search Nearby Stations | EV Driver | Finds charging stations based on GPS or address | Maps / Geolocation Service supports address search |
| **UC-03** | Filter & Sort Stations | EV Driver | Refines stations by connector, power, price | `<<extend>>` Search Stations |
| **UC-04** | View Station Details & Availability | EV Driver | Displays live ports, tariffs, and amenities | Base use case |
| **UC-05** | Reserve Charging Slot | EV Driver | Locks a charging port for a 15-minute window | Authenticated driver required; `<<include>>` UC-06 |
| **UC-06** | Process Payment | EV Driver via UC-05, supported by Payment Gateway | Authorizes billing transaction via UPI/Card | Included by UC-05 |
| **UC-07** | Navigate to Station | EV Driver | Computes turn-by-turn directions to station | Maps / Geolocation Service supports routing |
| **UC-08** | Submit Rating & Review | EV Driver | Posts feedback after completed session | Requires a completed charging session |
| **UC-09** | Manage Station Ports & Tariffs | Station Operator | Configures hardware ports, rates, maintenance | Base use case |
| **UC-10** | Broadcast Telemetry Status | IoT Controller | Pushes real-time charger availability updates | Base use case |
| **UC-11** | Audit Platform & Resolve Disputes | System Admin | Oversees platform health and resolves issues | Base use case |

---

### UML Use Case Diagram

![UML use-case diagram for the EV Charging Station Locator](diagrams/smartcharge-use-cases.png)

[Editable Draw.io diagram](diagrams/smartcharge-use-cases.drawio)

UC-03 extends UC-02 when the driver applies filters. UC-05 includes UC-06 after acquiring the slot hold. Authentication is a precondition for reserving a slot.

---

### Detailed Use Case Narratives (Standard Templates)

#### Use Case Narrative 1: Reserve Charging Slot (UC-05)

| Field | Specification |
| :--- | :--- |
| **Use Case ID** | **UC-05** |
| **Use Case Name** | Reserve Charging Slot |
| **Primary Actor** | Registered EV Driver |
| **Secondary Actor** | Payment Gateway |
| **Trigger** | Driver clicks "Reserve Now" on an available charging port |
| **Preconditions** | 1. Driver is logged in to a verified account.<br/>2. Selected charging station has at least one port marked "Available".<br/>3. Driver has added vehicle specifications (connector compatibility verified). |
| **Postconditions** | 1. Port status transitions to "Reserved" for 15 minutes.<br/>2. Slot lock prevents double booking.<br/>3. Digital Booking Pass with dynamic QR code is issued.<br/>4. Payment receipt is emailed to the driver. |
| **Main Success Scenario** | 1. Driver selects a station and an available port.<br/>2. System shows the tariff, deposit, and 15-minute hold terms.<br/>3. Driver confirms the reservation request.<br/>4. System acquires the slot lock and creates a pending booking with a 15-minute expiry.<br/>5. System invokes UC-06 and opens checkout for the pending booking.<br/>6. On a verified payment confirmation received while the hold is valid, the system confirms the booking.<br/>7. System issues the QR pass and receipt and displays navigation options. |
| **Alternative Flows** | **4a. Slot taken:** The system reports the conflict and shows available alternatives. Checkout does not start.<br/>**5a. Payment declined:** The driver can retry within two minutes while the hold is active. If the retry fails or the driver cancels, the system cancels the booking and releases the lock.<br/>**6a. Hold expires:** The system expires the booking, releases the lock, and does not issue a QR pass. |
| **Special Requirements** | The design targets lock acquisition within 300 ms. Atomic lock acquisition prevents concurrent holds on the same port. |

---

#### Use Case Narrative 2: Search & Filter Stations (UC-02 & UC-03)

| Field | Specification |
| :--- | :--- |
| **Use Case ID** | **UC-02 & UC-03** |
| **Use Case Name** | Search Nearby Stations with Multi-Criteria Filters |
| **Primary Actor** | EV Driver (Guest or Registered) |
| **Secondary Actor** | Maps API, Spatial Database Engine |
| **Preconditions** | Device GPS is enabled or user has typed an address in the search field. |
| **Postconditions** | Map and list views display all matching stations within the specified radius. |
| **Main Success Scenario** | 1. Driver opens locator screen.<br/>2. System requests current coordinates via browser Geolocation API.<br/>3. Driver grants permission.<br/>4. System queries spatial database for stations within default 5 km radius.<br/>5. System renders interactive map pins color-coded by real-time status.<br/>6. *(Optional - UC-03)* Driver opens filter drawer and selects "CCS2" connector and "Rapid DC (≥ 50 kW)".<br/>7. System dynamically recalculates matching pins without page reload.<br/>8. Driver taps a pin to view summary bubble (distance, available ports, rate). |
| **Alternative Flows** | **Alt 3a: Location Permission Denied**<br/>1. System prompts driver to enter city, postal code, or landmark manually.<br/>2. System queries geocoding service to retrieve coordinates.<br/>3. Flow resumes from step 4. |

---

#### Use Case Narrative 3: Manage Station Ports & Tariffs (UC-09)

| Field | Specification |
| :--- | :--- |
| **Use Case ID** | **UC-09** |
| **Use Case Name** | Manage Station Ports & Tariffs |
| **Primary Actor** | Station Operator |
| **Preconditions** | Operator is authenticated with role `STATION_OPERATOR`. |
| **Postconditions** | Updated port parameters or hourly tariffs are saved and pushed to public map views. |
| **Main Success Scenario** | 1. Operator accesses station management dashboard.<br/>2. System lists all registered stations belonging to the operator.<br/>3. Operator selects a station and clicks "Port Configuration".<br/>4. Operator updates status of Port #2 to "Under Maintenance" due to physical wear.<br/>5. Operator modifies off-peak tariff rate.<br/>6. Operator clicks "Save & Publish".<br/>7. System validates input, updates PostgreSQL database, invalidates Redis cache, and broadcasts event via WebSocket to connected clients. |

---

### Observation
The model separates actor goals from internal implementation. The reservation narrative follows the hold-before-payment sequence in [Experiment 7](exp7.md#sequence-diagram-2-slot-reservation--secure-payment-flow).

---

### Result
Primary and supporting actors were identified, a comprehensive UML Use Case Diagram was modeled, and detailed operational narratives were documented for the EV Charging Station Locator.
