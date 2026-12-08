# Qlik Sense Signal Harbor Finance Projects (Fraud Detection) — Signal Harbor

**A finance and fraud operations lab by Mohith Reddy.**

“Payment volume is healthy. Why are losses rising—and why is the review queue still missing so much?”

That is the question behind Signal Harbor, a fictional payment platform. Its finance lead needs a defensible view of exposure. Its fraud analysts need evidence they can act on. This project follows a payment from raw records through validation, historical signals, an associative Qlik model and an investigation workflow.

**[Explore the live interactive demo](https://aiandbitechie.github.io/Qlik-Sense-Signal-Harbor-Finance-Projects-Fraud-Detection/)** · **[Browse the GitHub project](https://github.com/AIandBITechie/Qlik-Sense-Signal-Harbor-Finance-Projects-Fraud-Detection)**

![Signal Harbor finance dashboard](docs/screenshots/desktop.jpg)

## Try it first

Open **[Signal-Harbor-Interactive-Demo.html](Signal-Harbor-Interactive-Demo.html)** in a modern desktop browser. It contains the data and assets in one file, with no installation or internet dependency. If your browser limits local files, serve the demo:

```sh
python3 -m http.server 8774 --bind 127.0.0.1 --directory demo
```

Open `http://127.0.0.1:8774`. Stop the server with Ctrl+C when finished.

The browser companion has eight views: **Finance overview, Fraud center, Case workbench, Detection lab, Device connections, Event replay, Data trust and Project walkthrough.** It includes selection filters, transaction evidence, simulated case notes, CSV export, a threshold sandbox and accelerated event playback. It is custom browser software, not an embedded Qlik Engine session.

## The native Qlik package

The `qlik/` directory contains **8 native sheet definitions, 48 built-in visualization definitions, 24 master measures, a CSV load script, a self-contained inline load script and an optional app creation tool**. The native sheets cover finance, fraud, investigations, policy, devices, events, data trust and merchant performance.

These are editable application sources, **not a fabricated `.qvf` file**. The optional builder creates a new private app in a Qlik Cloud tenant, loads data, creates objects and checks key totals. A real Qlik engine is required to produce and export a valid `.qvf`. Native reload, expressions and chart rendering have not yet been executed in Qlik.

Start with the [Qlik beginner guide](docs/QLIK-BEGINNER-GUIDE.md). No account or cloud capacity is needed for the browser demo or local data pipeline.

## What makes this more than a dashboard

- Reproducible synthetic source data with a fixed seed; no real customer data or external dataset licensing dependency.
- A raw-to-curated Python pipeline that rejects invalid rows and fails on conflicting duplicate IDs.
- Explainable fraud rules based on **past information**, with delayed outcome labels kept out of scoring.
- Financial measures stored as integer cents and reconciled at transaction grain.
- An explicit demonstration of false positives, missed fraud, pending labels and policy trade-offs.
- A replay that handles duplicate deliveries and late events without rewriting past scores.
- Qlik load scripts, associative model design, expressions and repeatable app-building assets.
- Beginner instructions, validation evidence, metric definitions and deployment guidance.

## The sample in numbers

| Item | Value |
|---|---:|
| Payment period | 2 Sep–30 Nov 2026, UTC |
| Snapshot | 30 Nov 2026, 23:59:59 UTC |
| Raw payment rows | 8,695 |
| Accepted unique transactions | 8,680 |
| Identical duplicates removed | 10 |
| Invalid rows quarantined | 5 |
| Fictional accounts / merchants | 400 / 30 |
| Approved payment volume | $751,973.69 |
| Confirmed gross loss / recoveries | $138,312.61 / $26,210.67 |
| Confirmed net loss | $112,101.94 |
| Pending outcomes | 685 |
| Event replay | 186 arrivals / 180 unique events |

The sample deliberately contains an unusually high concentration of fraud patterns so they are easy to investigate. **It is not representative of a real payment portfolio.** Payment volume is not company revenue. Pending losses are unknown, not proven zero.

## A five-minute guided review

1. Start on **Finance overview** with all selections clear. Reconcile gross loss minus recoveries to net loss.
2. Open **Fraud center**. The baseline score of 55 produces 91 alerts, with 58 known fraud cases, 28 known legitimate cases and 5 pending outcomes.
3. In **Case workbench**, open `TX001805`. Inspect each signal and the prior account history. Save an “Investigating” decision; it affects only this browser session.
4. In **Detection lab**, compare thresholds 55 and 40. The conservative baseline misses many fraud cases. A lower threshold catches more but increases workload. This is a lesson, not a claimed model improvement.
5. In **Device connections**, compare a `RING-` device with a `FAMILY-` device. Shared hardware alone is not a verdict.
6. In **Event replay**, step through 90–120 arrivals. Watch the five-minute alert cluster, duplicate count and late-event count.

## Rebuild and verify

Requirements: Python 3.9+; Node.js 22+ for JavaScript tests and the optional Qlik builder. No Python packages are needed.

```sh
python3 scripts/build_all.py
python3 -m unittest discover -s tests -v
node --test tests/metrics.test.cjs
node qlik/create-app.mjs
```

The last command is an **offline check only**. It does not contact Qlik. If you change raw files rather than regenerate them, use:

```sh
python3 scripts/pipeline.py
python3 scripts/build_qlik.py
python3 scripts/package_demo.py
```

Do not regenerate source data after making manual raw-file edits unless you intend to replace them with the seeded sample.

## Find your way around

| Path | Purpose |
|---|---|
| `data/raw/` | Transactions, dimensions, delayed outcomes and arrival JSONL |
| `data/curated/` | Validated and scored data ready for Qlik |
| `data/manifest.json` | Counts, snapshot and SHA-256 hashes |
| `scripts/` | Generator, pipeline, replay producer and package builders |
| `demo/` | Buildless interactive dashboard; future GitHub Pages source |
| `qlik/` | Native app source, expressions, chart catalog and creation tool |
| `tests/` | Data, causal scoring, financial and browser metric tests |
| `docs/` | Beginner guide, contracts, architecture and validation |

Read the [business brief](docs/BUSINESS-BRIEF.md), [architecture](docs/ARCHITECTURE.md), [metric contract](docs/METRIC-CONTRACT.md), [data dictionary](docs/DATA-DICTIONARY.md), [rule card](docs/DETECTION-RULE-CARD.md), [validation record](docs/VALIDATION.md) and [publication plan](docs/PUBLISHING.md).

## Cost and access

The browser demo, generated data and code are free under the [MIT license](LICENSE). Qlik is proprietary; native access requires an appropriate subscription or eligible trial. Qlik currently advertises a [30-day trial](https://www.qlik.com/us/trial/qlik-cloud-analytics). This project does not activate one and does not assume permanent free Qlik hosting. [Official source notes](docs/SOURCES.md) explain the native features used.

No paid API, tracker, payment network, database service or credentials are required for the public companion. Do not put tenant API keys into the demo or a public repository.
