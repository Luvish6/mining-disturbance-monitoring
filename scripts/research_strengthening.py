"""Bounded cached research comparison. Freeze first; never modifies the application."""
import argparse,csv,json,subprocess,time
from datetime import datetime
from pathlib import Path
import numpy as np
from scipy.ndimage import label
from scipy.stats import spearmanr
from src.phase25.dataset import sha
from src.phase25.research_strengthening import fit_quality,revised,match_water_records
from src.phase25.investigation import combine
from src.phase25.external_cohort import ROOT as EXTERNAL,ORIGINAL,local_guards,table,save
from scripts.investigation_dataset import load_sources
from scripts.external_cohort_build import files
from scripts.external_context_evaluation import overlap,stats
from scripts.investigation_portal import filtered

OUT=Path('outputs/phase25/experiments/research-strengthening-v1')
CODE=Path('src/phase25/research_strengthening.py')
METHODS=['equal','physical','adaptive','agriculture','reliability','combined']


def verify_method_hash(expected):
    """Accept only Git LF/Windows CRLF identity; all substantive edits fail closed."""
    import hashlib
    raw=CODE.read_bytes();lf=raw.replace(b'\r\n',b'\n')
    candidates=[raw,lf,lf.replace(b'\n',b'\r\n')]
    # PowerShell here-strings can preserve LF internally but append one CRLF.
    if lf.endswith(b'\n'):candidates.append(lf[:-1]+b'\r\n')
    if not any(hashlib.sha256(b).hexdigest()==expected for b in candidates):
        raise ValueError('Frozen method changed')


def freeze():
    local_guards();_,data=load_sources()
    fit=fit_quality([(d['row'],d['v']) for d in data if d['row']['split']=='train'])
    spec=dict(version='research-strengthening/1',baseline_commit=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip(),module_sha256=sha(CODE),train_statistics=fit,thresholds=[40,60,80],primary_threshold=60,minimum_cells=4,minimum_coverage=.6,methods=METHODS,selection='NO promotion on exposed VAL/external cohort; no accuracy labels; parameters fixed by physics and TRAIN statistics',geographic_evaluation='Existing exposed cohorts only; no untouched compatible cohort cached',temporal='Pair never reads follow-up values; retrospective explicitly separate',unknowns=['SAR layover/shadow: no look geometry/QA; slope alone not a correction','Rainfall/SAR soil moisture: no field measurements','IndiaSAT annual/future-correction lineage: diagnostic only','Subseason fluctuation is not demonstrated crop periodicity'],source_hashes={str(p):sha(p) for p in [ORIGINAL/'integrity.json',EXTERNAL/'integrity-complete.json',Path('outputs/phase22b_maus_frozen/split.json')]})
    save(OUT/'frozen-protocol.json',spec)
    print(json.dumps(dict(protocol_sha256=sha(OUT/'frozen-protocol.json'),statistics=fit)))


def load_rows():
    _,data=load_sources();result=[]
    for d in data:
        r=d['row'];p=next(p for p in json.loads((ORIGINAL/'manifest.json').read_bytes())['patches'] if p['patch_id']==r['patch_id'])
        result.append((dict(id=r['patch_id'],cohort='original',split=r['split'],group=r['group_id'],context='development'),d['v'],json.loads((ORIGINAL/p['folder']/'studio.json').read_bytes())))
    _,valid=files('.')
    if not valid:raise ValueError('External source integrity')
    manifest=json.loads((EXTERNAL/'manifest.json').read_bytes());bands=json.loads((EXTERNAL/'acquisition.json').read_bytes())['accepted'][0]['bands']
    roster={s['id']:s for s in json.loads((EXTERNAL/'plan.json').read_bytes())['sites']}
    for r in manifest['patches']:
        folder=EXTERNAL/r['folder'];p=json.loads((folder/'studio.json').read_bytes())
        result.append((dict(id=r['patch_id'],cohort='external',split='external',group=r['group_id'],context=roster[r['patch_id']]['role']),dict(zip(bands,np.load(folder/'features.npz')['features'])),p))
    return result


