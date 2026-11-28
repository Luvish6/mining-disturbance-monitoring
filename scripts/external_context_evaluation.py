"""Offline frozen-cohort sensitivity analysis; no calibration or independent accuracy."""
import json,csv,time
from pathlib import Path
import numpy as np
from scipy.ndimage import label
from src.phase25.external_cohort import ROOT,ORIGINAL,local_guards,save,table
from src.phase25.dataset import sha
from src.phase25.investigation import combine,NAMES
from scripts.external_cohort_build import files
from scripts.investigation_portal import filtered
OUT=Path('outputs/phase25/experiments/external-context-evaluation-v1')

def overlap(a,b):
 union=int((a|b).sum());return dict(intersection_cells=int((a&b).sum()),union_cells=union,jaccard=float((a&b).sum()/union) if union else None)

def stats(x,mask):
 a=np.asarray(x,float)[mask];a=a[np.isfinite(a)]
 return dict(zip(['p10','median','p90'],map(float,np.quantile(a,[.1,.5,.9])))) if len(a) else dict(p10=None,median=None,p90=None)

def evaluate(parts,weights,threshold):
 z=combine(parts,weights,threshold);mask=filtered(z);valid=np.isfinite(z['score']);n=int(valid.sum())
 return z,mask,dict(valid_cells=n,candidate_cells=int(mask.sum()),candidate_ha=float(mask.sum()*.09),candidate_valid_pct=float(mask.sum()/n*100) if n else None,clusters=int(label(mask)[1]),**{'score_'+k:v for k,v in stats(z['score'],valid).items()})

