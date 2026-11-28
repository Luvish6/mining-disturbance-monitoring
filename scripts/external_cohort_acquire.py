"""Metered source-metadata selection then frozen external acquisition, no model fitting."""
import json,argparse
from pathlib import Path
import numpy as np
from shapely.geometry import mapping,box
from src.phase25.external_cohort import ROOT,ORIGINAL,source_pool,freeze,project,save,sha
from src.phase25.acquisition import MeteredHttp,BudgetStop
from scripts.phase22w_ablation import acquire_lock

def initialize(meter):
 import ee
 from google.oauth2.credentials import Credentials
 from config.settings import project_id
 ee.data.setMaxRetries(0);ee.Initialize(credentials=Credentials(None,**ee.oauth.get_credentials_arguments()),project=project_id(),http_transport=meter);return ee

def pool():
 protected,split,m,mines,points=source_pool()
 if (ROOT/'comparison_source_pool.json').exists():print('Verifiedexistingcomparisonpool;noHTTP');return
 lock=acquire_lock(Path('outputs/phase25/receipts/.acquire.lock'));meter=MeteredHttp(ROOT/'http-ledger.jsonl',max_requests=80,max_bytes=100000000,response_cap=5000000)
 try:
  ee=initialize(meter);blocked=ee.Geometry(mapping(project(protected,'EPSG:7755','EPSG:4326')),geodesic=False)
  result={}
  for name,asset,classes in [('farmforest','projects/ee-indiasat/assets/Polygon_Groundtruth/FarmForest_Groundtruth',[5,6]),('indiasat','projects/ee-indiasat/assets/IndiaSat',[3])]:
   fc=ee.FeatureCollection(asset).filter(ee.Filter.inList('class',classes)).filter(ee.Filter.bounds(blocked).Not()).randomColumn('selection_order',42).sort('selection_order').limit(200)
   result[name]=fc.map(lambda f:f.select(['class'])).getInfo();result[name]['source_asset']=asset;result[name]['annotation_year']=2019
  save(ROOT/'comparison_source_pool.json',result);print(json.dumps(dict(counts={k:len(v['features']) for k,v in result.items()},traffic=meter.summary())))
 finally:lock.unlink(missing_ok=True)


def inventory(ee,row):
 from config.phase2_settings import Phase2Config
 from config.settings import Season
 from src.optical_preprocessing import collections
 from src.sar_preprocessing import collection
 cfg=Phase2Config(analysis_crs=row['crs']);region=ee.Geometry.Rectangle(row['bounds'],row['crs'],False);info={}
 for name,dates in __import__('src.phase25.external_cohort',fromlist=['SEASONS']).SEASONS.items():
  _,o=collections(region,Season(name,*dates),cfg);v=dict(s2_ids=o.aggregate_array('system:index'),s2_dates_ms=o.aggregate_array('system:time_start'))
  if name!='follow':
   s=collection(region,Season(name,*dates),cfg);d=ee.ImageCollection('GOOGLE/DYNAMICWORLD/V1').filterBounds(region).filterDate(*dates);rain=ee.ImageCollection('UCSB-CHG/CHIRPS/DAILY').filterDate(*dates);fire=ee.ImageCollection('MODIS/061/MCD64A1').filterDate(*dates)
   v.update(s1_ids=s.aggregate_array('system:index'),s1_dates_ms=s.aggregate_array('system:time_start'),s1_orbits=s.aggregate_array('relativeOrbitNumber_start'),dw_ids=d.aggregate_array('system:index'),dw_dates_ms=d.aggregate_array('system:time_start'),rain_ids=rain.aggregate_array('system:index'),fire_ids=fire.aggregate_array('system:index'))
  info[name]=ee.Dictionary(v)
 admin=ee.FeatureCollection('FAO/GAUL/2015/level1').filterBounds(ee.Geometry.Point([row['longitude'],row['latitude']])).filter(ee.Filter.eq('ADM0_NAME','India'))
 info['admin_state_2015']=admin.aggregate_array('ADM1_NAME')
 return ee.Dictionary(info).getInfo()

