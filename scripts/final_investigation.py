"""Final cached research integration: no research-ML training, network request or exposed-cohort tuning."""
import json,csv,io,xml.etree.ElementTree as E
from pathlib import Path
import numpy as np,rasterio
from shapely.geometry import shape,mapping,box
from shapely.ops import unary_union
from rasterio.features import shapes
from affine import Affine
from src.phase25.external_cohort import ROOT as EXTERNAL,ORIGINAL,local_guards,project
from src.phase25.dataset import sha
from src.phase25.core_reference import save,table,ROOT as CORE
from src.phase25.investigation_linkage import Router,lease_screen
from scripts.investigation_portal import exported,studio_files
from scripts.external_cohort_build import files as external_files
from scripts.phase13_data import brahmani_snapshot
OUT=Path('outputs/phase25/experiments/final-investigation-v1')

def run():
 local_guards();studio_files('.');external_files('.');OUT.mkdir(exist_ok=False)
 from scripts.phase23m_routing_audit import audit
 checks,gaps,_=audit()
 if not all(c['ok'] for c in checks):raise ValueError('Cached routing provenance failed')
 from src.phase25.ngdr_context import archives
 rec,sources=archives('data/Indian Sources');leases=unary_union([project(g,'EPSG:4326','EPSG:32646') for g,_ in rec['leases']])
 from scripts.phase22n_temporal import guards
 _,protected=guards();protected=[g for _,g in protected]
 base=Path('outputs/phase23a_linkage');plan=json.loads(Path('docs/reports/phase23a-linkage-preregistration.json').read_bytes());reach=json.loads((base/'reaches.json').read_bytes())['reaches']['features'];stations=json.loads(Path('outputs/phase4a_river_feasibility/receipt.json').read_bytes())['stations'];router=Router(np.load(base/'dir.npy'),plan['data']['grid'],reach,stations,protected)
 cfg=json.loads((ORIGINAL/'config.json').read_bytes());features=[];rows=[];patch_results={};all_network=[]
 for dataset,root in [('development',ORIGINAL),('external',EXTERNAL)]:
  m=json.loads((root/'manifest.json').read_bytes())
  for patch in m['patches']:
   data=json.loads((root/patch['folder']/'studio.json').read_bytes());result=exported(data,dict(mode='pair',weights=cfg['adaptive_weights']['pair'],threshold=60));patch_features=[]
   if dataset=='development':
    with rasterio.open(root/patch['folder']/'pair_score.tif') as ds:
     from src.phase25.investigation import combine
     p=data['modes']['pair'];z=combine(dict(values=np.asarray(p['contributions'],float),valid=np.asarray(p['valid'],bool),competitors=np.asarray(p['competitors'],float)),cfg['adaptive_weights']['pair'],60)
     assert np.allclose(ds.read(1,masked=True).filled(np.nan),z['score'],equal_nan=True,atol=1e-4)
   for feature in result['geojson']['features']:
    g=project(shape(feature['geometry']),'EPSG:4326','EPSG:32646');reg=lease_screen(g,leases);route=router.route(g) if dataset=='development' else dict(connectivity='UNKNOWN',reason='EXTERNAL_COHORT_NOT_MEGHALAYA_CASE_STUDY',stations=[],hydrological_distances_m={},path_geometry=None,network_geometry=None)
    props=feature['properties'];props.update(dataset=dataset,patch_id=data['id'],group_id=data['group'],**reg,**{k:v for k,v in route.items() if k not in ['path_geometry','network_geometry']},reference_status='PENDING',accuracy=None);feature['properties']=props;features.append(feature);patch_features.append(dict(**feature,route_geometry=route['path_geometry'],network_geometry=route['network_geometry']))
    rows.append(dict(id=props['id'],dataset=dataset,patch_id=data['id'],group_id=data['group'],area_ha=props['area_m2']/10000,score_mean=props['score_mean'],lease_screen=reg['lease_screen'],lease_overlap_ha=reg['lease_overlap_m2']/10000,lease_validity=reg['lease_validity'],connectivity=route['connectivity'],reason=route['reason'],stations=';'.join(route['stations']),hydrological_distances_m=json.dumps(route['hydrological_distances_m'],sort_keys=True),mining_attribution='UNKNOWN',operational_alerts=0))
   patch_results[data['id']]=dict(schema=1,patch_id=data['id'],fixed_method='ARCHIVED_PAIR_ADAPTIVE_60_MIN4',interactive_controls_recompute_linkage=False,candidates=patch_features,reference_status='PENDING',mining_accuracy=None,operational_alerts=0)
 table(OUT/'candidate-screening.csv',rows);save(OUT/'candidate-screening.geojson',dict(type='FeatureCollection',features=features))
 reaches=[]
 for name,station in stations.items():
  selected=[f['properties'] for f in features if name in f['properties']['stations']];reaches.append(dict(station=name,clusters=len(selected),candidate_ha=sum(r['area_m2'] for r in selected)/10000,mean_evidence=float(np.average([r['score_mean'] for r in selected],weights=[r['area_m2'] for r in selected])) if selected else None,min_distance_m=min([r['hydrological_distances_m'][name] for r in selected],default=None),max_distance_m=max([r['hydrological_distances_m'][name] for r in selected],default=None),ndti_status='INSUFFICIENT_COMPARABLE_S2_SUPPORT',mining_attribution='UNKNOWN',association='UNDEFINED_NO_ADMITTED_MEGHALAYA_NDTI_PAIRS'))
 table(OUT/'reach-exposure.csv',reaches)
 # Reuse already verified Brahmani observation table; no river rerun.
 brahmani=brahmani_snapshot(Path('outputs/phase12d_brahmani/comparison.csv'));dates=brahmani['dates'];y=np.array([float(r['downstream_minus_upstream']) for r in dates]);rain=np.array([(float(r['upstream_rain_7d_mm'])+float(r['downstream_rain_7d_mm']))/2 for r in dates]);season=np.array([r['season']=='after' for r in dates]);lo=max(rain[~season].min(),rain[season].min());hi=min(rain[~season].max(),rain[season].max());counts=[int(((rain>=lo)&(rain<=hi)&(season==s)).sum()) for s in [False,True]];x=np.column_stack([np.ones(len(y)),season.astype(float),(rain-rain.mean())/max(rain.std(),1)])
 adjusted=dict(model='DescriptiveOLS contrast ~ season + standardized mean7day station-cell rain',prespecified_gate='32 shared-date observations; full-rank design; >=5 per-season observations in common rainfall range',rain_overlap_counts=counts,causal=False,significance=None,mining_association=None)
 if len(y)==32 and min(counts)>=5 and np.linalg.matrix_rank(x)==3:
  beta=np.linalg.lstsq(x,y,rcond=None)[0];adjusted.update(status='DESCRIPTIVE_ONLY',season_coefficient=float(beta[1]),rain_standard_deviation_mm=float(rain.std()),uncertainty='Serial dependence,discharge,catchment rainfall and dam operations unresolved; no independent confidence interval or causal adjustment claim')
 else:adjusted.update(status='INSUFFICIENT_COMPARABLE_RAINFALL_SUPPORT',season_coefficient=None)
 save(OUT/'river-comparison.json',dict(brahmani=brahmani,rainfall_context=adjusted,meghalaya=reaches))
 # Consolidate neutral existing review geometries; do not expose predictions or prior verdicts.
 review=OUT/'blinded-review';review.mkdir();items=[];seen={};aliases=[]
 for source in [CORE/'review-v3/reference_candidates.geojson',EXTERNAL/'review/reference_candidates.geojson']:
  for f in json.loads(source.read_bytes())['features']:
   p=f['properties'];key=json.dumps(f['geometry'],sort_keys=True);sid=p['site_id']
   if key in seen:aliases.append(dict(original_id=sid,canonical_id=seen[key],source=str(source)));continue
   seen[key]=sid;items.append(dict(type='Feature',geometry=f['geometry'],properties=dict(review_id=sid,longitude=p['longitude'],latitude=p['latitude'],before_start='2023-11-01',before_end='2024-03-31',after_start='2024-11-01',after_end='2025-03-31',source_locator=p['source'],reference_status='UNKNOWN',geometry_role='Neutralreviewwindow_NOT_labelpolygon')))
 # Existing30 reviewed items retain their identities; blank new independent forms, no decisions copied.
 from pyproj import Transformer
 for r in json.loads(Path('outputs/phase23i_review/crosswalk.json').read_bytes()):
  lon,lat=Transformer.from_crs(32646,4326,always_xy=True).transform(r['x'],r['y']);g=mapping(project(box(r['x']-150,r['y']-150,r['x']+150,r['y']+150),'EPSG:32646','EPSG:4326'));items.append(dict(type='Feature',geometry=g,properties=dict(review_id=r['review_id'],longitude=lon,latitude=lat,before_start='2023-11-01',before_end='2024-03-31',after_start='2024-11-01',after_end='2025-03-31',source_locator='Existing30itemneutralcrosswalk',reference_status='UNKNOWN',geometry_role='Neutral300msearchwindow_NOT_originalreviewchip_extent_or_labelpolygon')))
 save(review/'sites.geojson',dict(type='FeatureCollection',features=items));save(review/'aliases.json',aliases)
 fields=['review_id','longitude','latitude','before_start','before_end','after_start','after_end','source_locator','reviewer_id','imagery_provider','before_image_id','before_acquired','after_image_id','after_acquired','rights_evidence','position_error_m','quality','visible_change','cause','polygon_file','confidence','decision','notes'];blank=[{k:f['properties'].get(k,'') for k in fields} for f in items]
 table(review/'review_A.csv',blank);table(review/'review_B.csv',blank)
 kml=E.Element('kml',xmlns='http://www.opengis.net/kml/2.2');doc=E.SubElement(kml,'Document')
 for f in items:
  pm=E.SubElement(doc,'Placemark');E.SubElement(pm,'name').text=f['properties']['review_id'];E.SubElement(pm,'description').text='UNKNOWN; independentdatedevidencerequired; nopredictions';ring=E.SubElement(E.SubElement(E.SubElement(pm,'Polygon'),'outerBoundaryIs'),'LinearRing');E.SubElement(ring,'coordinates').text=' '.join(f'{x},{y},0' for x,y in f['geometry']['coordinates'][0])
 E.ElementTree(kml).write(review/'sites.kml',encoding='utf-8',xml_declaration=True)
 (review/'README.md').write_text('''# Independent blinded interpretation\nUse sites.kml in Google Earth/QGIS. These neutral search windows are NOT ground-truth polygons. Work independently using authorized dated evidence; do not open coordinator-only outputs/predictions. Review_A/B are empty, not approvals. Record exact image IDs/dates and rights; if unavailable record UNKNOWN/REJECT. Cause options:mining / agriculture / construction / stable / other / uncertain. Visible change:YES / NO / UNCERTAIN. Decisions:ACCEPT_FOR_ADJUDICATION / UNKNOWN / REJECT. Draw conservative polygons in WGS84, record positional uncertainty, quality and confidence. A second independent reviewer and adjudication must satisfy existing REAL_REFERENCE_PROTOCOL; visible disturbance alone cannot establish mining or legality. No raw Planet/NRSC files or panels are included; exact-product reviewer permission remains blocked. Original Sentinel inputs are shared-source context, not automatically independent validation. Historical Maus/2019/leases are locators, not dated change labels. Existing30 responses remain preserved separately. No prior responses, scores or sampling-context classes appear here.\n''',encoding='utf-8')
 (OUT/'coordinator-only').mkdir();save(OUT/'coordinator-only/patch-links.json',patch_results)
 payload=dict(schema=1,frozen_method='Pair-onlyadaptive60,min4; no exposed-cohort tuning',patches={k:dict(candidates=len(v['candidates']),linked=sum(bool(f['properties']['stations']) for f in v['candidates'])) for k,v in patch_results.items()},reaches=reaches,river=brahmani,rainfall_context=adjusted,reference=dict(sites=len(items),labels=0,status='PENDING',review_path=str(review)),operational_alerts=0,accuracy=None,regulatory_limits='NGDR2022mappedleasesonly; completeness,currentrightsandpositionalaccuracyunverified; outsidecoverageUNKNOWN; no illegality inference',discrimination='Agriculture145.53ha/9.94% vs mining72.63ha/2.01%; limited specificity; baseline preserved')
 save(OUT/'snapshot.json',payload)
 for pid,content in patch_results.items():save(OUT/(pid+'.json'),content)
 save(OUT/'provenance.json',dict(network_requests=0,training=False,inputs={str(p):sha(p) for p in [base/'dir.npy',base/'reaches.json',Path('docs/reports/phase23m-routing-audit.json'),ORIGINAL/'manifest.json',EXTERNAL/'integrity-complete.json',Path('docs/reports/human-review-consensus.json'),Path('outputs/phase12d_brahmani/comparison.csv')]},ngdr=sources))
 save(OUT/'integrity.json',{p.relative_to(OUT).as_posix():sha(p) for p in OUT.rglob('*') if p.is_file()})
 print(json.dumps(dict(candidates=len(rows),development=sum(r['dataset']=='development' for r in rows),external=sum(r['dataset']=='external' for r in rows),lease_counts={k:sum(r['lease_screen']==k for r in rows) for k in sorted({r['lease_screen'] for r in rows})},reaches=reaches,review_sites=len(items),rainfall=adjusted)))