def clean(x):
    if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
    if isinstance(x,list):return [clean(v) for v in x]
    if isinstance(x,(np.floating,float)) and not np.isfinite(x):return None
    if isinstance(x,np.generic):return x.item()
    return x


def run():
    start=time.perf_counter();local_guards();spec=json.loads((OUT/'frozen-protocol.json').read_bytes())
    verify_method_hash(spec['module_sha256'])
    for p,h in spec['source_hashes'].items():
        if sha(p)!=h:raise ValueError('Frozen source changed')
    dest=OUT/'analysis-v2';dest.mkdir(exist_ok=False);cfg=json.loads((ORIGINAL/'config.json').read_bytes());fit=spec['train_statistics'];rows=[]
    for base,v,data in load_rows():
        for mode in ['pair','retrospective']:
            p=data['modes'][mode];parts=dict(values=np.asarray(p['contributions'],float),valid=np.asarray(p['valid'],bool),competitors=np.asarray(p['competitors'],float))
            for threshold in spec['thresholds']:
                zs={m:combine(parts,cfg[m+'_weights'] if m in ['equal','physical'] else cfg['adaptive_weights'][mode],threshold) for m in ['equal','physical','adaptive']}
                for method in ['agriculture','reliability','combined']:
                    zs[method]=revised(parts,cfg['adaptive_weights'][mode],v,fit,mode,threshold,reliability=method in ['reliability','combined'],penalty=method in ['agriculture','combined'])
                common=np.logical_and.reduce([np.isfinite(z['score']) for z in zs.values()]);common_masks={m:filtered(dict(z,candidate=z['candidate']&common)) for m,z in zs.items()};baseline=common_masks['adaptive'];valid=int(common.sum())
                for method,z in zs.items():
                    full=filtered(z);mask=common_masks[method];ov=overlap(mask,baseline);good=common & np.isfinite(zs['adaptive']['score']);rho=spearmanr(z['score'][good],zs['adaptive']['score'][good]).statistic if good.sum()>2 and np.std(z['score'][good])>0 and np.std(zs['adaptive']['score'][good])>0 else None
                    diag=z.get('diagnostics');base_valid=int(np.isfinite(zs['adaptive']['score']).sum());native_valid=int(np.isfinite(z['score']).sum());n=int(mask.sum())
                    r=dict(**base,mode=mode,method=method,threshold=threshold,baseline_valid_cells=base_valid,method_valid_cells=native_valid,common_valid_cells=valid,common_valid_ha=valid*.09,candidate_cells=n,candidate_ha=n*.09,candidate_valid_pct=100*n/valid if valid else None,clusters=int(label(mask)[1]),full_candidate_ha=int(full.sum())*.09,abstained_cells=base_valid-native_valid,retained_baseline_cells=int((mask&baseline).sum()),new_candidate_cells=int((mask&~baseline).sum()),baseline_jaccard=ov['jaccard'],score_spearman=rho,**{'score_'+k:x for k,x in stats(z['score'],common).items()})
                    r.update({k:None for k in ['crop_known_cells','subseason_supported_cells','recovery_supported_cells','penalty_median','recovery_median','bare_persistence_median']})
                    if diag:
                        r.update(crop_known_cells=int((common&diag['crop_known']).sum()),subseason_supported_cells=int((common&diag['subseason_known']).sum()),recovery_supported_cells=int((common&np.isfinite(diag['recovery'])).sum()),penalty_median=stats(diag['penalty'],common)['median'],recovery_median=stats(diag['recovery'],common)['median'],bare_persistence_median=stats(diag['bare_persistence'],common)['median'])
                    rows.append(clean(r))
    table(dest/'site-comparison.csv',rows);summary=[]
    for cohort,split,context in sorted({(r['cohort'],r['split'],r['context']) for r in rows}):
        for mode in ['pair','retrospective']:
            for method in METHODS:
                for t in spec['thresholds']:
                    rr=[r for r in rows if (r['cohort'],r['split'],r['context'],r['mode'],r['method'],r['threshold'])==(cohort,split,context,mode,method,t)]
                    valid=sum(r['common_valid_cells'] for r in rr);candidate=sum(r['candidate_cells'] for r in rr)
                    summary.append(dict(cohort=cohort,split=split,context=context,mode=mode,method=method,threshold=t,patches=len(rr),groups=len({r['group'] for r in rr}),common_valid_cells=valid,candidate_ha=candidate*.09,candidate_valid_pct=candidate/valid*100 if valid else None,clusters=sum(r['clusters'] for r in rr),abstained_cells=sum(r['abstained_cells'] for r in rr),full_candidate_ha=sum(r['full_candidate_ha'] for r in rr),site_candidate_pct_sd=float(np.std([r['candidate_valid_pct'] for r in rr if r['candidate_valid_pct'] is not None],ddof=1)) if sum(r['candidate_valid_pct'] is not None for r in rr)>1 else None))
    table(dest/'context-comparison.csv',clean(summary));groups=[]
    for key in sorted({(r['cohort'],r['split'],r['group'],r['mode'],r['method']) for r in rows}):
        rr=[r for r in rows if (r['cohort'],r['split'],r['group'],r['mode'],r['method'])==key and r['threshold']==60];valid=sum(r['common_valid_cells'] for r in rr)
        groups.append(dict(zip(['cohort','split','group','mode','method'],key),patches=len(rr),valid_cells=valid,candidate_ha=sum(r['candidate_ha'] for r in rr),candidate_pct=100*sum(r['candidate_cells'] for r in rr)/valid if valid else None))
    table(dest/'group-comparison.csv',groups)
    # Baseline replay must exactly reproduce archived native support, not silently change it.
    old=list(csv.DictReader(Path('outputs/phase25/experiments/external-context-evaluation-v1/site_sensitivity.csv').open()))
    expected={(r['id'],r['mode'],r['weighting'],int(r['threshold'])):float(r['candidate_ha']) for r in old if r['ablation']=='none'}
    for r in rows:
        if r['cohort']=='external' and r['method'] in ['equal','physical','adaptive']:
            if abs(r['full_candidate_ha']-expected[r['id'],r['mode'],r['method'],r['threshold']])>1e-8:raise ValueError('Baseline replay mismatch')
    figure(summary,dest)
    save(dest/'results.json',dict(independent_mining_accuracy=None,operational_alerts=0,attribution='UNKNOWN',promotion=False,reason='No independent change labels or untouched evaluation cohort; suppression is not specificity',protocol_sha256=sha(OUT/'frozen-protocol.json'),runtime_seconds=time.perf_counter()-start,rows=len(rows),network_requests=0,test_payload_access=False,baseline_reproduction='PASS',source_hashes=spec['source_hashes'],outputs={p.name:sha(p) for p in dest.iterdir() if p.is_file()}))
    print(json.dumps(dict(rows=len(rows),runtime_seconds=time.perf_counter()-start,output=str(dest))))