def stack(ee,row,meta,orbit):
 from config.phase2_settings import Phase2Config
 from config.settings import Season
 from scripts.phase22l_temporal import seasonal_graph
 from src import sar_preprocessing as sar,optical_preprocessing as optical
 from scripts.phase25b1_recover import fire_graph
 from src.phase25.external_cohort import SEASONS
 from datetime import date
 cfg=Phase2Config(analysis_crs=row['crs'],relative_orbit=orbit);region=ee.Geometry.Rectangle(row['bounds'],row['crs'],False);values={}
 for name,dates in SEASONS.items():
  im,n,_,_=seasonal_graph(region,Season(name,*dates),cfg)
  for b in ['B2','B3','B4','NDVI','BSI','NDWI']:values[name+'_'+b]=im.select(b)
  values[name+('_count' if name=='follow' else '_optical_count')]=n
  if name=='follow':continue
  col=sar.collection(region,Season(name,*dates),cfg);db,sc=sar.seasonal(col,orbit,region,cfg)
  for b in ['VV','VH']:values[name+'_'+b]=db.select(b)
  values[name+'_sar_count']=sc
  # Exact separate canonical optical path for the frozen SSL contract; never derive NDTI from composite ratios.
  canonical,cn=optical.seasonal(optical.collections(region,Season(name,*dates),cfg)[1],region,cfg)
  for b in ['NDVI','NDTI']:values[name+'_ssl_'+b]=canonical.select(b)
  values[name+'_ssl_count']=cn
  dw=ee.ImageCollection('GOOGLE/DYNAMICWORLD/V1').filterBounds(region).filterDate(*dates);nc=dw.select('crops').count().unmask(0)
  for b in ['crops','built','bare','water']:values[name+'_'+b]=dw.select(b).median().updateMask(nc.gte(2))
  values[name+'_dw_count']=nc
  rain=ee.ImageCollection('UCSB-CHG/CHIRPS/DAILY').filterDate(*dates).select('precipitation');rc=rain.count();days=(date.fromisoformat(dates[1])-date.fromisoformat(dates[0])).days
  values[name+'_rain_mm']=rain.sum().updateMask(rc.eq(days));values[name+'_rain_count']=rc
  burned,bc=fire_graph(ee,ee.ImageCollection('MODIS/061/MCD64A1').filterBounds(region).filterDate(*dates),*dates)
  values['burn_'+name]=burned;values['fire_'+name+'_count']=bc
 dem=ee.Image('USGS/SRTMGL1_003').select('elevation');values['elevation']=dem;values['slope']=ee.Terrain.slope(dem);values['land_cover']=ee.Image('ESA/WorldCover/v200/2021').select('Map');values['surface_water']=ee.Image('JRC/GSW1_4/GlobalSurfaceWater').select('occurrence');values['rainfall']=values['after_rain_mm'].subtract(values['before_rain_mm'])
 for b in ['VV','VH','NDVI','BSI']:values['d'+b]=values['after_'+b].subtract(values['before_'+b])
 for period,suffix in [('before','2023_2024'),('after','2024_2025'),('follow','2025_2026')]:values['context_indiasat_'+period]=ee.Image('projects/corestack-datasets/assets/datasets/lulc_v4/pan_india/lulc_v4_'+suffix).select('predicted_label')
 names=list(values);image=ee.Image.cat([v.rename(k) for k,v in values.items()]).clip(region).toFloat().unmask(-9999,False)
 return image,names