def run():
 start=time.perf_counter();local_guards();files('.');OUT.mkdir(exist_ok=False)
 inv=ROOT/'integrity-complete.json';before=sha(inv);cfg=json.loads((ORIGINAL/'config.json').read_bytes());manifest=json.loads((ROOT/'manifest.json').read_bytes());plan=json.loads((ROOT/'plan.json').read_bytes());roster={s['id']:s for s in plan['sites']};bands=json.loads((ROOT/'acquisition.json').read_bytes())['accepted'][0]['bands'];rows=[];layers=[];contexts=[];overlaps=[]
 for patch in manifest['patches']:
  pid=patch['patch_id'];folder=ROOT/patch['folder'];data=json.loads((folder/'studio.json').read_bytes());site=roster[pid];v=dict(zip(bands,np.load(folder/'features.npz')['features']));base=dict(id=pid,context=site['role']);masks={}
  for mode in ['pair','retrospective']:
   p=data['modes'][mode];parts=dict(values=np.asarray(p['contributions'],float),valid=np.asarray(p['valid'],bool),competitors=np.asarray(p['competitors'],float))
   for preset,weights in [('equal',cfg['equal_weights']),('physical',cfg['physical_weights']),('adaptive',cfg['adaptive_weights'][mode])]:
    for ablation in ['none']+NAMES:
     w=list(weights)
     if ablation!='none':w[NAMES.index(ablation)]=0
     for threshold in range(40,91,10):
      z,mask,r=evaluate(parts,w,threshold);key=(mode,preset,ablation,threshold);masks[key]=mask
      rows.append(dict(**base,mode=mode,weighting=preset,ablation=ablation,threshold=threshold,**r))
      if ablation=='none' and threshold==60:
       valid=np.isfinite(z['score'])
       for i,name in enumerate(NAMES):layers.append(dict(**base,mode=mode,weighting=preset,layer=name,**stats(z['contributions'][i],valid),available_pct=float(np.isfinite(parts['values'][i][valid]).mean()*100)))
       for i,name in enumerate(['agriculture','construction','other']):layers.append(dict(**base,mode=mode,weighting=preset,layer='competing_'+name,**stats(parts['competitors'][i]*100,valid),available_pct=float(np.isfinite(parts['competitors'][i][valid]).mean()*100)))
       fields=['before_NDVI','after_NDVI','follow_NDVI','before_BSI','after_BSI','follow_BSI','before_VV','after_VV','before_VH','after_VH','before_crops','after_crops','before_built','after_built','before_bare','after_bare','rainfall','land_cover','context_indiasat_before','context_indiasat_after','context_indiasat_follow']
       for support,supportmask in [('eligible',valid),('candidate',mask)]:
        for field in fields:
         if field in v:contexts.append(dict(**base,mode=mode,weighting=preset,support=support,field=field,finite_cells=int(np.isfinite(v[field][supportmask]).sum()),**stats(v[field],supportmask)))
       for season in ['before','after','follow']:
        field='context_indiasat_'+season
        if field in v:
         vals=v[field][valid];vals=vals[np.isfinite(vals)];unique,count=np.unique(vals,return_counts=True)
         for code,n in zip(unique,count):contexts.append(dict(**base,mode=mode,weighting=preset,support='eligible',field=field,finite_cells=int(n),p10=float(code),median=None,p90=None))
   for preset in ['equal','physical','adaptive']:
    for threshold in range(40,91,10):
     default=masks[(mode,preset,'none',threshold)]
     for ablation in NAMES:overlaps.append(dict(**base,mode=mode,weighting=preset,threshold=threshold,comparison='zero_'+ablation,**overlap(default,masks[(mode,preset,ablation,threshold)])))
    for other in ['equal','physical','adaptive']:
     if preset<other:overlaps.append(dict(**base,mode=mode,weighting=preset,threshold=60,comparison=other,**overlap(masks[(mode,preset,'none',60)],masks[(mode,other,'none',60)])))
  for preset in ['equal','physical','adaptive']:
   for threshold in range(40,91,10):overlaps.append(dict(**base,mode='pair_vs_retrospective',weighting=preset,threshold=threshold,comparison='persistence',**overlap(masks[('pair',preset,'none',threshold)],masks[('retrospective',preset,'none',threshold)])))
 table(OUT/'site_sensitivity.csv',rows);table(OUT/'layer_contributions.csv',layers);table(OUT/'context_diagnostics.csv',contexts);table(OUT/'spatial_overlap.csv',overlaps)
 aggregates=[]
 for context in sorted({r['context'] for r in rows}):
  for mode in ['pair','retrospective']:
   for preset in ['equal','physical','adaptive']:
    for ablation in ['none']+NAMES:
     for threshold in range(40,91,10):
      rr=[r for r in rows if r['context']==context and r['mode']==mode and r['weighting']==preset and r['ablation']==ablation and r['threshold']==threshold];valid=sum(r['valid_cells'] for r in rr);cells=sum(r['candidate_cells'] for r in rr);areas=[r['candidate_ha'] for r in rr]
      aggregates.append(dict(context=context,mode=mode,weighting=preset,ablation=ablation,threshold=threshold,sites=len(rr),valid_cells=valid,candidate_cells=cells,candidate_ha=round(cells*.09,6),candidate_valid_pct=100*cells/valid if valid else None,clusters=sum(r['clusters'] for r in rr),site_area_min=min(areas),site_area_median=float(np.median(areas)),site_area_max=max(areas),site_area_sd=float(np.std(areas,ddof=1)) if len(areas)>1 else None))
 table(OUT/'context_summary.csv',aggregates)
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 fig,axes=plt.subplots(2,4,figsize=(14,6),layout='constrained')
 for j,context in enumerate(sorted({r['context'] for r in rows})):
  for i,mode in enumerate(['pair','retrospective']):
   for preset in ['equal','physical','adaptive']:
    r=[x for x in aggregates if x['context']==context and x['mode']==mode and x['weighting']==preset and x['ablation']=='none'];axes[i,j].plot([x['threshold'] for x in r],[x['candidate_valid_pct'] for x in r],marker='.',label=preset)
   axes[i,j].set(title=context+' / '+mode,xlabel='Evidence threshold',ylabel='Candidate / valid area (%)');axes[i,j].grid(alpha=.2)
 axes[0,0].legend();fig.suptitle('Frozen external contexts: sensitivity, not mining accuracy');fig.savefig(OUT/'threshold_contexts.png',dpi=180);plt.close(fig)
 ssl=list(csv.DictReader((ROOT/'frozen_ssl/comparison.csv').open()));table(OUT/'frozen_ssl_comparison.csv',ssl)
 assert sha(inv)==before;files('.')
 save(OUT/'receipt.json',dict(source_inventory_sha256=before,source_plan_sha256=sha(ROOT/'plan.json'),config_sha256=sha(ORIGINAL/'config.json'),sites=19,settings=len(rows),thresholds=list(range(40,91,10)),minimum_cluster_cells=4,prerequisites='vegetation>=.25 and soil>=.25 even when weight zero',fit=False,network_requests=0,independent_labels=0,accuracy=None,test_payload_access=False,runtime_seconds=time.perf_counter()-start,outputs={p.name:sha(p) for p in OUT.iterdir() if p.is_file()}))
 print(json.dumps(json.loads((OUT/'receipt.json').read_bytes())))