def figure(summary,dest):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    fig,axs=plt.subplots(1,2,figsize=(12,4.2),layout='constrained')
    colors=['#888888','#b49869','#346b70','#b96a43','#72923b','#694e7c']
    for ax,mode in zip(axs,['pair','retrospective']):
        contexts=['mining-context','agriculture-context','built-context','stable-context']
        contexts=sorted({r['context'] for r in summary if r['cohort']=='external'})
        for i,m in enumerate(METHODS):
            vals=[next(r['candidate_valid_pct'] for r in summary if r['cohort']=='external' and r['mode']==mode and r['method']==m and r['context']==c and r['threshold']==60) for c in contexts]
            ax.bar(np.arange(len(contexts))+(i-2.5)*.12,vals,width=.115,label=m,color=colors[i])
        ax.set(title=mode+' / matched common support',ylabel='Candidate area / valid area (%)',xticks=np.arange(len(contexts)),xticklabels=contexts);ax.tick_params(axis='x',rotation=15);ax.grid(axis='y',alpha=.15)
    axs[0].legend(ncol=2,fontsize=8);fig.suptitle('Exposed sampling contexts: suppression and trade-offs, NOT accuracy');fig.savefig(dest/'context-comparison.png',dpi=240);fig.savefig(dest/'context-comparison.svg');plt.close(fig)
    fig,axs=plt.subplots(1,2,figsize=(10,4),layout='constrained')
    for ax,context in zip(axs,['agriculture_context','mining_context']):
        for i,m in enumerate(METHODS):
            rr=[r for r in summary if r['cohort']=='external' and r['context']==context and r['mode']=='retrospective' and r['method']==m];ax.plot([r['threshold'] for r in rr],[r['candidate_valid_pct'] for r in rr],label=m,color=colors[i],marker='o')
        ax.set(title=context+' context (retrospective)',xlabel='Unchanged evidence threshold',ylabel='Candidate / common valid area (%)');ax.grid(alpha=.15)
    axs[0].legend(fontsize=8);fig.savefig(dest/'threshold-tradeoff.png',dpi=240);plt.close(fig)


