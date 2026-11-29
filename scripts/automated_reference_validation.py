"""Final automated evidence eligibility and cached agreement; no annotation tasks or fitting."""
import csv,json,shutil
from pathlib import Path
import numpy as np,rasterio
from rasterio.features import geometry_mask
from rasterio.warp import transform_geom
from src.phase25.external_cohort import ROOT as COHORT,ORIGINAL,local_guards
from src.phase25.dataset import sha
from src.phase25.core_reference import save,table
from scripts.external_cohort_build import files as cohort_files
OUT=Path('outputs/phase25/experiments/automated-reference-validation-v1')
GATES=('independent_annotation','mining_change_target','temporal_match','spatial_match','position_suitable','quality_qualified','rights_confirmed','sensor_contract','quarantine_clear')

def eligible(record):return all(record.get(k)=='PASS' for k in GATES)

def accuracy(prediction,target,valid,reference):
 if not eligible(reference):raise ValueError('No eligible independent mining-change reference; accuracy undefined')
 p=np.asarray(prediction);y=np.asarray(target);v=np.asarray(valid,bool)
 if p.shape!=y.shape or v.shape!=y.shape:raise ValueError('Reference alignment mismatch')
 if not np.isin(y[v],[0,1]).all() or not np.isin(p[v],[0,1]).all():raise ValueError('Binary qualified labels required')
 tp=int(((p==1)&(y==1)&v).sum());fp=int(((p==1)&(y==0)&v).sum());fn=int(((p==0)&(y==1)&v).sum());tn=int(((p==0)&(y==0)&v).sum());ratio=lambda a,b:a/b if b else None
 return dict(confusion_matrix=[[tn,fp],[fn,tp]],precision=ratio(tp,tp+fp),recall=ratio(tp,tp+fn),f1=ratio(2*tp,2*tp+fp+fn),iou=ratio(tp,tp+fp+fn),fpr=ratio(fp,fp+tn),valid_pixels=int(v.sum()))

