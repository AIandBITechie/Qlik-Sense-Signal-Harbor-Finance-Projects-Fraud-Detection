# Official references and provenance

Reviewed on 8 December 2026. Qlik UI labels, licensing and SDK releases can change; verify tenant-specific behavior when deploying.

| Official source | How this project uses it |
|---|---|
| [Qlik Cloud trial](https://www.qlik.com/us/trial/qlik-cloud-analytics) | Explains the currently advertised 30-day trial; no permanent-free native-hosting promise |
| [Uploaded data files](https://help.qlik.com/en-US/cloud-services/Subsystems/Hub/Content/Sense_Hub/LoadData/adding-data-datafiles.htm) | Manual CSV loading workflow |
| [Uploading exported apps](https://help.qlik.com/en-US/cloud-services/Subsystems/Hub/Content/Sense_Hub/Apps/uploading-apps.htm) | Distinguishes native `.qvf` export/import from this source package |
| [Create an analytics app](https://qlik.dev/toolkits/qlik-api/examples/create-app/) | Official SDK create, set-script, reload and evaluate flow |
| [App sheet list](https://www.qlik.dev/toolkits/qlik-api/examples/app-sheet-list/) | Node API-key host configuration and QIX session pattern |
| [Sheets and objects](https://qlik.dev/toolkits/qlik-api/guides/app-sheet-list-objects/) | Sheet cells reference visualization objects by ID |
| [Sense client objects](https://qlik.dev/apis/javascript/sense-client-objects/) | Sheet metadata and object property conventions |
| [Reloading apps](https://help.qlik.com/en-US/cloud-services/Subsystems/Hub/Content/Sense_Hub/Apps/reloading-apps-cloud-hub.htm) | Distinguishes scheduled snapshot refresh from streaming |
| [Inline loads](https://help.qlik.com/en-US/cloud-services/Subsystems/Hub/Content/Sense_Hub/Scripting/inline-loads-qs.htm) | Inline data, delimiter and quote handling |
| [QIX master measures](https://www.qlik.dev/apis/json-rpc/qix/doc/) | Native master-measure properties |
| [Official SDK package](https://www.npmjs.com/package/@qlik/api) | Optional builder pins version 2.32.0, verified through the npm registry |

All business requirements, merchant names, transactions, rule definitions and explanatory prose in this package are original synthetic case-study materials. No external customer dataset, real transaction feed or proprietary fraud model was copied. External links are references, not runtime dependencies of the demo.
