"""Frozen-method application and private dataset/portal assets for the external cohort."""
import json,csv,hashlib,time
from pathlib import Path
import numpy as np,rasterio
from affine import Affine
from scipy.ndimage import label
from rasterio.features import rasterize,shapes,geometry_mask
from rasterio.warp import transform_geom
from shapely.geometry import shape,box,mapping
from src.phase25.external_cohort import ROOT,ORIGINAL,SEASONS,save,table,project
from src.phase25.dataset import sha
from src.phase25.features import Grid
from src.phase25.investigation import components,combine,NAMES
from src.phase25.ngdr_context import archives,context
from scripts.investigation_dataset import preview,array
from scripts.investigation_portal import filtered,exported
from scripts.phase25b_cached import tif
from scripts.external_cohort_acquire import validate


def build():
 start=time.perf_counter();plan=json.loads((ROOT/'plan.json').read_bytes());acq=json.loads((ROOT/'acquisition.json').read_bytes());cfg=json.loads((ORIGINAL/'config.json').read_bytes())
 if sha(ROOT/'plan.json')!=acq['plan_sha256'] or sha(ORIGINAL/'config.json')!=plan['weights_and_scales_sha256']:raise ValueError('Frozen external plan/config mismatch')
 out=ROOT/'processed'
 if out.exists():raise ValueError('Preserve existing external application')
 out.mkdir();records,_=archives('data/Indian Sources');geo=json.loads((ROOT/'geology_subset.json').read_bytes()) if (ROOT/'geology_subset.json').exists() else None
 if geo and geo['truncated']:geo=None
 if geo:
  for f in geo['features']:
   g=shape(f['geometry']);text=str(f['properties'].get('LITHOLOGIC','UNKNOWN'));records['lithology'].append((g,text))
 results=[];patches=[];aliases={}
 for f in json.loads(Path('data/Indian Sources/Mining_data_pan_india.geojson').read_bytes())['features']:aliases.setdefault(str(f['geometry']['coordinates']),[]).append(f['id'])
 save(ROOT/'source_alias_ids.json',dict(coordinate_aliases=aliases,original_source_preserved=True,interpretation='AlloriginalrecordIDspreserved;proximitylinksnotidentityproof'))
 accepted={r['id']:r for r in acq['accepted']};codebook={}
 for row in plan['sites']:
  if row['id'] not in accepted:continue
  source=ROOT/row['id']/'observations.tif';receipt=accepted[row['id']]
  if sha(source)!=receipt['sha256']:raise ValueError('External source altered')
  v=validate(source.read_bytes(),row,receipt['bands']);grid=Grid(row['crs'],tuple(row['affine']),tuple(row['shape']));geoctx,codes=context(records,row);codebook=codes
  folder=out/row['id'];folder.mkdir();tif(folder/'geology_context.tif',geoctx,grid,['LITHOLOGY_CODE','KNOWN_LEASE_ONLY','GEOLOGY_RELEVANCE'])
  payload=dict(id=row['id'],split='external',group=row['group_id'],crs=row['crs'],affine=row['affine'],shape=row['shape'],bounds=row['bounds'],images={s:preview(v,s) for s in ['before','after']},modes={},context={'lithology':array(geoctx[0]),'lease':array(geoctx[1])},source_sha256=sha(source),status='UNKNOWN',operational_alerts=0,dates={s:d for s,d in SEASONS.items()},source_kind='EXTERNAL_KNOWN_CONTEXT_NOT_VERIFIED_MINING_CHANGE',provenance=dict(site_name=row['name'],sampling_context=row['role'],source_ids=row['source_ids'],historical_date=row['source_date'],reference_status=row['reference_status'],positional_uncertainty_m=None,source_metadata=json.loads((ROOT/row['id']/'metadata.json').read_bytes()),relative_orbit=receipt['relative_orbit'],direction=receipt['direction'],selected_s1_ids=receipt['selected_s1_ids'],annual_indiasat='Separateannualcontext;notusedinscoring;temporalfuturelineageuncertified',cohort_id='known-mine-external-v1'))
  historical=geometry_mask([transform_geom('EPSG:4326',row['crs'],row['historical_polygon_geometry'])],out_shape=tuple(row['shape']),transform=Affine(*row['affine']),invert=True) if 'historical_polygon_geometry' in row else np.zeros(tuple(row['shape']),bool)
  for mode in ['pair','retrospective']:
   p=components(v,cfg['scales'],geoctx[2],mode=='retrospective');payload['modes'][mode]=dict(contributions=array(p['values']),valid=p['valid'].tolist(),competitors=array(p['competitors']))
   for preset,w in [('equal',cfg['equal_weights']),('physical',cfg['physical_weights']),('adaptive',cfg['adaptive_weights'][mode])]:
    z=combine(p,w,60);mask=filtered(z);ids,n=label(mask);finite=np.isfinite(z['score']);summary=dict(id=row['id'],name=row['name'],context=row['role'],state_2015=' / '.join(payload['provenance']['source_metadata']['admin_state_2015']) or row['state'],mode=mode,weighting=preset,supported_cells=int(finite.sum()),eligible_coverage=float(finite.mean()),candidate_cells=int(mask.sum()),clusters=int(n),candidate_ha=float(mask.sum()*.09),score_median=float(np.median(z['score'][finite])) if finite.any() else None,uncertainty_mean=float(z['uncertainty'][finite].mean()) if finite.any() else None,historical_context_candidate_ha=float((mask&historical).sum()*.09),historical_overlap_not_accuracy=True,**{name+'_contribution_mean':float(z['contributions'][i][finite].mean()) if finite.any() else None for i,name in enumerate(NAMES)},**{'competing_'+name+'_mean':float(a[np.isfinite(a)].mean()) if np.isfinite(a).any() else None for name,a in zip(['agriculture','construction','other'],p['competitors'])})
    results.append(summary);tif(folder/(mode+'_'+preset+'.tif'),np.stack([z['score'],z['coverage'],z['uncertainty'],mask.astype(float)]),grid,['EVIDENCE_NOT_PROBABILITY','AVAILABLE_WEIGHT','HEURISTIC_UNCERTAINTY','CANDIDATE_UNKNOWN'])
  payload['legacy_rule']=((v['after_NDVI']-v['before_NDVI']<=-.3)&(v['after_BSI']-v['before_BSI']>.1)&(v['after_VV']<=v['before_VV'])&(v['after_VH']<=v['before_VH'])&p['valid']).tolist()
  # Separate source arrays and validity; no weak or independent reference labels created.
  values=np.stack([v[n] for n in receipt['bands']]);np.savez_compressed(folder/'features.npz',features=values,valid=np.isfinite(values))
  save(folder/'studio.json',payload);candidate=exported(payload,dict(mode='pair',weights=cfg['adaptive_weights']['pair'],threshold=60));save(folder/'candidates.geojson',candidate['geojson'])
  patches.append(dict(patch_id=row['id'],split='external',group_id=row['group_id'],folder=folder.relative_to(ROOT).as_posix(),source_observations=source.as_posix(),source_sha256=sha(source),reference_labels=None,status='UNKNOWN',bounds=row['bounds'],crs=row['crs'],affine=row['affine'],shape=row['shape']))
 table(ROOT/'method_comparison.csv',results);save(ROOT/'manifest.json',dict(version='Known-Mine-external-v1',patches=patches,test_sealed=True,reference_validation='PENDING',labels=None,original_dataset_sha256=plan['original_manifest_sha256'],frozen_config_sha256=plan['weights_and_scales_sha256'],plan_sha256=sha(ROOT/'plan.json'),lithology_dictionary=codebook,source_rights='Private;geology/IndiaSAT/NRSCrightsnotclearedforredistribution',ssl='See independent frozen-SSL comparison receipt; no new fit'))
 save(ROOT/'application_summary.json',dict(accepted_sites=len(patches),selected_sites=len(plan['sites']),groups=len(patches),raster_cells=len(patches)*4096,method_rows=len(results),runtime_seconds=time.perf_counter()-start,independent_labels=0,accuracy_metrics=None,accuracy_reason='Pending independent paired polygon evidence/rights/positioning/adjudication',operational_alerts=0))
 # Full snapshots only; no source rasters or raw licensed imagery exposed.
 save(ROOT/'integrity.json',{p.relative_to(ROOT).as_posix():sha(p) for p in ROOT.rglob('*') if p.is_file() and p.name!='integrity.json'})
 print(json.dumps(json.loads((ROOT/'application_summary.json').read_bytes())))