def references():
 # Existing audits, not a new global source inventory. PASS is explicit; absent proof stays UNKNOWN.
 def row(name,url,scope,meaning,license,reason,**gates):
  return dict(source=name,url=url,scope=scope,label_meaning=meaning,license=license,**{k:gates.get(k,'UNKNOWN') for k in GATES},decision='NOT_ELIGIBLE_FOR_FROZEN_MINING_CHANGE_ACCURACY',reason=reason)
 return [
 row('MineNetCD256','https://rodare.hzdr.de/record/3251','100globalmine sites; cached official RGB experiment','Independent binary mining-area change masks','CC BY4.0 publisher record','RGB-only crops lack verified patch coordinates/S1/S2 bands; old TEST remains sealed; reuse saved RGB metrics separately.',independent_annotation='PASS',mining_change_target='PASS',sensor_contract='FAIL',spatial_match='FAIL',rights_confirmed='PASS',quarantine_clear='FAIL'),
 row('Tropical mining validation polygons','https://zenodo.org/records/17034288','18India-coded of200','Hand-validated2019 static footprints','ODbL database / DbCL contents','No paired seasonal change polygons or per-feature capture dates; no selected external-cohort intersections.',independent_annotation='PASS',mining_change_target='FAIL',temporal_match='FAIL',rights_confirmed='PASS'),
 row('Tropical mining validation points','https://zenodo.org/records/17034288','14India-coded of200','Annual presence at points;2023-24:8zero-zero,6one-one','ODbL / DbCL','Point presence is not excavation-change geometry; annual dates do not match frozen seasonal observations.',independent_annotation='PASS',mining_change_target='FAIL',temporal_match='FAIL',rights_confirmed='PASS'),
 row('Maus Global Mining PolygonsV2','https://doi.pangaea.de/10.1594/PANGAEA.942325','1204India-coded historical polygons','2019 mining-related footprints including infrastructure','CC BY-SA4.0','Not temporal labels; exterior is unlabeled; source used for historical selection/weak static experiments. Spatial co-location only.',independent_annotation='PASS',mining_change_target='FAIL',temporal_match='FAIL',rights_confirmed='PASS'),
 row('Tang-Werner','https://zenodo.org/records/7894216','Global including India; prior audit metadata','Static mine features of varying imagery dates','CC BY4.0','No matched seasonal change/control masks; dates and polygon-specific positional suitability uncertified.',independent_annotation='PASS',mining_change_target='FAIL',temporal_match='FAIL',rights_confirmed='PASS'),
 row('CoRE/Pande/IITD inventory','https://www.cse.iitd.ac.in/~aseth/mining-characterization.pdf','1431cached rows/1392unique coordinates','Historical clearance or mine-context locators, not excavated pixels','Source-specific terms unresolved','Clearance/application dates and coordinates do not label actual2023-25 excavation;781blank source fields retained.',mining_change_target='FAIL',temporal_match='FAIL'),
 row('NGDR leases/lithology','https://geodataindia.gov.in/terms_conditions','16EastJaintia majorlease features; cached lithology','Administrative lease/context boundaries','Product-specific redistribution unresolved','Lease is not excavation/activity or change; incomplete coverage and validity dates. Regulatory context only.',mining_change_target='FAIL',temporal_match='FAIL'),
 row('IndiaSAT/CoREv4/DynamicWorld','https://github.com/ICTD-IITD/IndiaSAT','Historical landcover samples plus model predictions','Landcover/crop/built classes, not independent mining change','IndiaSATv4 source-specific; original reference terms unresolved','Predicted classes are circular as truth; annual corrections may use future data;2019sampling contexts not2023-25negative labels.',independent_annotation='FAIL',mining_change_target='FAIL',temporal_match='FAIL'),
 row('NRSC LISSIII cached pairs','https://bhoonidhi.nrsc.gov.in/bhoonidhi/registration.html','ThreeTRAIN diagnostic AOIs plus Mawmluh window','Independent-sensor reflectance, no independent mining labels','Private; exact external sharing/redistribution unresolved','Native24m valid signal100% does not prove clear ground or registration; zero accepted absolute controls. Corroboration unqualified.',independent_annotation='FAIL',mining_change_target='FAIL',temporal_match='PASS',quality_qualified='FAIL'),
 row('EuroMineNet','https://rodare.hzdr.de/record/4656','133EU sites,2015-2024; cached frozen development subset','Expert annual mining footprints; expansion/contraction derivable','CC BY4.0','June-September annual observations differ from Nov-March2023-25; cached snow/visibility and Czechia complex separation unresolved; exact matched SAR scenes absent. Zero certified cached windows.',independent_annotation='PASS',mining_change_target='PASS',temporal_match='FAIL',quality_qualified='FAIL',rights_confirmed='PASS',sensor_contract='FAIL'),
 row('SmallMinesDS','https://huggingface.co/datasets/ellaampy/SmallMinesDS','2016/2022Ghana; prior bounded audit','Single-year mining segmentation','See existing publisher-license audit','No temporal mining-change labels;2022SAR encoding and complete geographic grouping unresolved. No pooling of years.',mining_change_target='FAIL',temporal_match='FAIL',sensor_contract='FAIL'),
 row('SandMiningWatch','https://www.climatechange.ai/papers/neurips2023/129','Paper39Indian sand-mining sites/21basins','Static sand-mine segmentation','Downloadable label-license package unverified','Prior released endpoint404; no authenticated dated change masks. Distinct river-sand target, not seasonal excavation change.',mining_change_target='FAIL',temporal_match='FAIL'),
 row('Pan-ASGM','https://huggingface.co/datasets/oryota/pan-asgm','9sites/5countries;810metadata rows;India0','Seven landcover/pond classes; annual masks on4tiles','Labels CC BY-NC4.0; modified Copernicus imagery','Publisher explicitly withholds patch coordinates; L1C TOA differs from BOA contract; no matched S1/context; semantic pond/cover transitions not automatically excavation labels.2027citation is forthcoming, not verified publication.',mining_change_target='UNKNOWN',spatial_match='FAIL',sensor_contract='FAIL',rights_confirmed='PASS'),
 row('MACD','https://github.com/chh11/MCAT','Publisher2553pairs; earlier paper2133','Expert mining-area change annotations reported','Dataset reuse license unverified','No verified Sentinel bands, georeferencing, exact dates or geographic split metadata; differing release counts require version resolution. No pixels downloaded.',independent_annotation='PASS',mining_change_target='PASS',sensor_contract='UNKNOWN',spatial_match='UNKNOWN'),
 ]

