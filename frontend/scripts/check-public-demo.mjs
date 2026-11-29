import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
const base=path.resolve(import.meta.dirname,'../demo-data');
const manifest=JSON.parse(fs.readFileSync(path.join(base,'release.json')));
const names=fs.readdirSync(base,{recursive:true}).filter(n=>fs.statSync(path.join(base,n)).isFile()).map(n=>n.replaceAll('\\','/')).sort();
const expected=[...Object.keys(manifest.assets),'release.json'].sort();
if(JSON.stringify(names)!==JSON.stringify(expected))throw Error('Unapproved file in public package');
for(const [name,hash] of Object.entries(manifest.assets)){
 if(!/\.(json|csv)$/.test(name)||name.includes('..'))throw Error('Public text allowlist violation');
 const bytes=fs.readFileSync(path.join(base,name));if(bytes.length>1048576)throw Error('Public file exceeds review ceiling');
 if(crypto.createHash('sha256').update(bytes).digest('hex')!==hash)throw Error('Public asset identity changed: '+name);
 if(/(?:[a-z]:[\\/](?:Users|Projects)[\\/]|-----BEGIN .*PRIVATE KEY|ghp_[a-zA-Z0-9]{20,})/i.test(bytes.toString()))throw Error('Private content detected');
}
const snapshot=JSON.parse(fs.readFileSync(path.join(base,'__experimental__/studio/snapshot.json')));
if(snapshot.operational_alerts!==0||snapshot.patches.length!==3||snapshot.rgb_model_available)throw Error('Public operational or model contract violation');
for(const row of snapshot.patches){
 if(row.split!=='train')throw Error('Only selected TRAIN windows may be public');
 const p=JSON.parse(fs.readFileSync(path.join(base,'__experimental__/studio',row.id+'.json')));
 if(Object.keys(p.modes).join()!=='pair'||Object.keys(p.context).length||p.rgb_probabilities||p.legacy_rule)throw Error('Private data present');
 if(p.modes.pair.contributions.slice(3).some(a=>a.flat().some(x=>x!==null))||p.modes.pair.competitors.some(a=>a.flat().some(x=>x!==null)))throw Error('Unapproved evidence family present');
 if(!p.provenance.notice.includes('Contains modified Copernicus Sentinel data'))throw Error('Missing attribution');
}
const geo=JSON.parse(fs.readFileSync(path.join(base,'local/geo.json')));if(geo.districts.length||geo.aois.length)throw Error('Private administrative/sample geometry present');
console.log('Public demo allowlist, hashes, exclusions and TRAIN-only subset PASS ('+names.length+' files)');