def water():
    """Offline exact station/date qualification. No correlation on unrelated observations."""
    import pandas as pd
    src=OUT/'sources';receipt=json.loads((src/'transfer.json').read_bytes())
    for r in receipt['records']:
        if r.get('accepted') and sha(src/r['file'])!=r['sha256']:raise ValueError('Water source changed')
    d=pd.read_csv(src/'cpcb-meghalaya-2021-2025.csv');q=pd.read_csv(src/'cwc-meghalaya-discharge-2021-2025.csv')
    points={f['properties']['station']:f['geometry']['coordinates'] for f in json.loads(Path('outputs/phase12a_river/stations.geojson').read_bytes())['features']}
    names={'Lukha-Khaddum-4315':'LUKHA RIVER AT KHADDUM','Lukha-Sunapur-3376':'LUKHA RIVER AT SUNAPUR (TRIBUTARY OF LUNAR)','Myntdu-Mihmyntdu-4316':'MYNTDU RIVER AT MIHMYNTDU','Myntdu-Leshka-3379':'MYNTDU RIVER AT LESHKA JAYANTIA HILLS'}
    rows=[]
    for station,name in names.items():
        lon,lat=points[station];allrows=match_water_records(d.to_dict('records'),name,lon,lat,datetime(2021,1,1),datetime(2026,1,1));period=[]
        for start,end in [(datetime(2023,11,1),datetime(2024,4,1)),(datetime(2024,11,1),datetime(2025,4,1))]:period.extend(match_water_records(d.to_dict('records'),name,lon,lat,start,end))
        for field,unit in [('Potential of Hydrogen (pH)','dimensionless'),('Dissolved oxygen (mg/L)','mg/L'),('Sulphate (mg/L)','mg/L'),('Total Dissolved Solids (mg/L)','mg/L')]:
            vals=pd.to_numeric(pd.Series([r[field] for r in allrows]),errors='coerce').dropna();dates=sorted(r['Data Acquisition Time'] for r in allrows)
            rows.append(dict(station=station,longitude=lon,latitude=lat,parameter=field,unit=unit,matched_station_rows=len(allrows),numeric_rows=len(vals),missing_rows=len(allrows)-len(vals),actual_year=2021,study_period_rows=len(period),same_date_satellite_pairs=0,association=None,status='OUT_OF_STUDY_PERIOD',pH_is_not_NDTI=True))
    dest=OUT/'water';dest.mkdir(exist_ok=False);table(dest/'station-eligibility.csv',rows)
    dt=pd.to_datetime(d['Data Acquisition Time'],format='%d-%m-%Y %H:%M');qt=pd.to_datetime(q['Data Acquisition Time'],format='%d-%m-%Y %H:%M')
    save(dest/'qualification.json',dict(cpcb_rows=len(d),cpcb_actual_first_date=str(dt.min()),cpcb_actual_last_date=str(dt.max()),advertised_period='2021-2025',target_station_rows=sum(r['matched_station_rows'] for r in rows if r['parameter']=='Potential of Hydrogen (pH)'),study_period_rows=0,cwc_rows=len(q),cwc_stations=sorted(q.Station.unique().tolist()),cwc_rivers=sorted(q.River.unique().tolist()),cwc_date_range=[str(qt.min()),str(qt.max())],eligible_discharge_stations=0,association_sample_size=0,correlation=None,reason='CPCB actual dates only2021; CWC Balat/Umngi is a different river; Meghalaya satellite support insufficient',rights='Portal Other(Open) is not a verified redistribution license; raw files private',sources_receipt_sha256=sha(src/'transfer.json'),station_geometry_sha256=sha(Path('outputs/phase12a_river/stations.geojson'))))
    print(json.dumps(json.loads((dest/'qualification.json').read_bytes())))