def run():
 local_guards();cohort_files('.');dest=OUT/'analysis';dest.mkdir(exist_ok=False);rows=references();assert not any(eligible(r) for r in rows);table(dest/'reference-eligibility.csv',rows)
 plan=json.loads((COHORT/'plan.json').read_bytes());hist=[]
 for site in plan['sites']:
  if 'historical_polygon_geometry' not in site:continue
  for mode in ['pair','retrospective']:
   for weighting in ['equal','physical','adaptive']:
    path=COHORT/'processed'/site['id']/(mode+'_'+weighting+'.tif')
    with rasterio.open(path) as ds:
     values=ds.read(masked=True).filled(np.nan);valid=np.isfinite(values[0]);candidate=(values[3]==1)&valid;footprint=geometry_mask([transform_geom('EPSG:4326',ds.crs.to_string(),site['historical_polygon_geometry'])],out_shape=ds.shape,transform=ds.transform,invert=True)&valid
    inside=int((candidate&footprint).sum());n=int(candidate.sum());f=int(footprint.sum());union=int((candidate|footprint).sum())
    hist.append(dict(site_id=site['id'],mode=mode,weighting=weighting,common_valid_cells=int(valid.sum()),historical_footprint_cells=f,historical_footprint_ha=f*.09,candidate_cells=n,candidate_ha=n*.09,candidate_inside_cells=inside,candidate_inside_ha=inside*.09,candidate_inside_historical_fraction=inside/n if n else None,historical_area_with_candidate_fraction=inside/f if f else None,mean_score_inside=float(np.mean(values[0][footprint])) if f else None,mean_score_outside=float(np.mean(values[0][valid&~footprint])) if (valid&~footprint).any() else None,metric_kind='HISTORICAL_SPATIAL_COLOCATION_NOT_ACCURACY'))
 table(dest/'historical-footprint-sites.csv',hist);aggregate=[]
 for mode in ['pair','retrospective']:
  for w in ['equal','physical','adaptive']:
   r=[x for x in hist if x['mode']==mode and x['weighting']==w];n=sum(x['candidate_cells'] for x in r);inside=sum(x['candidate_inside_cells'] for x in r);f=sum(x['historical_footprint_cells'] for x in r)
   aggregate.append(dict(mode=mode,weighting=w,sites=len(r),candidate_ha=n*.09,inside_2019_footprint_ha=inside*.09,historical_footprint_ha=f*.09,candidate_inside_fraction=inside/n if n else None,historical_area_with_candidate_fraction=inside/f if f else None,metric_kind='SPATIAL_COLOCATION_NOT_PRECISION_RECALL_OR_IOU'))
 table(dest/'historical-footprint-summary.csv',aggregate)
 nrscroot=Path('outputs/phase25/datasets/nrsc-liss3-evidence-v1');summary=json.loads((nrscroot/'summary.json').read_bytes());readinesspath=Path('outputs/phase25/qa/nrsc-review-readiness-v1/readiness.json');ready=json.loads(readinesspath.read_bytes());assert ready['verified_controls']==0 and not ready['external_reviewer_release'];nrsc=[]
 for r in summary['aois']:
  c=r['coverage'];nrsc.append(dict(aoi=r['aoi_id'],before_date=c['before']['date'],after_date=c['after']['date'],common_signal_cells=r['common_valid_cells'],common_signal_pct=r['common_valid_percent'],existing_ndvi_delta_spearman=r['sentinel_comparison']['ndvi_delta_spearman'],clear_ground_pct=None,independent_absolute_controls=0,qualified_corroboration=False,reason='Unresolvedregistration/cloudhaze/shadow; single-datevsseasonalestimands; correlationdiagnosticonly',mining_accuracy=None))
 maw=json.loads((COHORT/'owner_private_nrsc/receipt.json').read_bytes());nrsc.append(dict(aoi=maw['site_id'],before_date=maw['dates'][0]['date'],after_date=maw['dates'][1]['date'],common_signal_cells=min(x['valid_signal_cells'] for x in maw['dates']),common_signal_pct=100.,existing_ndvi_delta_spearman=None,clear_ground_pct=None,independent_absolute_controls=0,qualified_corroboration=False,reason='Noacceptedpositionalcontrols/clear-groundQA; no independent mining interpretation',mining_accuracy=None));table(dest/'nrsc-qualification.csv',nrsc)
 # Verify and copy frozen summaries; never access/re-score TEST rasters or repeat model execution.
 from scripts.minemind_deliverables import collect
 saved,sources=collect('.');table(dest/'saved-consistency.csv',saved)
 rgbpath=Path('outputs/external_minenetcd256/phase17g_rf_holdout/metrics.json');rgb=json.loads(rgbpath.read_bytes())['metrics']['pooled'];assert rgb['confusion_matrix']==[[3164101,346141],[314144,107774]]
 result=dict(indian_weighted_mining_change=dict(eligible_reference_sets=0,accepted_positive_labels=0,accepted_negative_labels=0,eligible_independent_sites=0,confusion_matrix=None,precision=None,recall=None,f1=None,iou=None,status='UNDEFINED_NO_COMPATIBLE_INDEPENDENT_LABELS'),rgb_benchmark=dict(metric_kind='FROZEN_EXTERNAL_RGB_ACCURACY_NOT_INDIAN_SENTINEL',source_sha256=sha(rgbpath),reused_not_rescored=True,**rgb),historical_agreement=aggregate,nrsc_qualified_windows=0,student_annotation_required=False,historical_reviews='Preserved,optional documentation; not ground truth',operational_alerts=0,new_gee_requests=0,new_model_fits=0,new_test_payload_access=False)
 save(dest/'validation-results.json',result)
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 fig,ax=plt.subplots(figsize=(8,4),layout='constrained')
 for mode in ['pair','retrospective']:
  r=[x for x in aggregate if x['mode']==mode];ax.plot([x['weighting'] for x in r],[100*x['candidate_inside_fraction'] if x['candidate_inside_fraction'] is not None else np.nan for x in r],marker='o',label=mode)
 ax.set(ylabel='Candidate area inside2019footprints (%)',title='Nine historically mine-centred sites: co-location only\nDifferent reference date/target; not mining-change precision');ax.legend();ax.grid(alpha=.2);fig.savefig(dest/'historical_colocation.png',dpi=200);plt.close(fig)
 prior=Path('outputs/phase25/experiments/external-context-evaluation-v1')
 for name in ['threshold_contexts.png','ablation_contexts.png']:shutil.copyfile(prior/name,dest/name)
 inputs=[COHORT/'integrity-complete.json',ORIGINAL/'manifest.json',nrscroot/'summary.json',readinesspath,rgbpath,Path('docs/reports/external-context-evaluation/README.md'),Path('docs/reports/investigation-evaluation/README.md'),Path('outputs/phase25/experiments/final-investigation-v1/river-comparison.json')]
 save(dest/'receipt.json',dict(inputs={str(p):sha(p) for p in inputs},saved_source_metrics=sources,student_annotation_required=False,network='105326bytes public benchmark metadata only; see source-metadata/receipt.json; zero imagery/masks/GEE',outputs={p.name:sha(p) for p in dest.iterdir() if p.is_file()}))
 print(json.dumps(dict(eligible=0,mining_accuracy=None,historical=aggregate,nrsc_windows=len(nrsc),qualified_nrsc=0,saved_consistency_rows=len(saved))))



