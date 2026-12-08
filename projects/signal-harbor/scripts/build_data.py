"""Signal Harbor: deterministic synthetic payments, causal rules and audit trail.
Python standard library only. Run from any working directory.
"""
import csv, hashlib, json, random, statistics
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = 87121
SNAPSHOT = '2026-11-30T23:59:59Z'
WEIGHTS = {'Velocity': 30, 'NewDevice': 20, 'AmountSpike': 25, 'CrossBorder': 15, 'SharedDevice': 25}
THRESHOLD = 55

def dt(s):
    return datetime.strptime(s, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)

def stamp(t):
    return t.strftime('%Y-%m-%dT%H:%M:%SZ')

def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)

def read_csv(path):
    with path.open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))

def validate(raw, account_ids, merchant_ids):
    accepted, rejects, seen, duplicate_count = [], [], {}, 0
    for number, row in enumerate(raw, 2):
        try:
            r = dict(row)
            if not r['TransactionID']: raise ValueError('missing transaction ID')
            dt(r['TimestampUTC'])
            if r['AccountID'] not in account_ids: raise ValueError('unknown account')
            if r['MerchantID'] not in merchant_ids: raise ValueError('unknown merchant')
            r['AmountCents'] = int(r['AmountCents'])
            if r['AmountCents'] <= 0: raise ValueError('non-positive amount')
            if r['Channel'] not in ('Card present', 'Online', 'Wallet'): raise ValueError('unknown channel')
            if r['Decision'] not in ('Approved', 'Declined'): raise ValueError('unknown decision')
            if r['Currency'] != 'USD': raise ValueError('unsupported currency')
            key = r['TransactionID']
            if key in seen:
                if r != seen[key]: raise RuntimeError('Conflicting duplicate ID: ' + key)
                duplicate_count += 1; continue
            seen[key] = r; accepted.append(r)
        except (ValueError, KeyError) as e:
            rejects.append({'RowNumber': number, 'TransactionID': row.get('TransactionID', ''), 'Reason': str(e)})
    return sorted(accepted, key=lambda r: (r['TimestampUTC'], r['TransactionID'])), rejects, duplicate_count

def score(rows, accounts):
    """Each score uses only events already processed and <= its event time.
    Batch caller supplies event-time order. Replay caller supplies arrival order.
    All history includes attempts, including declines. No label is used here.
    """
    histories, devices, output = defaultdict(list), defaultdict(list), []
    for source in rows:
        r = dict(source); t = dt(r['TimestampUTC']); a = r['AccountID']; d = r['DeviceID']
        past = [p for p in histories[a] if dt(p['TimestampUTC']) <= t]
        prior_amounts = [p['AmountCents'] for p in past[-30:]]
        median = int(statistics.median(prior_amounts)) if prior_amounts else 0
        count = 1 + sum(0 <= (t-dt(p['TimestampUTC'])).total_seconds() <= 300 for p in past)
        shared = {p['AccountID'] for p in devices[d] if 0 <= (t-dt(p['TimestampUTC'])).total_seconds() <= 86400} | {a}
        flags = {'Velocity': int(count >= 4),
                 'NewDevice': int(bool(past) and d not in {p['DeviceID'] for p in past}),
                 'AmountSpike': int(len(prior_amounts) >= 5 and r['AmountCents'] > max(20000, 3*median)),
                 'CrossBorder': int(r['Country'] != accounts[a]['HomeCountry']),
                 'SharedDevice': int(len(shared) >= 3)}
        value = min(100, sum(flags[k]*WEIGHTS[k] for k in flags))
        r.update(flags); r.update({'RiskScore': value, 'AlertFlag': int(value >= THRESHOLD),
            'RiskBand': 'High' if value >= 75 else 'Review' if value >= THRESHOLD else 'Low',
            'Attempts5m': count, 'AccountsOnDevice24h': len(shared), 'PriorMedianCents': median,
            'HistoryCount': len(past), 'Reasons': ' | '.join(k for k, v in flags.items() if v) or 'No rule triggered',
            'Date': r['TimestampUTC'][:10], 'Month': r['TimestampUTC'][:7], 'HourUTC': t.hour})
        output.append(r); histories[a].append(dict(source)); devices[d].append(dict(source))
    return output