def diagnose():
 """Additional descriptive diagnostics on fixed default masks; never select settings."""
 from scipy.stats import spearmanr
 manifest=json.loads((ROOT/'manifest.json').read_bytes());cfg=json.loads((ORIGINAL/'config.json').read_bytes());bands=json.loads((ROOT/'acquisition.json').read_bytes())['accepted'][0]['bands'];out=[];hist=[]
 for patch in manifest['patches']:
  folder=ROOT/patch['folder'];data=json.loads((folder/'studio.json').read_bytes());v=dict(zip(bands,np.load(folder/'features.npz')['features']));p=data['modes']['pair'];parts=dict(values=np.asarray(p['contributions'],float),valid=np.asarray(p['valid'],bool),competitors=np.asarray(p['competitors'],float));z,mask,_=evaluate(parts,cfg['adaptive_weights']['pair'],60);valid=np.isfinite(z['score']);base=dict(id=patch['patch_id'],context=data['provenance']['sampling_context']);dn=v['after_NDVI']-v['before_NDVI'];db=v['after_BSI']-v['before_BSI'];dv=v['after_VV']-v['before_VV'];dh=v['after_VH']-v['before_VH'];recovery=v['follow_NDVI']-v['after_NDVI'];persist=v['follow_BSI']-v['before_BSI'];follow=(v['follow_count']>=2)&np.isfinite(recovery)&np.isfinite(persist)
  for support,m in [('eligible',valid),('pair_adaptive60_candidates',mask)]:
   n=int(m.sum());fm=m&follow;f=int(fm.sum());crop=np.fmax(v['before_crops'],v['after_crops']);wc=v['land_cover'];sar=np.maximum(abs(dv),abs(dh));good=m&np.isfinite(sar)&np.isfinite(dn);rho=spearmanr(sar[good],abs(dn[good])).statistic if good.sum()>2 and np.std(sar[good])>0 and np.std(dn[good])>0 else None
   metrics=dict(cells=n,follow_supported_cells=f,follow_ndvi_recovery_fraction=float((recovery[fm]>0).mean()) if f else None,follow_bsi_above_before_fraction=float((persist[fm]>0).mean()) if f else None,worldcover2021_crop_fraction=float((wc[m]==40).mean()) if n else None,sar_abs_ndvi_abs_spearman=float(rho) if rho is not None else None,agriculture_margin_blocked_cells=int((m & ((z['score']-parts['competitors'][0]*100)<10)).sum()))
   for name,a in [('delta_ndvi',dn),('delta_bsi',db),('delta_vv_db',dv),('delta_vh_db',dh),('follow_ndvi_recovery',recovery),('follow_bsi_minus_before',persist),('dw_crop_max',crop),('competing_agriculture',parts['competitors'][0]*100),('rain_delta_mm',v['rainfall'])]:metrics.update({name+'_'+k:x for k,x in stats(a,m).items()})
   out.append(dict(**base,support=support,**metrics))
   for season in ['before','after','follow']:
    vals=v['context_indiasat_'+season][m];finite=np.isfinite(vals);codes,counts=np.unique(vals[finite],return_counts=True)
    for code,count in zip(codes,counts):hist.append(dict(**base,support=support,season=season,code=int(code),cells=int(count),finite_cells=int(finite.sum()),meaning='Categorical source code; no new verified class attribution'))
 table(OUT/'temporal_diagnostics.csv',out);table(OUT/'indiasat_code_histograms.csv',hist)
 rows=list(csv.DictReader((OUT/'site_sensitivity.csv').open()));over=list(csv.DictReader((OUT/'spatial_overlap.csv').open()));ssl=list(csv.DictReader((ROOT/'frozen_ssl/comparison.csv').open()));summary=[]
 for context in sorted({r['context'] for r in ssl}):
  rr=[r for r in ssl if r['context']==context];summary.append(dict(context=context,sites=len(rr),common_cells=sum(int(r['common_cells']) for r in rr),ssl_ha=sum(float(r['ssl_candidate_ha']) for r in rr),adaptive_ha=sum(float(r['adaptive_candidate_ha']) for r in rr),site_spearman_median=float(np.median([float(r['score_spearman']) for r in rr if r['score_spearman']])),site_jaccard_median=float(np.median([float(r['candidate_jaccard']) for r in rr if r['candidate_jaccard']]))))
 table(OUT/'ssl_context_summary.csv',summary)
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 fig,ax=plt.subplots(figsize=(10,5),layout='constrained');contexts=sorted({r['context'] for r in rows});names=['none']+NAMES
 for context in contexts:
  vals=[sum(float(r['candidate_ha']) for r in rows if r['context']==context and r['mode']=='pair' and r['weighting']=='adaptive' and r['threshold']=='60' and r['ablation']==name) for name in names];ax.plot(range(len(names)),vals,marker='o',label=context)
 ax.set(xticks=range(len(names)),xticklabels=['baseline']+['zero '+n for n in NAMES],ylabel='Candidate area (ha)',title='Fixed adaptive60: renormalized single-weight ablations');ax.tick_params(axis='x',rotation=25);ax.legend();ax.grid(alpha=.2);fig.savefig(OUT/'ablation_contexts.png',dpi=180);plt.close(fig)
 receipt=dict(source_inventory_sha256=sha(ROOT/'integrity-complete.json'),primary_receipt_sha256=sha(OUT/'receipt.json'),fit=False,network_requests=0,accuracy=None,outputs={p.name:sha(p) for p in OUT.iterdir() if p.is_file() and p.name!='diagnostic_receipt.json'})
 save(OUT/'diagnostic_receipt.json',receipt)



