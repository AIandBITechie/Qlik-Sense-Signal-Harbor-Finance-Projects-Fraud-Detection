"""Generate Qlik source, master measures, sheet definitions and review assets."""
import csv,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'qlik'

MEASURES={
 'attempts':('Payment attempts','Count(DISTINCT TransactionID)','integer'),
 'approved':('Approved payment volume',"Sum({<Decision={'Approved'}>} AmountCents)/100",'money'),
 'netloss':('Confirmed net loss','Sum(NetLossCents)/100','money'),
 'grossloss':('Confirmed gross loss','Sum(GrossLossCents)/100','money'),
 'recoveries':('Recovered funds','Sum(RecoveredCents)/100','money'),
 'alerts':('Flagged transactions','Count({<RiskScore={">=$(vThreshold)"}>} DISTINCT TransactionID)','integer'),
 'tp':('Flagged known fraud','Count({<Outcome={\'Fraud\'},RiskScore={">=$(vThreshold)"}>} DISTINCT TransactionID)','integer'),
 'fp':('Flagged legitimate','Count({<Outcome={\'Legitimate\'},RiskScore={">=$(vThreshold)"}>} DISTINCT TransactionID)','integer'),
 'fn':('Missed known fraud','Count({<Outcome={\'Fraud\'},RiskScore={"<$(vThreshold)"}>} DISTINCT TransactionID)','integer'),
 'tn':('Unflagged legitimate','Count({<Outcome={\'Legitimate\'},RiskScore={"<$(vThreshold)"}>} DISTINCT TransactionID)','integer'),
 'pending':('Pending outcomes',"Count({<Outcome={'Pending'}>} DISTINCT TransactionID)",'integer'),
 'precision':('Precision on known outcomes','Count({<Outcome={\'Fraud\'},RiskScore={">=$(vThreshold)"}>} DISTINCT TransactionID)/Count({<Outcome={\'Fraud\',\'Legitimate\'},RiskScore={">=$(vThreshold)"}>} DISTINCT TransactionID)','percent'),
 'recall':('Recall on known fraud','Count({<Outcome={\'Fraud\'},RiskScore={">=$(vThreshold)"}>} DISTINCT TransactionID)/Count({<Outcome={\'Fraud\'}>} DISTINCT TransactionID)','percent'),
 'risk':('Maximum risk score','Max(RiskScore)','integer'),
 'amount':('Attempted payment value','Sum(AmountCents)/100','money'),
 'devices':('Distinct devices','Count(DISTINCT DeviceID)','integer'),
 'accounts':('Distinct accounts','Count(DISTINCT AccountID)','integer'),
 'newdevice':('New-device signals','Sum(NewDevice)','integer'),
 'velocity':('Velocity signals','Sum(Velocity)','integer'),
 'shared':('Shared-device signals','Sum(SharedDevice)','integer'),
 'spike':('Amount-spike signals','Sum(AmountSpike)','integer'),
 'border':('Cross-border signals','Sum(CrossBorder)','integer'),
 'events':('Unique replay events','Count(DISTINCT EventTransactionID)','integer'),
 'eventalerts':('Flagged replay events','Count({<EventRiskScore={">=55"}>} DISTINCT EventTransactionID)','integer')}

def fmt(kind):return {'qType':'M' if kind=='money' else 'R' if kind=='percent' else 'I','qFmt':'$#,##0.00;-$#,##0.00' if kind=='money' else '0.0%' if kind=='percent' else '#,##0','qDec':'.','qThou':','}