def validate(raw,row,names):
 import rasterio
 from affine import Affine
 from rasterio.io import MemoryFile
 with MemoryFile(raw) as f,f.open() as ds:
  if (any(ds.descriptions) and list(ds.descriptions)!=names) or ds.shape!=tuple(row['shape']) or ds.crs.to_string()!=row['crs'] or ds.count!=len(names) or not np.allclose(list(ds.transform)[:6],row['affine'],atol=1e-8,rtol=0):raise ValueError('External raster grid/bands mismatch')
  a=ds.read().astype('float32');a[a==-9999]=np.nan
 if np.isinf(a).any():raise ValueError('Infinite values')
 for name,band in zip(names,a):
  z=band[np.isfinite(band)]
  if name.endswith('count') and (np.any(z<0) or np.any(z!=np.floor(z))):raise ValueError('Observation count semantics')
  if any(name.endswith('_'+n) for n in ['NDVI','NDTI','BSI','NDWI']) and np.any(np.abs(z)>1.01):raise ValueError('Spectral index range')
 return dict(zip(names,a))

def acquire():
 import time
 from src.phase25.external_cohort import local_guards,project,separated
 from src.sar_preprocessing import choose_orbit
 from collections import Counter
 plan=json.loads((ROOT/'plan.json').read_bytes())
 if sha(ROOT/'plan.json')!=(ROOT/'plan.sha256').read_text().strip() or sha(ORIGINAL/'config.json')!=plan['weights_and_scales_sha256']:raise ValueError('Frozen plan/config changed')
 protected,_,_=local_guards();seen=[]
 for row in plan['sites']:
  g=project(box(*row['bounds']),row['crs'])
  if not separated(g,protected,seen):raise ValueError('External spatial guard changed')
  seen.append(g)
 complete=ROOT/'acquisition.json'
 if complete.exists():
  d=json.loads(complete.read_bytes())
  for r in d['accepted']:
   if sha(ROOT/r['id']/'observations.tif')!=r['sha256']:raise ValueError('Cached external source changed')
  print('Completed external cache verified;zeroHTTP');return
 meter=MeteredHttp(ROOT/'http-ledger.jsonl',**plan['budget']);lock=acquire_lock(Path('outputs/phase25/receipts/.acquire.lock'));accepted=[];rejected=[];start=time.perf_counter()
 try:
  ee=initialize(meter)
  for i,row in enumerate(plan['sites']):
   folder=ROOT/row['id'];folder.mkdir(exist_ok=True);p=folder/'metadata.json'
   if p.exists():meta=json.loads(p.read_bytes())
   else:meta=inventory(ee,row);save(p,meta)
   try:orbit=choose_orbit(Counter(meta['before']['s1_orbits']),Counter(meta['after']['s1_orbits']))
   except ValueError as exc:
    rejected.append(dict(id=row['id'],reason=str(exc)));continue
   selected={s:[sid for sid,o in zip(meta[s]['s1_ids'],meta[s]['s1_orbits']) if o==orbit] for s in ['before','after']}
   image,names=stack(ee,row,meta,orbit);path=folder/'observations.tif';receipt=folder/'source_receipt.json'
   if receipt.exists():
    old=json.loads(receipt.read_bytes())
    if sha(path)!=old['sha256'] or old['plan_sha256']!=sha(ROOT/'plan.json'):raise ValueError('Resumable cache integrity')
    v=validate(path.read_bytes(),row,names)
   else:
    raw=ee.data.computePixels(dict(expression=image,fileFormat='GEO_TIFF',bandIds=names,grid=dict(dimensions=dict(width=64,height=64),affineTransform=dict(scaleX=30,shearX=0,translateX=row['bounds'][0],shearY=0,scaleY=-30,translateY=row['bounds'][3]),crsCode=row['crs'])))
    v=validate(raw,row,names)
    if path.exists():raise ValueError('Unreceipted source artifact exists;no overwrite')
    path.write_bytes(raw)
   from src.phase25.investigation import components
   cfg=json.loads((ORIGINAL/'config.json').read_bytes());part=components(v,cfg['scales']);common=part['valid'];sar=np.isfinite(np.stack([v[s+'_'+b] for s in ['before','after'] for b in ['VV','VH']])).all(0)
   source=dict(id=row['id'],sha256=sha(path),plan_sha256=sha(ROOT/'plan.json'),bands=names,relative_orbit=orbit,direction='DESCENDING',sar_units='dB; original linear-power speckle/median preprocessing',selected_s1_ids=selected,metadata_sha256=sha(p),graph_sha256=__import__('hashlib').sha256(image.serialize().encode()).hexdigest(),common_eligible_cells=int(common.sum()),coverage=float(common.mean()),sar_coverage=float(sar.mean()),independent_s2_days={s:len({int(t)//86400000 for t in meta[s]['s2_dates_ms']}) for s in ['before','after']},smoke=i==0)
   if not receipt.exists():save(receipt,source)
   quality=source['coverage']>=plan['minimum_common_coverage'] and source['sar_coverage']>=plan['minimum_sar_coverage'] and min(source['independent_s2_days'].values())>=2
   if quality:accepted.append(source)
   else:rejected.append(dict(id=row['id'],reason='Frozen coverage/independent-day gate',coverage=source['coverage'],sar_coverage=source['sar_coverage']))
   print(json.dumps(dict(site=row['id'],smoke=i==0,quality_pass=quality,coverage=source['coverage'],traffic=meter.summary())),flush=True)
   if i==0 and not quality:raise ValueError('Coverage smoke failed;no remaining acquisitions or replacement sites')
  save(complete,dict(accepted=accepted,rejected=rejected,plan_sha256=sha(ROOT/'plan.json'),traffic=meter.summary(),runtime_seconds=time.perf_counter()-start,reference_validation='PENDING',operational_alerts=0));print('External acquisition finished')
 except Exception as exc:
  save(ROOT/'acquisition_stop.json',dict(error=type(exc).__name__,message=str(exc)[:500],traffic=meter.summary(),accepted=[r['id'] for r in accepted],rejected=rejected));print(json.dumps(dict(stopped=type(exc).__name__,reason=str(exc)[:500],traffic=meter.summary())),flush=True)
 finally:lock.unlink(missing_ok=True)


def geology():
 # One optional bounded context query on the already frozen external footprints.
 plan=json.loads((ROOT/'plan.json').read_bytes());path=ROOT/'geology_subset.json'
 if path.exists():print('Geology cache reused');return
 if sha(ROOT/'plan.json')!=(ROOT/'plan.sha256').read_text().strip():raise ValueError('Frozen selection changed')
 meter=MeteredHttp(ROOT/'http-ledger.jsonl',**plan['budget']);lock=acquire_lock(Path('outputs/phase25/receipts/.acquire.lock'))
 try:
  ee=initialize(meter);geometries=[r['geometry']['coordinates'] for r in plan['sites']];region=ee.Geometry.MultiPolygon(geometries,geodesic=False)
  asset='projects/ext-datasets/assets/datasets/Lithology_pan_india';fc=ee.FeatureCollection(asset).filterBounds(region)
  result=ee.Dictionary(dict(count=fc.size(),features=fc.limit(200).map(lambda f:f.intersection(region,1).select(['LITHOLOGIC'])).toList(200))).getInfo();result.update(source=asset,truncated=result['count']>200,permissions='PRIVATE_CONTEXT;source-specific redistribution unresolved',resolution='Mapped geology;no measured30m accuracy',plan_sha256=sha(ROOT/'plan.json'));save(path,result);save(ROOT/'geology_traffic.json',meter.summary());print(json.dumps(dict(features=result['count'],truncated=result['truncated'],traffic=meter.summary())))
 finally:lock.unlink(missing_ok=True)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('action',choices=['pool','freeze','acquire','geology']);a=p.parse_args();{'pool':pool,'freeze':freeze,'acquire':acquire,'geology':geology}[a.action]()