def files(root):
 folder=Path(root)/OUT
 if not(folder/'integrity.json').exists():return {}
 studio_files(root)
 for n,h in json.loads((folder/'integrity.json').read_bytes()).items():
  p=(folder/n).resolve()
  if not p.is_relative_to(folder.resolve()) or sha(p)!=h:raise ValueError('Final integration cache changed')
 for p,h in json.loads((folder/'provenance.json').read_bytes())['inputs'].items():
  if sha(Path(root)/p)!=h:raise ValueError('Final integration source changed')
 contract=folder/'completion/source-contract.json'
 if contract.exists():
  for p,h in json.loads(contract.read_bytes()).items():
   if sha(Path(root)/p)!=h:raise ValueError('Final source contract changed')
 brahmani_snapshot(Path(root)/'outputs/phase12d_brahmani/comparison.csv')
 assets={'investigation-links/'+p.name:('application/json',p.read_bytes()) for p in folder.glob('*.json') if p.name not in ['integrity.json','provenance.json']}
 extra=folder/'catchment-context'
 if (extra/'integrity.json').exists():
  receipt=json.loads((extra/'integrity.json').read_bytes())
  if sha(Path(root)/receipt['source'])!=receipt['source_sha256'] or sha(extra/'map-context.json')!=receipt['map_sha256'] or sha(extra/'intersections.csv')!=receipt['csv_sha256']:raise ValueError('Catchment context changed')
  for pid,context in json.loads((extra/'map-context.json').read_bytes()).items():
   key='investigation-links/'+pid+'.json'
   if key not in assets:raise ValueError('Unknown context site')
   data=json.loads(assets[key][1]);data['map_context']=context;assets[key]=('application/json',json.dumps(data).encode())
 return assets
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--verify',action='store_true');a=p.parse_args()
 if a.verify:print(json.dumps(dict(verified_assets=len(files('.')),network_requests=0,training=False)))
 else:run()