def present():
    """Saved-result-only tables/figures. No scoring or parameter changes."""
    import pandas as pd
    src=OUT/'analysis-v2';dest=OUT/'presentation';dest.mkdir(exist_ok=False)
    summary=pd.read_csv(src/'context-comparison.csv').to_dict('records');site=pd.read_csv(src/'site-comparison.csv')
    figure(summary,dest);native=[]
    for r in summary:
        rr=site[(site.cohort==r['cohort'])&(site['split']==r['split'])&(site.context==r['context'])&(site['mode']==r['mode'])&(site.method==r['method'])&(site.threshold==r['threshold'])]
        n=int(rr.method_valid_cells.sum());base=int(rr.baseline_valid_cells.sum())
        native.append(dict(cohort=r['cohort'],split=r['split'],context=r['context'],mode=r['mode'],method=r['method'],threshold=r['threshold'],baseline_valid_cells=base,method_valid_cells=n,coverage_retained_pct=100*n/base if base else None,native_candidate_ha=r['full_candidate_ha'],native_candidate_valid_pct=100*r['full_candidate_ha']/(n*.09) if n else None,all_method_common_cells=r['common_valid_cells'],common_candidate_ha=r['candidate_ha'],common_candidate_valid_pct=r['candidate_valid_pct'],abstained_cells=r['abstained_cells']))
    table(dest/'support-and-area.csv',clean(native))
    import matplotlib.pyplot as plt
    fig,axs=plt.subplots(1,2,figsize=(10,4),layout='constrained')
    contexts=['agriculture_context','mining_context','built_context','stable_hypothesis']
    for ax,mode in zip(axs,['pair','retrospective']):
        for m,offset,color in [('adaptive',-.18,'#346b70'),('agriculture',.18,'#b96a43')]:
            rows=[next(r for r in native if r['cohort']=='external' and r['mode']==mode and r['method']==m and r['context']==c and r['threshold']==60) for c in contexts]
            ax.bar(np.arange(4)+offset,[r['native_candidate_valid_pct'] for r in rows],width=.34,label=m,color=color)
        ax.set(title=mode+' / unchanged full valid support',ylabel='Candidate / valid area (%)',xticks=np.arange(4),xticklabels=['Agriculture','Mining','Built','Stable hypothesis']);ax.tick_params(axis='x',rotation=15);ax.grid(axis='y',alpha=.15)
    axs[0].legend();fig.suptitle('Continuous attenuation: context trade-offs, not verified class accuracy');fig.savefig(dest/'attenuation-full-support.png',dpi=240);fig.savefig(dest/'attenuation-full-support.svg');plt.close(fig)
    save(dest/'receipt.json',dict(source_result_sha256=sha(src/'results.json'),source_table_sha256=sha(src/'site-comparison.csv'),protocol_sha256=sha(OUT/'frozen-protocol.json'),module_sha256=sha(CODE),runner_sha256=sha(Path(__file__)),rescored=False,fit=False,promoted=False,notes='First CSV export attempt retained under analysis; analysis-v2 completed. Presentation corrects context-name plot lookup using saved values only.',outputs={p.name:sha(p) for p in dest.iterdir() if p.is_file()}))
    print(json.dumps(dict(output=str(dest),rows=len(native),rescored=False)))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['freeze','run','water','present']);a=p.parse_args();{'freeze':freeze,'run':run,'water':water,'present':present}[a.action]()
