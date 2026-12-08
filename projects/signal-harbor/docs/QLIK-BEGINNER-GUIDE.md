# Build your first Signal Harbor Qlik Sense app

You can explore the browser companion for free without Qlik. Follow this guide only when you have access to Qlik Cloud Analytics. A Qlik trial is time-limited; nothing in this package signs you up or creates a paid resource automatically.

## 1. Understand what you are importing

The browser dashboard is a separate demonstration. The native Qlik assets are source files, not an importable `.qvf` archive. A `.qvf` must be created and exported by Qlik. Choose the manual route below, or the optional builder in step 7.

Keep the first app private. The entire supplied dataset is fictional, but a future replacement dataset might not be.

## 2. Create an empty analytics app and upload data

Sign into your own Qlik tenant. In the Analytics activity center, create a new analytics app named **Signal Harbor | Qlik Sense Signal Harbor Finance Projects (Fraud Detection)** in your personal space. UI wording can vary by tenant.

Upload these six files from `data/curated/`: `transactions.csv`, `accounts.csv`, `merchants.csv`, `events.csv`, `audit.csv`, `quarantine.csv`. Qlik supports [loading uploaded data files](https://help.qlik.com/en-US/cloud-services/Subsystems/Hub/Content/Sense_Hub/LoadData/adding-data-datafiles.htm).

## 3. Load the application model

Open Data load editor and paste `qlik/load.qvs`. Find `SET vDataPath='lib://DataFiles';` near the top. Use the file connection picker to inspect the exact path in your tenant. If the files are in a named space or folder, change this one path to the path Qlik shows. Do not invent a tenant path.

Run **Load data**. If a file is not found, confirm the upload location and path. If the files load twice, remove any auto-generated Data manager sections before running this script; use one loading method.

Alternative: paste `qlik/inline-load.qvs`. It contains the complete synthetic data and needs no uploaded files. Use it **instead of**, not in addition to, `load.qvs`. It is convenient for a demo but large inline scripts are not the preferred production ingestion pattern.

## 4. Inspect associations

Open Data model viewer. Expect:

```text
Accounts --AccountID-- Transactions --MerchantID-- Merchants

ReplayEvents     IngestionAudit     Quarantine
(disconnected global tables with separate field names)
```

No synthetic key should be required. Each dimension has one unique key. Quarantine fields are renamed so rejected transaction IDs do not associate with accepted payments. Replay fields all start with `Event`.

The payment fact includes the precomputed historical features and `RiskScore`. The load script independently calculates `QlikRiskScore`. Create a temporary KPI:

```qlik
Sum(If(RiskScore<>QlikRiskScore,1,0))
```

It should show zero. `PaymentDate` and `PaymentTimestamp` are parsed explicitly from UTC text for native charts.

## 5. Build the sheets with native objects

Use `qlik/sheet-catalog.csv` as the chart-by-chart recipe. It lists each sheet, object type, title, dimensions and exact measure expressions. `qlik/expressions.md` contains copyable master expressions.

Start with Finance overview:

1. Create a sheet and enter edit mode.
2. Add a KPI. Use `Sum({<Decision={'Approved'}>} AmountCents)/100` and format as USD.
3. Add a KPI with `Sum(NetLossCents)/100`.
4. Add a line chart with dimension `PaymentDate` and measures for approved volume and net loss.
5. Add a bar chart with dimension `Channel` and approved-volume measure.
6. Add a region recovery chart and a payment ledger using the catalog.
7. Add optional filter panes for `Month`, `Region`, `Channel` and `Outcome`. Remember that filtering Outcome changes evaluation denominators.

Continue through Fraud center, Investigation desk, Detection lab, Device connections, Event snapshot, Data trust and Merchant performance. The provided JSON defines 48 built-in objects in eight sheets. The manual route is useful if a tenant version changes a chart property.

In a table, sort score descending when triaging. Select `RiskBand=Review` and `High` for the baseline case queue. Native investigations are read-only; browser case notes are a separate practice simulation, not a Qlik writeback extension.

## 6. Test the selections and policy

Clear all selections. Expect 8,680 attempts, $751,973.69 approved volume, $112,101.94 net loss and 91 alerts at the baseline 55.

Use the Variables panel to change `vThreshold` from 55 to 40. The alert measures use dollar-sign expansion; the score itself does not change. The precomputed `RiskBand` stays tied to the baseline 55. Return `vThreshold` to 55 afterward.

Select a region and channel. Confirm the finance totals and transaction table change together. Clear selections before comparing to reference totals. Event and global audit charts should remain independent.

The event sheet is a **static snapshot** of the replay's 180 deduplicated unique events. It does not animate or stream. A production refresh path is described in [Architecture](ARCHITECTURE.md).

## 7. Optional: create all sheets with the app builder

This route uses the official `@qlik/api` SDK. It creates a **new private app** each time `--create` is supplied and never overwrites an existing app. Repeated execution creates duplicates; inspect a partial app before rerunning.

First run the offline check from the project root:

```sh
node qlik/create-app.mjs
```

To use native creation, install dependencies inside `qlik/`:

```sh
cd qlik
npm install
```

Set `QLIK_HOST` to your own tenant hostname without `https://`. Provide `QLIK_API_KEY` through your local terminal's secure environment or secret manager. Do not paste a key into source files, screenshots, this chat or browser JavaScript. API-key availability depends on tenant administration; use the manual path if it is unavailable. This package does not create keys or request additional tenant permissions.

Then run:

```sh
node create-app.mjs --create
```

The builder uploads only the bundled fictional inline data and object definitions. It checks reload success, transaction count, net-loss cents, score reconciliation and object calculation errors, then prints the private app link. It does not publish the app or delete a partially created app. Clear the key from your environment after use.

The SDK flow follows Qlik's [create-app example](https://qlik.dev/toolkits/qlik-api/examples/create-app/) and [sheet object model](https://qlik.dev/toolkits/qlik-api/guides/app-sheet-list-objects/). **The builder has been checked offline, not executed against a tenant.** Visual verification remains necessary even if its checks pass.

## 8. Native acceptance checklist

- Reload log contains no failure; all expected tables and field types are present.
- No unexpected synthetic keys or circular references.
- Reference totals match with selections clear and threshold 55.
- Every native sheet opens; KPI, bar, line and table objects render legibly.
- Chart expressions have no errors; dates sort chronologically.
- Threshold and associative selection behavior match the metric contract.
- Event/audit charts remain global; pending outcomes are not treated as legitimate.
- Inspect desktop and mobile layouts in the actual Qlik client.

Only then export the app to `.qvf` through Qlik and attach it to a release. Qlik documents [uploading exported apps](https://help.qlik.com/en-US/cloud-services/Subsystems/Hub/Content/Sense_Hub/Apps/uploading-apps.htm). Public native sharing requires appropriate licensing and tenant configuration; do not assume GitHub Pages can host a Qlik Engine app.