def files(root):
 root=Path(root);folder=root/ROOT
 if not(folder/'manifest.json').exists():return {},False
 inventory_path=folder/('integrity-complete.json' if (folder/'integrity-complete.json').exists() else 'integrity.json');inv=json.loads(inventory_path.read_bytes())
 for name,digest in inv.items():
  p=(folder/name).resolve()
  if not p.is_relative_to(folder.resolve()) or sha(p)!=digest:raise ValueError('External cohort integrity changed')
 plan=json.loads((folder/'plan.json').read_bytes());manifest=json.loads((folder/'manifest.json').read_bytes());cfg=json.loads((root/ORIGINAL/'config.json').read_bytes())
 if sha(root/ORIGINAL/'config.json')!=manifest['frozen_config_sha256'] or sha(folder/'plan.json')!=manifest['plan_sha256'] or not manifest['test_sealed']:raise ValueError('External frozen contract changed')
 payload=dict(patches=[dict(id=r['patch_id'],split='external',group=r['group_id']) for r in manifest['patches']],config=cfg,status='EXPLORATORY',operational_alerts=0,dataset_path=ROOT.as_posix(),lithology_dictionary=manifest['lithology_dictionary'],rgb_model_available=False,cohort_reference_status='PENDING;knowncontextisnotcurrentchange',dataset_manifest_sha256=sha(folder/'manifest.json'),datasets=[dict(id='development',label='MineChange-India: Original development dataset',available=True),dict(id='external',label='Known-Mine External Cohort',available=True)],excluded_sites=json.loads((folder/'acquisition.json').read_bytes())['rejected'])
 assets={'studio-external/snapshot.json':('application/json',json.dumps(payload).encode())}
 for r in manifest['patches']:assets['studio-external/'+r['patch_id']+'.json']=('application/json',(folder/r['folder']/'studio.json').read_bytes())
 return assets,True

if __name__=='__main__':build()