def generate():
    rng = random.Random(SEED)
    accounts = [{'AccountID': f'A{i:04}', 'HomeCountry': 'US', 'Region': ['Northeast','South','Midwest','West'][i%4],
                 'Segment': ['Everyday','Travel','Digital'][i%3]} for i in range(1,401)]
    names = ['Cedar Market','Aster Travel','Juniper Goods','Mosaic Digital','Harbor Transit','Pine Home']
    merchants = [{'MerchantID': f'M{i:03}', 'MerchantName': f'{names[(i-1)%6]} {1+(i-1)//6}',
                  'Sector': ['Grocery','Travel','Retail','Digital','Transport','Home'][(i-1)%6]} for i in range(1,31)]
    tx, truths = [], {}
    start = dt('2026-09-02T00:00:00Z')
    def add(t, a, amount, device=None, country='US', fraud=False, channel=None):
        key = f'TX{len(tx)+1:06}'
        tx.append({'TransactionID': key, 'TimestampUTC': stamp(t), 'AccountID': f'A{a:04}',
            'MerchantID': f'M{rng.randint(1,30):03}', 'DeviceID': device or f'D{a:04}',
            'Channel': channel or rng.choices(['Card present','Online','Wallet'],[4,4,2])[0],
            'Country': country, 'AmountCents': amount, 'Currency':'USD',
            'Decision': 'Declined' if rng.random() < (0.32 if fraud else 0.04) else 'Approved'})
        truths[key] = fraud
    for day in range(90):
        for _ in range(rng.randint(78,106)):
            a = rng.randint(1,400)
            add(start+timedelta(days=day,seconds=rng.randint(0,86399)), a,
                max(100,int(rng.lognormvariate(8.5,0.85))),
                device=f'NEW{a:04}-{day}' if rng.random()<0.035 else None,
                country=rng.choice(['CA','GB']) if rng.random()<0.05 else 'US', fraud=rng.random()<0.004)
        if day >= 12 and day%3 == 0:
            # A shared-device fraud ring. Not every event has enough evidence yet.
            t=start+timedelta(days=day,hours=3)
            for i in range(12):
                add(t+timedelta(seconds=i*25), 10+i%4, rng.randint(28000,110000),
                    device=f'RING-{day}', country='GB',fraud=True,channel='Online')
        if day >= 14 and day%7 == 0:
            # Genuine family travel can resemble a fraud burst: deliberate false positives.
            t=start+timedelta(days=day,hours=16)
            for i in range(8):
                add(t+timedelta(seconds=i*30), 100+i%3, rng.randint(21000,65000),
                    device=f'FAMILY-{day}',country='CA',channel='Wallet')
    raw = list(tx)+[dict(r) for r in tx[:10]]
    for i,(field,value) in enumerate([('AmountCents',-10),('AccountID','UNKNOWN'),('TimestampUTC','not-a-date'),('Currency','EUR'),('MerchantID','UNKNOWN')]):
        r=dict(tx[i]);r['TransactionID']=f'BAD{i+1}';r[field]=value;raw.append(r)
    rng.shuffle(raw)
    amap={a['AccountID']:a for a in accounts}
    valid,rejects,duplicates=validate(raw,set(amap),{m['MerchantID'] for m in merchants})
    scored=score(valid,amap)
    outcomes=[]
    for r in scored:
        known=dt(r['TimestampUTC'])+timedelta(days=7) <= dt(SNAPSHOT)
        fraud=truths[r['TransactionID']]
        label=('Fraud' if fraud else 'Legitimate') if known else 'Pending'
        gross=r['AmountCents'] if known and fraud and r['Decision']=='Approved' else 0
        recovered=int(gross*rng.choice([0,0,0.2,0.6]))
        o={'TransactionID':r['TransactionID'],'Outcome':label,
           'OutcomeAvailableUTC':stamp(dt(r['TimestampUTC'])+timedelta(days=7)) if known else '',
           'GrossLossCents':gross,'RecoveredCents':recovered,'NetLossCents':gross-recovered}
        outcomes.append(o);r.update({k:v for k,v in o.items() if k!='TransactionID'})
    # Independent arrival stream. No outcomes are included in this sample feed.
    arrivals=[];base=dt('2026-12-01T09:00:00Z')
    for i in range(180):
        attack=70<=i<110;a=20+i%4 if attack else rng.randint(1,400)
        t=base+timedelta(seconds=i*12)
        r={'TransactionID':f'EVT{i+1:05}','TimestampUTC':stamp(t),'AccountID':f'A{a:04}',
           'MerchantID':f'M{rng.randint(1,30):03}','DeviceID':'STREAM-RING' if attack else f'D{a:04}',
           'Channel':'Online' if attack else 'Card present','Country':'GB' if attack else 'US',
           'AmountCents':rng.randint(30000,80000) if attack else rng.randint(500,15000),'Currency':'USD',
           'Decision':'Declined' if attack and i%3==0 else 'Approved',
           'ReceivedUTC':stamp(t+timedelta(seconds=180 if i%17==0 else 2))}
        arrivals.append(r)
        if i%30==0:
            duplicate=dict(r);duplicate['ReceivedUTC']=stamp(dt(r['ReceivedUTC'])+timedelta(seconds=5));arrivals.append(duplicate)
    arrivals.sort(key=lambda r:(r['ReceivedUTC'],r['TransactionID']))
    seen=set();unique=[]
    for r in arrivals:
        if r['TransactionID'] not in seen: unique.append(r);seen.add(r['TransactionID'])
    replay_scored={r['TransactionID']:r for r in score(unique,amap)}
    stream=[]
    for r in arrivals:
        event=dict(replay_scored[r['TransactionID']]);event['ReceivedUTC']=r['ReceivedUTC'];stream.append(event)
    audit={'RawRows':len(raw),'AcceptedRows':len(scored),'DuplicateRows':duplicates,'QuarantineRows':len(rejects),
           'CapturedCents':sum(r['AmountCents'] for r in scored if r['Decision']=='Approved'),
           'NetLossCents':sum(r['NetLossCents'] for r in scored),'Alerts':sum(r['AlertFlag'] for r in scored),
           'StreamArrivals':len(stream),'StreamUnique':len(unique)}
    write_csv(ROOT/'data/raw/transactions.csv',raw)
    write_csv(ROOT/'data/raw/accounts.csv',accounts);write_csv(ROOT/'data/raw/merchants.csv',merchants)
    write_csv(ROOT/'data/raw/outcomes.csv',outcomes)
    write_csv(ROOT/'data/curated/transactions.csv',scored)
    write_csv(ROOT/'data/curated/accounts.csv',accounts);write_csv(ROOT/'data/curated/merchants.csv',merchants)
    write_csv(ROOT/'data/curated/quarantine.csv',rejects)
    write_csv(ROOT/'data/curated/audit.csv',[{'AuditMetric':k,'AuditValue':v} for k,v in audit.items()])
    write_csv(ROOT/'data/curated/events.csv',[{'Event'+k:v for k,v in r.items()} for r in stream if r['ReceivedUTC']==replay_scored[r['TransactionID']]['ReceivedUTC']])
    (ROOT/'data/raw/events.jsonl').write_text('\n'.join(json.dumps(r) for r in arrivals)+'\n')
    bundle={'meta':{'title':'Signal Harbor','seed':SEED,'snapshot':SNAPSHOT,'threshold':THRESHOLD,
        'weights':WEIGHTS,'audit':audit},'transactions':scored,'accounts':accounts,'merchants':merchants,
        'events':stream,'quarantine':rejects}
    (ROOT/'demo/data.js').write_text('window.SIGNAL_DATA='+json.dumps(bundle,separators=(',',':'))+';\n')
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT/'data').rglob('*')) if p.is_file()}
    (ROOT/'data/manifest.json').write_text(json.dumps({'seed':SEED,'snapshot':SNAPSHOT,'audit':audit,'sha256':hashes},indent=2)+'\n')
    print(json.dumps(audit,indent=2))

if __name__=='__main__':generate()
