"""Rebuild curated outputs from the shipped raw files, without generator truth."""
import hashlib, json
from build_data import ROOT, SEED, SNAPSHOT, WEIGHTS, THRESHOLD, read_csv, write_csv, validate, score, dt

def build():
    accounts=read_csv(ROOT/'data/raw/accounts.csv'); merchants=read_csv(ROOT/'data/raw/merchants.csv')
    amap={a['AccountID']:a for a in accounts}; mids={m['MerchantID'] for m in merchants}
    if len(amap)!=len(accounts) or len(mids)!=len(merchants):raise ValueError('Duplicate dimension keys')
    raw=read_csv(ROOT/'data/raw/transactions.csv')
    valid,rejects,dups=validate(raw,set(amap),mids)
    scored=score(valid,amap)
    source_outcomes=read_csv(ROOT/'data/raw/outcomes.csv')
    outcomes={r['TransactionID']:r for r in source_outcomes}
    if len(outcomes)!=len(source_outcomes) or set(outcomes)!={r['TransactionID'] for r in valid}:raise ValueError('Outcome keys must match accepted transactions exactly')
    for r in scored:
        o=dict(outcomes[r['TransactionID']]);o.pop('TransactionID')
        for k in ['GrossLossCents','RecoveredCents','NetLossCents']:o[k]=int(o[k])
        if o['Outcome'] not in ('Pending','Fraud','Legitimate'):raise ValueError('Invalid outcome')
        if o['Outcome']=='Pending':
            if o['OutcomeAvailableUTC'] or any(o[k] for k in ['GrossLossCents','RecoveredCents','NetLossCents']):raise ValueError('Pending outcome cannot contain known loss')
        else:
            if not(dt(r['TimestampUTC'])<=dt(o['OutcomeAvailableUTC'])<=dt(SNAPSHOT)):raise ValueError('Outcome outside snapshot boundary')
        expected=r['AmountCents'] if o['Outcome']=='Fraud' and r['Decision']=='Approved' else 0
        if o['GrossLossCents']!=expected or not 0<=o['RecoveredCents']<=expected or o['NetLossCents']!=expected-o['RecoveredCents']:raise ValueError('Loss reconciliation failed')
        r.update(o)
    arrivals=[json.loads(l) for l in (ROOT/'data/raw/events.jsonl').read_text().splitlines() if l]
    arrivals.sort(key=lambda r:(r['ReceivedUTC'],r['TransactionID']))
    seen={};unique=[]
    for r in arrivals:
        if dt(r['ReceivedUTC'])<dt(r['TimestampUTC']):raise ValueError('Arrival before event time')
        base={k:v for k,v in r.items() if k!='ReceivedUTC'}
        if r['TransactionID'] in seen:
            if seen[r['TransactionID']]!=base:raise ValueError('Conflicting stream duplicate')
        else:
            checked,bad,_=validate([base],set(amap),mids)
            if bad:raise ValueError('Invalid stream event')
            seen[r['TransactionID']]=base;unique.append({**checked[0],'ReceivedUTC':r['ReceivedUTC']})
    events=score(unique,amap);byid={r['TransactionID']:r for r in events}
    stream=[{**byid[r['TransactionID']],'ReceivedUTC':r['ReceivedUTC']} for r in arrivals]
    audit={'RawRows':len(raw),'AcceptedRows':len(scored),'DuplicateRows':dups,'QuarantineRows':len(rejects),
           'CapturedCents':sum(r['AmountCents'] for r in scored if r['Decision']=='Approved'),
           'NetLossCents':sum(r['NetLossCents'] for r in scored),'Alerts':sum(r['AlertFlag'] for r in scored),
           'StreamArrivals':len(stream),'StreamUnique':len(unique)}
    for name,rows in [('transactions',scored),('accounts',accounts),('merchants',merchants),('quarantine',rejects),('audit',[{'AuditMetric':k,'AuditValue':v} for k,v in audit.items()]),('events',[{'Event'+k:v for k,v in r.items()} for r in events])]:
        write_csv(ROOT/f'data/curated/{name}.csv',rows)
    bundle={'meta':{'title':'Signal Harbor','seed':SEED,'snapshot':SNAPSHOT,'threshold':THRESHOLD,'weights':WEIGHTS,'audit':audit},
            'transactions':scored,'accounts':accounts,'merchants':merchants,'events':stream,'quarantine':rejects}
    (ROOT/'demo/data.js').write_text('window.SIGNAL_DATA='+json.dumps(bundle,separators=(',',':'))+';\n')
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT/'data').rglob('*')) if p.is_file() and p.name!='manifest.json'}
    (ROOT/'data/manifest.json').write_text(json.dumps({'seed':SEED,'snapshot':SNAPSHOT,'audit':audit,'sha256':hashes},indent=2)+'\n')
    return audit

if __name__=='__main__':print(json.dumps(build(),indent=2))
