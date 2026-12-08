import csv,hashlib,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from build_data import validate,score,read_csv,dt,WEIGHTS

class PipelineTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.rows=read_csv(ROOT/'data/curated/transactions.csv');cls.manifest=json.loads((ROOT/'data/manifest.json').read_text())
 def sample(self,**changes):
  r={'TransactionID':'X','TimestampUTC':'2026-11-01T12:00:00Z','AccountID':'A','MerchantID':'M','DeviceID':'D','AmountCents':5000,'Country':'US','Currency':'USD','Channel':'Online','Decision':'Approved'};r.update(changes);return r
 def test_row_reconciliation(self):
  a=self.manifest['audit'];self.assertEqual(a['RawRows'],a['AcceptedRows']+a['DuplicateRows']+a['QuarantineRows'])
 def test_primary_key(self):self.assertEqual(len(self.rows),len({r['TransactionID'] for r in self.rows}))
 def test_integer_money_and_loss_identity(self):
  for r in self.rows:
   gross=int(r['GrossLossCents']);rec=int(r['RecoveredCents']);net=int(r['NetLossCents'])
   self.assertEqual(gross-rec,net);self.assertGreaterEqual(rec,0);self.assertLessEqual(rec,gross)
   self.assertEqual(gross,int(r['AmountCents']) if r['Outcome']=='Fraud' and r['Decision']=='Approved' else 0)
 def test_pending_outcomes_no_future_labels(self):
  for r in self.rows:
   if r['Outcome']=='Pending':self.assertEqual(r['OutcomeAvailableUTC'],'');self.assertEqual(int(r['GrossLossCents']),0)
   else:self.assertLessEqual(dt(r['OutcomeAvailableUTC']),dt(self.manifest['snapshot']))
 def test_weights_and_threshold_boundary(self):
  for r in self.rows:
   self.assertEqual(int(r['RiskScore']),min(100,sum(int(r[k])*v for k,v in WEIGHTS.items())))
   self.assertEqual(int(r['AlertFlag']),int(int(r['RiskScore'])>=55))
 def test_duplicate_not_double_counted(self):
  r=self.sample();v,q,d=validate([r,r],{'A'},{'M'});self.assertEqual((len(v),len(q),d),(1,0,1))
 def test_conflicting_duplicate_fails(self):
  with self.assertRaises(RuntimeError):validate([self.sample(),self.sample(AmountCents=6000)],{'A'},{'M'})
 def test_invalid_currency_quarantined(self):
  v,q,d=validate([self.sample(Currency='EUR')],{'A'},{'M'});self.assertEqual(len(q),1);self.assertFalse(v)
 def test_causal_prefix_invariance(self):
  rows=[self.sample(TransactionID=str(i),TimestampUTC=f'2026-11-01T12:0{i}:00Z') for i in range(6)]
  a={'A':{'HomeCountry':'US'}};self.assertEqual(score(rows[:3],a),score(rows,a)[:3])
 def test_label_not_used_in_score(self):
  r=self.sample();a={'A':{'HomeCountry':'US'}}
  self.assertEqual(score([r],a)[0]['RiskScore'],score([{**r,'Outcome':'Fraud'}],a)[0]['RiskScore'])
 def test_velocity_window_inclusive(self):
  rows=[self.sample(TransactionID=str(i),TimestampUTC=t) for i,t in enumerate(['2026-11-01T12:00:00Z','2026-11-01T12:01:00Z','2026-11-01T12:02:00Z','2026-11-01T12:05:00Z','2026-11-01T12:10:01Z'])]
  scored=score(rows,{'A':{'HomeCountry':'US'}});self.assertEqual(scored[3]['Velocity'],1);self.assertEqual(scored[4]['Velocity'],0)
 def test_new_device_warmup(self):
  scored=score([self.sample(TransactionID='1'),self.sample(TransactionID='2',DeviceID='D2')],{'A':{'HomeCountry':'US'}})
  self.assertEqual(scored[0]['NewDevice'],0);self.assertEqual(scored[1]['NewDevice'],1)
 def test_late_event_excludes_future_event_history(self):
  a={'A':{'HomeCountry':'US'}};rows=[self.sample(TransactionID='1',TimestampUTC='2026-11-01T13:00:00Z'),self.sample(TransactionID='2',TimestampUTC='2026-11-01T12:00:00Z',DeviceID='OLD')]
  self.assertEqual(score(rows,a)[1]['HistoryCount'],0)
 def test_source_hashes(self):
  for file,sha in self.manifest['sha256'].items():self.assertEqual(hashlib.sha256((ROOT/file).read_bytes()).hexdigest(),sha,file)
 def test_dimensions_no_orphans(self):
  accounts={r['AccountID'] for r in read_csv(ROOT/'data/curated/accounts.csv')};merchants={r['MerchantID'] for r in read_csv(ROOT/'data/curated/merchants.csv')}
  self.assertTrue(all(r['AccountID'] in accounts and r['MerchantID'] in merchants for r in self.rows))
 def test_sheet_references_and_bounds(self):
  app=json.loads((ROOT/'qlik/app-objects.json').read_text());ids={o['qInfo']['qId'] for o in app['objects']}
  self.assertEqual(len(ids),48);self.assertEqual(len(app['sheets']),8)
  for s in app['sheets']:
   for c in s['cells']:
    self.assertIn(c['name'],ids);self.assertLessEqual(c['col']+c['colspan'],s['columns']);self.assertLessEqual(c['row']+c['rowspan'],s['rows'])

if __name__=='__main__':unittest.main()
