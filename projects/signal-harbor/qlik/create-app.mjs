/** Optional native Qlik builder. Default is offline validation, never deployment.
 * Creates a NEW app only when --create is supplied. Does not modify existing apps.
 * Credentials stay in environment variables and are never saved or printed.
 */
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const dir=path.dirname(fileURLToPath(import.meta.url));
const definitions=JSON.parse(await fs.readFile(path.join(dir,'app-objects.json'),'utf8'));
const master=JSON.parse(await fs.readFile(path.join(dir,'master-measures.json'),'utf8'));
const script=await fs.readFile(path.join(dir,'inline-load.qvs'),'utf8');
const manifest=JSON.parse(await fs.readFile(path.join(dir,'../data/manifest.json'),'utf8'));
const ids=[...definitions.objects,...definitions.sheets,...master].map(x=>x.qInfo.qId);
if(new Set(ids).size!==ids.length)throw new Error('Duplicate Qlik object IDs');
for(const sheet of definitions.sheets)for(const c of sheet.cells){if(!definitions.objects.some(o=>o.qInfo.qId===c.name))throw new Error('Broken sheet reference');}
console.log(`Validated ${definitions.sheets.length} sheet definitions, ${definitions.objects.length} charts and ${master.length} master measures locally.`);
if(!process.argv.includes('--create')){console.log('Offline check only. Nothing sent to Qlik. See QLIK-BEGINNER-GUIDE.md for creation.');process.exit(0);}
const host=process.env.QLIK_HOST,apiKey=process.env.QLIK_API_KEY;
if(!host||!apiKey||!/^([a-zA-Z0-9-]+\.)+qlikcloud\.com$/.test(host))throw new Error('Set QLIK_HOST to your tenant hostname (without https://) and QLIK_API_KEY in your local environment.');
const {apps,auth,qix}=await import('@qlik/api');
auth.setDefaultHostConfig({host,authType:'apikey',apiKey});
let session,appId;
try{
  const {data}=await apps.createApp({attributes:{name:'Signal Harbor | Qlik Sense Signal Harbor Finance Projects (Fraud Detection)',description:'Synthetic finance and fraud operations learning project. Native validation required before sharing.'}});
  appId=data.attributes?.id;if(!appId)throw new Error('Qlik did not return an app ID');
  console.log('Created new private app:',appId);
  session=qix.openAppSession({appId});const app=await session.getDoc();
  await app.setScript(script);
  const loaded=await app.doReload();if(!loaded)throw new Error('Reload failed. Inspect the new app load log.');
  for(const measure of master)await app.createMeasure(measure);
  for(const object of definitions.objects)await app.createObject(object);
  for(const sheet of definitions.sheets)await app.createObject(sheet);
  await app.doSave();
  const count=Number(await app.evaluate('Count(DISTINCT TransactionID)'));
  const net=Number(await app.evaluate('Sum(NetLossCents)'));
  const mismatch=Number(await app.evaluate('Sum(If(RiskScore<>QlikRiskScore,1,0))'));
  if(count!==manifest.audit.AcceptedRows||net!==manifest.audit.NetLossCents||mismatch!==0)throw new Error('Native reconciliation failed. Keep this app private and inspect the load.');
  for(const definition of definitions.objects){const object=await app.getObject(definition.qInfo.qId);const layout=await object.getLayout();if(layout.qHyperCube?.qError?.qErrorCode)throw new Error('Chart expression error: '+definition.qInfo.qId);}
  console.log('Native totals reconciled. Open and visually check all sheets before sharing:');
  console.log(`https://${host}/sense/app/${appId}`);
  console.log('The app remains private. Export a .qvf using Qlik only after validating it.');
}catch(error){console.error('App setup did not complete:',error.message?.replaceAll(apiKey,'[redacted]'));if(appId)console.error('New app retained for inspection:',appId);process.exitCode=1;}
finally{if(session)await session.close();}
