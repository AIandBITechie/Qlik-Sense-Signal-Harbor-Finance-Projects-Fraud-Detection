# Master expressions

`vThreshold` starts at 55. Currency measures divide integer cents by 100. Qlik null ratios display as a dash.

## Payment attempts

```qlik
Count(DISTINCT TransactionID)
```

## Approved payment volume

```qlik
Sum({<Decision={'Approved'}>} AmountCents)/100
```

## Confirmed net loss

```qlik
Sum(NetLossCents)/100
```

## Confirmed gross loss

```qlik
Sum(GrossLossCents)/100
```

## Recovered funds

```qlik
Sum(RecoveredCents)/100
```

## Flagged transactions

```qlik
Count({<RiskScore={">=$(vThreshold)"}>} DISTINCT TransactionID)
```

## Flagged known fraud

```qlik
Count({<Outcome={'Fraud'},RiskScore={">=$(vThreshold)"}>} DISTINCT TransactionID)
```

## Flagged legitimate

```qlik
Count({<Outcome={'Legitimate'},RiskScore={">=$(vThreshold)"}>} DISTINCT TransactionID)
```

## Missed known fraud

```qlik
Count({<Outcome={'Fraud'},RiskScore={"<$(vThreshold)"}>} DISTINCT TransactionID)
```

## Unflagged legitimate

```qlik
Count({<Outcome={'Legitimate'},RiskScore={"<$(vThreshold)"}>} DISTINCT TransactionID)
```

## Pending outcomes

```qlik
Count({<Outcome={'Pending'}>} DISTINCT TransactionID)
```

## Precision on known outcomes

```qlik
Count({<Outcome={'Fraud'},RiskScore={">=$(vThreshold)"}>} DISTINCT TransactionID)/Count({<Outcome={'Fraud','Legitimate'},RiskScore={">=$(vThreshold)"}>} DISTINCT TransactionID)
```

## Recall on known fraud

```qlik
Count({<Outcome={'Fraud'},RiskScore={">=$(vThreshold)"}>} DISTINCT TransactionID)/Count({<Outcome={'Fraud'}>} DISTINCT TransactionID)
```

## Maximum risk score

```qlik
Max(RiskScore)
```

## Attempted payment value

```qlik
Sum(AmountCents)/100
```

## Distinct devices

```qlik
Count(DISTINCT DeviceID)
```

## Distinct accounts

```qlik
Count(DISTINCT AccountID)
```

## New-device signals

```qlik
Sum(NewDevice)
```

## Velocity signals

```qlik
Sum(Velocity)
```

## Shared-device signals

```qlik
Sum(SharedDevice)
```

## Amount-spike signals

```qlik
Sum(AmountSpike)
```

## Cross-border signals

```qlik
Sum(CrossBorder)
```

## Unique replay events

```qlik
Count(DISTINCT EventTransactionID)
```

## Flagged replay events

```qlik
Count({<EventRiskScore={">=55"}>} DISTINCT EventTransactionID)
```
