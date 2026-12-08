# Data dictionary

## Files and grain

| File | Grain / primary key | Notes |
|---|---|---|
| raw/transactions.csv | Delivery row; TransactionID may repeat | Includes 10 identical duplicates and 5 invalid rows |
| raw/accounts.csv | AccountID | 400 fictional opaque identifiers |
| raw/merchants.csv | MerchantID | 30 fictional business names |
| raw/outcomes.csv | TransactionID | Only outcomes known at the snapshot; pending labels withheld |
| raw/events.jsonl | Delivery arrival | 186 arrivals, 180 unique TransactionID values |
| curated/transactions.csv | TransactionID | 8,680 accepted, scored transactions |
| curated/events.csv | EventTransactionID | 180 deduplicated, arrival-causally scored events |
| curated/audit.csv | AuditMetric | Global ingestion totals, including cents where named |
| curated/quarantine.csv | RowNumber | Rejection reason and source identifier |

## Transaction fields

| Field | Type / definition |
|---|---|
| TransactionID | Opaque unique string, e.g. TX001805 |
| TimestampUTC | ISO UTC timestamp with second precision |
| AccountID / MerchantID | Foreign keys into dimensions |
| DeviceID | Fictional device identifier, no fingerprint or real device data |
| Channel | Card present, Online or Wallet |
| Country | Transaction country code; all account home countries are US |
| AmountCents | Strictly positive integer USD cents |
| Currency | USD only; other currencies are rejected |
| Decision | Synthetic Approved or Declined outcome, independent of rule policy |
| Velocity / NewDevice / AmountSpike / CrossBorder / SharedDevice | Binary 0/1 rule flags |
| RiskScore | Integer 0–100, capped weighted rule sum |
| AlertFlag | Baseline RiskScore ≥55, stored as 0/1 |
| RiskBand | Low below 55; Review 55–74; High 75–100 |
| Attempts5m | Number of eligible account attempts in the inclusive five-minute window, including current |
| AccountsOnDevice24h | Distinct eligible accounts on current device over the past 24h, including current |
| PriorMedianCents | Median of up to 30 prior eligible amounts, rounded down to integer cents |
| HistoryCount | Count of all eligible prior attempts for this account |
| Reasons | Human-readable rule names joined by ` | `; no label information |
| Date / Month / HourUTC | UTC calendar derivatives |
| Outcome | Fraud, Legitimate, Pending; excludes future generator truth |
| OutcomeAvailableUTC | Seven days after transaction when available by snapshot; otherwise empty |
| GrossLossCents | Approved mature fraud amount; otherwise zero aggregation placeholder |
| RecoveredCents | Synthetic known recovery between zero and gross loss |
| NetLossCents | GrossLossCents minus RecoveredCents |

## Dimensions

Accounts: `AccountID`, `HomeCountry`, `Region` (Northeast, South, Midwest, West), `Segment` (Everyday, Travel, Digital). No name, address, payment number or demographic attribute is supplied.

Merchants: `MerchantID`, `MerchantName`, `Sector` (Grocery, Travel, Retail, Digital, Transport, Home). Names are invented and do not describe actual merchants.

## Stream fields

Raw events use transaction fields plus `ReceivedUTC`, and contain no fraud outcomes. Duplicate deliveries differ only in ReceivedUTC. Curated events prefix every field with `Event` to prevent accidental Qlik associations. No synthetic truth label is added to replay events.

## Type and missing-value rules

Amounts and counts are integers. Empty outcome timestamps are intentional only for Pending rows. Unknown keys, non-positive amounts, invalid dates, unsupported currencies/channels/decisions are quarantined. Conflicting duplicate transaction IDs fail the pipeline. Dimension duplicates and inconsistent outcome/loss records also fail the load.
