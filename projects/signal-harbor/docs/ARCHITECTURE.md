# Architecture and implementation boundaries

![Signal Harbor architecture](architecture.svg)

```mermaid
flowchart LR
  A[Synthetic source CSV and JSONL] --> B[Validate and deduplicate]
  B --> C[Prior-history feature calculation]
  C --> D[Explainable rule scores]
  E[Delayed outcome snapshot] --> F[Attach known labels and reconcile loss]
  D --> F
  F --> G[Curated CSV and data manifest]
  G --> H[Qlik load script and associative model]
  H --> I[Native sheets and master measures]
  G --> J[Free browser companion]
  A --> K[Arrival-ordered stream processing]
  K --> L[Deduplicated event snapshot and replay]
```

## Implemented local flow

1. `build_data.py` creates deterministic fictional input. Seed 87121 fixes sample identity; the snapshot is fixed rather than depending on today's date.
2. `pipeline.py` validates transaction deliveries, removes identical duplicates and stops on conflicting duplicates. Rejected rows retain row number and reason.
3. `score()` builds prior-history signals. Batch uses event-time order; replay uses received-time order and excludes future-event timestamps from history.
4. Known outcomes are joined only after features and scores exist. The pipeline checks that available timestamps do not exceed the snapshot and that loss reconciles.
5. Curated CSV feeds Qlik. The browser consumes an equivalent generated bundle. SHA-256 hashes record the source and curated files.
6. The Qlik script recalculates the score from binary flags for cross-engine reconciliation. Historical rolling features are calculated in Python, not falsely claimed as native Qlik streaming calculations.

## Qlik model

`Transactions` associates to `Accounts` only by AccountID and to `Merchants` only by MerchantID. It holds the financial amounts, outcome and score at one transaction per row. This prevents multi-rule joins from multiplying payment amounts.

`ReplayEvents`, `IngestionAudit` and `Quarantine` are disconnected global tables. All event and quarantine fields are prefixed. No synthetic key is expected. Qlik exposes `PaymentDate` as a parsed date and `PaymentTimestamp` as a parsed timestamp. `RiskScore` and `QlikRiskScore` are retained side by side as a verification control.

## Real-time path: implemented versus proposed

**Implemented:** a JSONL sample feed; an offline line-by-line producer; first-delivery deduplication; arrival-causal scoring; a browser replay with max-observed event-time windows; a static deduplicated native Qlik event table.

**Not deployed:** a payment gateway, message broker, streaming feature store, database, automatic Qlik reload schedule or live Qlik app. Nothing sends events outside the computer.

A later production-style lab could connect a local producer to an open-source message broker, process events into a durable SQL store and refresh the analytics app from committed snapshots. Use event ID uniqueness, explicit late-event handling and checkpointed offsets. Qlik reloads refresh a snapshot; a scheduled reload is not equivalent to continuously streaming individual events into the current app. Qlik documents [reload tasks](https://help.qlik.com/en-US/cloud-services/Subsystems/Hub/Content/Sense_Hub/Apps/reloading-apps-cloud-hub.htm).

The shipped producer can be inspected safely without a broker:

```sh
python3 scripts/replay.py --limit 5
python3 scripts/replay.py --delay 0.2 --limit 30
```

## Security and operating model

The browser has no backend, cookies, localStorage, analytics, remote fonts or outbound data calls. Case decisions are in memory and disappear on reload. CSV exports contain the current selected synthetic cohort. Download behavior can be limited by browser settings.

The optional Qlik builder is separate from the public demo. It reads credentials from environment variables, uses the official SDK and creates a new private app only with `--create`. It has no automatic publication or deletion step. Native permissions and Qlik licensing remain the user's responsibility. Never expose keys in public JavaScript.

For real data, add access design, retention, monitoring, secret management and tested operational procedures. This sample's public architecture is appropriate for synthetic data only.