def consolidate():
 source=OUT/'analysis';dest=OUT/'consolidated';dest.mkdir(exist_ok=False)
 def read(name):
  with (source/name).open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))
 rows=read('historical-footprint-sites.csv');base=[]
 for mode in ['pair','retrospective']:
  for w in ['equal','physical','adaptive']:
   r=[x for x in rows if x['mode']==mode and x['weighting']==w];valid=sum(int(x['common_valid_cells']) for x in r);foot=sum(int(x['historical_footprint_cells']) for x in r)
   base.append(dict(mode=mode,weighting=w,sites=len(r),valid_area_ha=valid*.09,footprint_area_ha=foot*.09,historical_area_fraction=foot/valid if valid else None,selection='Mine-centredhistoricalsourcebiased;notrandomIndiaassessment'))
 table(dest/'historical-base-rates.csv',base)
 # Copy, do not recompute, the completed discrimination, sensitivity and environmental results.
 copied={}
 for name,path in [('external-context-thresholds.csv','docs/reports/external-context-evaluation/context-thresholds.csv'),('external-context-ablations.csv','docs/reports/external-context-evaluation/context-ablations-60.csv'),('external-frozen-ssl-summary.csv','docs/reports/external-context-evaluation/ssl-context-summary.csv'),('meghalaya-exposure.csv','docs/reports/final-investigation/current-reach-exposure.csv'),('original82-sensitivity-readme.md','docs/reports/investigation-evaluation/README.md')]:
  shutil.copyfile(path,dest/name);copied[name]=dict(source=path,sha256=sha(path))
 river=Path('outputs/phase25/experiments/final-investigation-v1/river-comparison.json');save(dest/'environmental-results.json',json.loads(river.read_bytes()));copied['environmental-results.json']=dict(source=str(river),sha256=sha(river))
 save(dest/'receipt.json',dict(copied=copied,new_experiments=False,student_annotation_required=False,outputs={p.name:sha(p) for p in dest.iterdir() if p.is_file()}))
 print('Consolidated frozen sensitivity/SSL/hydrological results without rerunning them')