def build():
    OUT.mkdir(exist_ok=True)
    files=[('TransactionsSource','transactions'),('Accounts','accounts'),('Merchants','merchants'),('ReplayEvents','events'),('IngestionAudit','audit'),('Quarantine','quarantine')]
    common="""// Signal Harbor - Qlik Sense Projects #01
// Generated source. Currency USD, source timestamps UTC. No credentials.
SET ThousandSep=',';
SET DecimalSep='.';
SET MoneyThousandSep=',';
SET MoneyDecimalSep='.';
SET MoneyFormat='$#,##0.00;-$#,##0.00';
SET DateFormat='YYYY-MM-DD';
SET TimestampFormat='YYYY-MM-DDThh:mm:ssZ';
SET vThreshold=55;
"""
    transform="""
// History features were computed causally in Python. Recalculate score in Qlik.
Transactions:
NoConcatenate LOAD *,
 RangeMin(100,30*Velocity+20*NewDevice+25*AmountSpike+15*CrossBorder+25*SharedDevice) as QlikRiskScore,
 Date(Date#([Date],'YYYY-MM-DD')) as PaymentDate,
 Timestamp(Timestamp#(TimestampUTC,'YYYY-MM-DDThh:mm:ssZ')) as PaymentTimestamp
Resident TransactionsSource;
DROP TABLE TransactionsSource;
// QlikRiskScore must equal RiskScore for every row. Keep both for reconciliation.
// Fact/Account association only AccountID; Fact/Merchant association only MerchantID.
// Replay, audit and quarantine are deliberately disconnected global tables.
"""
    load=common+"\n// Replace this with the data connection path shown in your tenant.\nSET vDataPath='lib://DataFiles';\n"
    inline=common
    for table,name in files:
        text=(ROOT/f'data/curated/{name}.csv').read_text()
        # Prefix quarantine fields so TransactionID never links rejected rows into the fact.
        if name=='quarantine':
            lines=text.splitlines();lines[0]=','.join('Quarantine'+k for k in lines[0].split(','));text='\n'.join(lines)+'\n'
            load+=f"\n{table}:\nLOAD RowNumber as QuarantineRowNumber, TransactionID as QuarantineTransactionID, Reason as QuarantineReason FROM [$(vDataPath)/{name}.csv] (txt, utf8, embedded labels, delimiter is ',', msq);\n"
        else:load+=f"\n{table}:\nLOAD * FROM [$(vDataPath)/{name}.csv] (txt, utf8, embedded labels, delimiter is ',', msq);\n"
        if ']' in text:raise ValueError('Inline data delimiter needs escaping')
        inline+=f"\n{table}:\nLOAD * INLINE [\n{text}] (delimiter is ',', msq);\n"
    (OUT/'load.qvs').write_text(load+transform)
    (OUT/'inline-load.qvs').write_text(inline+transform)
    master=[{'qInfo':{'qId':'sh-measure-'+k,'qType':'measure'},'qMeasure':{'qLabel':v[0],'qDef':v[1],'qGrouping':'N','qNumFormat':fmt(v[2])},'qMetaDef':{'title':v[0],'description':'Signal Harbor metric contract; USD where applicable','tags':['Signal Harbor']}} for k,v in MEASURES.items()]
    (OUT/'master-measures.json').write_text(json.dumps(master,indent=2))
    # Six native objects per sheet. Simple built-in objects, no paid extensions.
    plans=[
      ('finance','Finance overview','Payment volume is not revenue. Pending outcomes are excluded from loss.',[
        ('kpi','Approved volume',[],['approved']),('kpi','Confirmed net loss',[],['netloss']),
        ('linechart','Daily approved volume and loss',['PaymentDate'],['approved','netloss']),('barchart','Approved volume by channel',['Channel'],['approved']),
        ('barchart','Recoveries by region',['Region'],['recoveries']),('table','Payment ledger',['TransactionID','PaymentDate','Channel','Decision','Outcome'],['amount','risk'])]),
      ('fraud','Fraud center','Baseline vThreshold=55. A signal is not a confirmed fraud verdict.',[
        ('kpi','Alerts',[],['alerts']),('kpi','Precision',[],['precision']),('kpi','Recall',[],['recall']),('kpi','Pending',[],['pending']),
        ('barchart','Alerts by risk band',['RiskBand'],['alerts']),('table','Alert evidence',['TransactionID','AccountID','Reasons','Outcome'],['risk','amount'])]),
      ('cases','Investigation desk','Native analysis is read-only. Browser practice notes are not written back to Qlik.',[
        ('kpi','Flagged known fraud',[],['tp']),('kpi','Flagged legitimate',[],['fp']),('barchart','Alert workload by channel',['Channel'],['alerts']),
        ('barchart','Alert workload by region',['Region'],['alerts']),('barchart','Alert workload by merchant',['MerchantName'],['alerts']),
        ('table','Case evidence - select RiskBand Review and High',['TransactionID','AccountID','DeviceID','Reasons','Outcome'],['risk','amount'])]),
      ('policy','Detection lab','Use the Variables panel to change vThreshold. Known outcomes only for precision/recall.',[
        ('kpi','True positives',[],['tp']),('kpi','False positives',[],['fp']),('kpi','False negatives',[],['fn']),('kpi','True negatives',[],['tn']),
        ('barchart','Score distribution',['RiskScore'],['attempts']),('table','Outcome trade-offs',['Outcome'],['alerts','attempts','precision','recall'])]),
      ('devices','Device connections','Retrospective links across selection; score uses causal 24-hour history.',[
        ('kpi','Devices',[],['devices']),('kpi','Accounts',[],['accounts']),('barchart','Accounts by device',['DeviceID'],['accounts']),
        ('barchart','Device alerts',['DeviceID'],['alerts']),('barchart','Shared-device signals by channel',['Channel'],['shared']),
        ('table','Device relationships',['DeviceID','AccountID','TransactionID','Country'],['risk','amount'])]),
      ('stream','Event snapshot','Independent static deduplicated replay dataset, not a streaming Qlik app.',[
        ('kpi','Unique events',[],['events']),('kpi','Flagged events',[],['eventalerts']),('barchart','Events by channel',['EventChannel'],['events']),
        ('barchart','Events by device',['EventDeviceID'],['events']),('barchart','Events by score',['EventRiskScore'],['events']),
        ('table','Arrival evidence',['EventTransactionID','EventTimestampUTC','EventReceivedUTC','EventDeviceID'],['events'])]),
      ('trust','Data trust','Audit and quarantine tables are global and disconnected from payment selections.',[
        ('kpi','Accepted attempts',[],['attempts']),('kpi','Pending outcomes',[],['pending']),('barchart','Known vs pending',['Outcome'],['attempts']),
        ('barchart','Rules: cross-border by month',['Month'],['border']),('barchart','Rules: velocity by month',['Month'],['velocity']),
        ('table','Validation audit',['AuditMetric'],[]) ]),
      ('merchant','Merchant performance','Explore exposure by business sector; fictional businesses only.',[
        ('kpi','Approved volume',[],['approved']),('kpi','Recovered funds',[],['recoveries']),('barchart','Volume by sector',['Sector'],['approved']),
        ('barchart','Net loss by sector',['Sector'],['netloss']),('barchart','Alerts by sector',['Sector'],['alerts']),
        ('table','Merchant scorecard',['MerchantName','Sector'],['approved','netloss','alerts'])])]
    objects=[];sheets=[];catalog=[]
    for rank,(sid,title,description,charts) in enumerate(plans):
        cells=[]
        for index,(kind,label,dimensions,measures) in enumerate(charts):
            oid=f'sh-{sid}-{index+1}'
            dims=[{'qDef':{'qFieldDefs':[d],'qFieldLabels':[d],'qSortCriterias':[{'qSortByAscii':1}]},'qNullSuppression':False} for d in dimensions]
            meas=[{'qDef':{'qDef':MEASURES[m][1],'qLabel':MEASURES[m][0],'qNumFormat':fmt(MEASURES[m][2])}} for m in measures]
            if sid=='trust' and index==5:meas=[{'qDef':{'qDef':'Sum(AuditValue)','qLabel':'Audit value','qNumFormat':fmt('integer')}}]
            obj={'qInfo':{'qId':oid,'qType':kind},'visualization':kind,'title':label,'showTitles':True,
              'qHyperCubeDef':{'qDimensions':dims,'qMeasures':meas,'qMode':'S','qSuppressZero':False,
                'qInterColumnSortOrder':list(range(len(dims)+len(meas))),
                'qInitialDataFetch':[{'qTop':0,'qLeft':0,'qWidth':len(dims)+len(meas),'qHeight':min(100,10000//max(1,len(dims)+len(meas)))}]}}
            if kind=='barchart':obj.update({'orientation':'horizontal','color':{'auto':True}})
            objects.append(obj)
            col=(index%2)*12;row=(index//2)*4
            cells.append({'name':oid,'type':kind,'col':col,'row':row,'colspan':12,'rowspan':4,
              'bounds':{'x':col/24*100,'y':row/12*100,'width':50,'height':100/3}})
            catalog.append({'Sheet':title,'Object':oid,'Type':kind,'Title':label,'Dimensions':' | '.join(dimensions),'Expressions':' | '.join(m['qDef']['qDef'] for m in meas)})
        sheets.append({'qInfo':{'qId':'sh-sheet-'+sid,'qType':'sheet'},'qMetaDef':{'title':title,'description':description},
            'rank':rank,'columns':24,'rows':12,'cells':cells,'qChildListDef':{'qData':{'title':'/title'}}})
    (OUT/'app-objects.json').write_text(json.dumps({'sheets':sheets,'objects':objects},indent=2))
    with (OUT/'sheet-catalog.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(catalog[0]));w.writeheader();w.writerows(catalog)
    (OUT/'expressions.md').write_text('# Master expressions\n\n`vThreshold` starts at 55. Currency measures divide integer cents by 100. Qlik null ratios display as a dash.\n\n'+'\n\n'.join(f'## {v[0]}\n\n```qlik\n{v[1]}\n```' for v in MEASURES.values())+'\n')
    print(f'{len(sheets)} sheets, {len(objects)} visualizations, {len(master)} master measures')

if __name__=='__main__':build()
