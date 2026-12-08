# Signal Harbor: the Friday operations review

Signal Harbor is a fictional US payment platform serving small merchants. Every Friday, finance and fraud operations compare notes. Finance can see loss developing in the ledger, but the fraud team sees a long list of isolated alerts. Neither view explains the whole story.

This week, the questions are practical:

- How much payment value was approved, and how much known fraud loss remains after recovery?
- Which alerts deserve investigation first, and what evidence triggered them?
- Are several accounts using the same device because of fraud, or because a legitimate family shares a device?
- What happens to analyst workload when the review threshold changes?
- Can duplicate and delayed event deliveries distort the incident view?

## Stakeholders and decisions

| Person | Question | Project view |
|---|---|---|
| Finance lead | What loss can we confirm today? | Finance overview / merchant performance |
| Fraud analyst | What happened before this payment? | Case evidence / device connections |
| Fraud manager | What do we miss at the current policy? | Detection lab |
| Data engineer | Did the load silently lose or duplicate data? | Data trust / tests |
| BI developer | How should the Qlik model associate? | Qlik scripts / sheet catalog |

## Requirements and acceptance criteria

1. One accepted row per transaction ID. Raw count must reconcile to accepted, duplicate and rejected rows.
2. Every financial metric must have a documented grain, currency and outcome boundary.
3. Fraud rules may use only information observable before or at the transaction; outcome labels are attached later.
4. Unknown outcomes must not count as legitimate observations in accuracy metrics.
5. Changing the threshold must change review workload and the confusion matrix consistently.
6. Investigators must be able to inspect exact feature values and prior account activity.
7. Browser case decisions must be clearly identified as practice, with no implied production writeback.
8. Event totals must deduplicate delivery IDs; late events must remain visible.
9. A new learner must be able to rebuild data and follow a native Qlik setup path.
10. Public consumption must remain possible without a Qlik account.

## What is intentionally outside scope

No real payment authorization, customer blocking, SAR filing, AML decision, credit decision, external enrichment, model training service or real financial loss prediction is performed. No claim is made that these rules meet a regulatory requirement. The project demonstrates analytics engineering and investigation design, using fictional activity.

## A useful conclusion

The default threshold is conservative and misses many known fraud cases. That is an intentional teaching point: an attractive precision figure is not enough. Explain workload, recall, false positives, pending outcomes and the cost of missing fraud together. Do not market this baseline as a production fraud model.