def context_audit():
 """Use previously documented categorical legend, never label truth."""
 dest=OUT/'thematic_context_audit.csv'
 if dest.exists():raise ValueError('Preserve existing thematic audit')
 bands=json.loads((ROOT/'acquisition.json').read_bytes())['accepted'][0]['bands'];cfg=json.loads((ORIGINAL/'config.json').read_bytes());rows=[]
 for patch in json.loads((ROOT/'manifest.json').read_bytes())['patches']:
  folder=ROOT/patch['folder'];data=json.loads((folder/'studio.json').read_bytes());v=dict(zip(bands,np.load(folder/'features.npz')['features']));p=data['modes']['pair'];parts=dict(values=np.asarray(p['contributions'],float),valid=np.asarray(p['valid'],bool),competitors=np.asarray(p['competitors'],float));z,mask,_=evaluate(parts,cfg['adaptive_weights']['pair'],60)
  for support,m in [('eligible',np.isfinite(z['score'])),('candidate',mask)]:
   for season in ['before','after','follow']:
    a=v['context_indiasat_'+season];known=m&np.isfinite(a)&(a!=0);n=int(known.sum());rows.append(dict(id=patch['patch_id'],context=data['provenance']['sampling_context'],support=support,season=season,selected_cells=int(m.sum()),known_context_cells=n,crop_context_pct=100*float(np.isin(a[known],[5,8,9,10,11]).mean()) if n else None,barren_context_pct=100*float((a[known]==7).mean()) if n else None,built_context_pct=100*float((a[known]==1).mean()) if n else None,legend_source='Existing CoRE catalogue verified in core-stack-nrsc-reference-preparation.md; annual predictions, not truth'))
 table(dest,rows);save(OUT/'thematic_receipt.json',dict(input_inventory_sha256=sha(ROOT/'integrity-complete.json'),output_sha256=sha(dest),annotation_only=True))
if __name__=='__main__':run();diagnose();context_audit()
