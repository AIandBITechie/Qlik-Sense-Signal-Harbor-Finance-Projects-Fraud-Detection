# Metric contract

All amounts are USD integer cents in files. Displays divide by 100; rounded display values must not be used to reconcile cents. All timestamps and date boundaries are UTC. The transaction fact has one row per accepted transaction ID, including approved and declined attempts.

| Metric | Exact definition | Important boundary |
|---|---|---|
| Attempts | Count of accepted unique TransactionID | Includes declines |
| Attempted value | Sum AmountCents | Not actual cash or revenue |
| Approved volume | Sum AmountCents where Decision=Approved | Not company revenue or settled cash |
| Gross confirmed loss | Amount of approved payments with mature Outcome=Fraud | Pending and declines excluded |
| Recovered funds | Synthetic known recoveries for those losses | Always between zero and gross loss |
| Confirmed net loss | GrossLossCents − RecoveredCents | Reconciles for every row |
| Baseline alerts | RiskScore ≥55 | Includes pending outcomes and declines |
| True positives | Alert and Outcome=Fraud | Known outcomes only |
| False positives | Alert and Outcome=Legitimate | Known outcomes only |
| False negatives | No alert and Outcome=Fraud | Known outcomes only |
| True negatives | No alert and Outcome=Legitimate | Known outcomes only |
| Precision | TP / (TP+FP) | Empty denominator is unknown |
| Recall | TP / (TP+FN) | Empty denominator is unknown |
| False positive rate | FP / (FP+TN) | Not FP / alerts |
| Review hours | All selected alerts × 4 / 60 | Illustrative four-minute assumption |
| Event alert share | Unique flagged events / unique events within five-minute window | Event time, current max observed timestamp |

## Outcome maturity

Outcomes become available seven days after the payment in this synthetic story. At the 30 Nov 2026 23:59:59 UTC snapshot, later outcomes remain `Pending`, with an empty availability timestamp. Their loss fields use zero as an aggregation placeholder, **not a statement that their eventual loss is zero**. Every finance view therefore shows or explains pending coverage.

Fraud outcomes include declined attempts, so precision and recall evaluate attempted fraud detection. Financial loss counts only approved fraud. These denominators must not be mixed.

## Selection behavior

- Browser finance, fraud, cases, detection and device views share month, account region and channel selections.
- Browser event replay, data trust and guide are global and hide the payment filters.
- Browser threshold changes apply only to Detection lab; the operational baseline remains 55 elsewhere.
- Qlik uses its native associative selection state. `vThreshold` is an app variable used by alert measures across sheets. `RiskBand` remains a fixed baseline label. Clear selections before reconciliation.
- Qlik events, audit and quarantine tables have no associations to the transaction model. Payment selections do not filter them.
- Rule counts overlap; never sum them to obtain a distinct alert count.

## Full-cohort checks

8,680 attempts; 8,244 approved; attempted value $839,753.68; approved volume $751,973.69.

Gross loss $138,312.61 − recoveries $26,210.67 = net loss $112,101.94.

At score ≥55: 91 alerts = 58 known fraud + 28 known legitimate + 5 pending. There are 260 missed known fraud cases and 7,649 unflagged legitimate cases. Precision is 67.44%; recall is 18.24%. 685 outcomes are pending overall.

These synthetic results describe the supplied sample only.
