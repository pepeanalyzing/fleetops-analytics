# Source Register and Assumptions

| Source label | Simulated contents | Format | Grain | Candidate key |
|---|---|---|---|---|
| EROAD | Vehicle trip/activity | CSV | One vehicle movement | eroad_trip_id |
| EROAD | Fuel transactions | CSV | One fuel purchase | fuel_transaction_id |
| eCoachManager | Vehicle register | CSV | One vehicle | vehicle_id |
| eCoachManager | Drivers | CSV | One driver | driver_id |
| eCoachManager | Jobs | CSV | One booked/operational job | job_id |
| eCoachManager | Quotes | CSV | One quote | booking_id |
| eCoachManager | Invoices | CSV | One invoice | invoice_id |
| eCoachManager | Maintenance work orders | CSV | One work order | work_order_id |
| Excel | Incident register | CSV/XLSX | One incident | incident_id |
| Excel | Monthly operating budget | CSV/XLSX | Month + depot + cost category | composite |
| Excel | Finance general ledger | CSV/XLSX | One ledger transaction | ledger_transaction_id |

## Known system uncertainty
The screenshot shows Microsoft Power BI and tiles labelled TeamMate, Dynamics, TravelHub, MyERoad, School Bus Incident and Training Request (some labels are partially obscured). Their precise data ownership, export availability and reporting role must be confirmed with the organisation. Do not assume every application feeds the BI layer.

## Dynamics
Excluded from Release 1 until the specific Dynamics product/module and relevant data entities are confirmed.

## Data access
Only synthetic data is used. No credentials, API connections, personal information or confidential organisational exports are required.