def verify():
 cohort_files('.')
 for folder in [OUT/'analysis',OUT/'consolidated']:
  r=json.loads((folder/'receipt.json').read_bytes())
  for n,h in r['outputs'].items():
   if sha(folder/n)!=h:raise ValueError('Automated validation artifact changed')
  for p,h in r.get('inputs',{}).items():
   if sha(p)!=h:raise ValueError('Reference source changed')
 meta=OUT/'source-metadata';m=json.loads((meta/'receipt.json').read_bytes())
 for record,name in zip(m['traffic'],['pan-api.json','pan-metadata.csv']):
  if sha(meta/name)!=record['sha256']:raise ValueError('Published source metadata changed')
 if (OUT/'consolidated/figure-receipt.json').exists():
  r=json.loads((OUT/'consolidated/figure-receipt.json').read_bytes())
  if sha(OUT/'consolidated/historical_colocation_context.png')!=r['output_sha256']:raise ValueError('Research figure changed')
 print('Automated validation evidence and frozen sources verified; mining accuracy undefined')
def figure():
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 dest=OUT/'consolidated';path=dest/'historical_colocation_context.png'
 if path.exists():raise ValueError('Preserve existing research figure')
 with (OUT/'analysis/historical-footprint-summary.csv').open(newline='',encoding='utf-8') as f:rows=list(csv.DictReader(f))
 with (dest/'historical-base-rates.csv').open(newline='',encoding='utf-8') as f:base=list(csv.DictReader(f))
 fig,ax=plt.subplots(figsize=(8,4.5),layout='constrained')
 for mode in ['pair','retrospective']:
  r=[x for x in rows if x['mode']==mode];ax.plot([x['weighting'] for x in r],[100*float(x['candidate_inside_fraction']) for x in r],marker='o',label=mode)
 baseline=100*float(base[0]['historical_area_fraction']);ax.axhline(baseline,color='slategray',ls='--',label=f'Historical footprint / valid support: {baseline:.2f}%')
 ax.set(ylim=(0,100),ylabel='Candidate area inside 2019 footprints (%)',title='Nine historically mine-centred sites: spatial co-location\nDifferent dates/targets; not mining-change precision')
 ax.legend(loc='lower left');ax.grid(alpha=.2);fig.savefig(path,dpi=200);plt.close(fig)
 save(dest/'figure-receipt.json',dict(source_summary_sha256=sha(OUT/'analysis/historical-footprint-summary.csv'),source_base_sha256=sha(dest/'historical-base-rates.csv'),output_sha256=sha(path),kind='Descriptivespatialco-location;notaccuracy'))

if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--verify',action='store_true');a=p.parse_args()
 if a.verify:verify()
 else:run();consolidate();figure()
