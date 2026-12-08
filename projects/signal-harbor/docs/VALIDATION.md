# Validation record — review edition

Checked locally on 8 December 2026. No Qlik tenant or production financial system was used.

## Automated checks

- 16 Python tests passed: row reconciliation, uniqueness, financial identity, outcome cutoff, rule/threshold consistency, identical and conflicting duplicates, invalid currency, causal prefix invariance, label exclusion, window boundaries, cold start, late-event history, data hashes, dimension references and native sheet bounds/references.
- 8 Node tests passed: independent confusion-matrix fixture, empty denominator handling, full-cohort totals, conjunctive filters, threshold monotonicity for alert counts/true positives, stream deduplication, event-time windows and CSV quoting/formula protection.
- A full seeded rebuild reproduced identical raw, curated, manifest and browser-data bytes.
- JavaScript syntax checks passed for the browser app, metrics module and native builder.
- Offline native-source check validated 8 sheets, 48 visualizations and 24 master measures. This is structural validation, not Qlik execution.

## Browser checks

All eight views opened in the local browser. Desktop content width was 1,583 pixels and mobile content width 416 pixels; document width matched content width on all checked mobile views. Wide transaction tables scroll within their containers.

Verified interactions:

- November + South selection showed 732 attempts, with changed financial totals.
- Clear selections restored the complete 8,680-transaction cohort.
- `TX001805` opened with $843.42, score 85, the expected four signals and prior account evidence.
- A practice case decision was saved to the local session and did not change ground truth.
- Threshold 40 showed 360 alerts, 73.2% precision, 76.4% recall and 24.0 illustrative review hours.
- After 105 replay arrivals: 101 unique events, 4 duplicate deliveries, 6 late arrivals and 73.1% flagged share in the current window; the incident callout appeared.
- Search narrowed the queue to one matching transaction; a missing ID produced a clear empty state.
- Threshold 100 produced zero alerts and an unknown precision denominator without an error.
- Global views hid the payment filters and labeled their independent scope.
- No browser console errors appeared in the tested session.

Screenshots: [desktop](screenshots/desktop.jpg), [mobile](screenshots/mobile.jpg), [replay](screenshots/replay.jpg).

## Limits of verification

Native Qlik reload, Qlik expressions, actual chart rendering, tenant permissions, SDK authentication, `.qvf` export and native mobile layouts remain untested. The builder and manual walkthrough are supplied to perform those checks in a real Qlik environment. No valid `.qvf` is claimed in this review package.

The CSV serialization is unit-tested. A browser download was not requested during this review because a prior download permission had been declined in this session. No alternate download route was used. The portable HTML has bundled assets checked locally; its underlying dashboard was tested over local HTTP, not via a file URL.

Synthetic accuracy results are descriptive only. No out-of-time production validation, performance load test, accessibility certification or financial/compliance certification is claimed.
