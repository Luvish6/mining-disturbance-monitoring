"""Export final documentation inputs from saved results; never rerun experiments."""
import json,csv,shutil
from pathlib import Path
import numpy as np
from src.phase25.core_reference import save,table
from src.phase25.dataset import sha
from src.phase25.external_cohort import ROOT as EXTERNAL,ORIGINAL
from scripts.final_investigation import OUT,files

def run():
 files('.');dest=OUT/'completion';dest.mkdir(exist_ok=False)
 from scripts.audit_review_package import validate_archive,validate_s2_metadata
 review=Path('outputs/phase23i_review');cross=json.loads((review/'crosswalk.json').read_bytes());ids=[r['review_id'] for r in cross];metadata=json.loads((review/'s2_10m/metadata.json').read_bytes());validate_s2_metadata(metadata,ids);hashes=validate_archive(review/'share_reviewer_B.zip',review/'chips10',ids)
 save(dest/'existing-sentinel-review-evidence.json',dict(items=30,source='Sentinel-2 only; no Planet',shared_model_input=True,independence='NOT_ESTABLISHED',authorized_source_zip=str(review/'share_reviewer_B.zip'),zip_sha256=sha(review/'share_reviewer_B.zip'),source_scene_metadata=metadata,chip_sha256=hashes,raw_planet_or_nrsc_included=False))
 inventory=[]
 for s in json.loads((EXTERNAL/'plan.json').read_bytes())['sites']:
  m=json.loads((EXTERNAL/s['id']/'metadata.json').read_bytes());inventory.append(dict(site_id=s['id'],source='Sentinel-1/2 model-input context; NOT independent reference imagery',before=m['before'],after=m['after'],independent_reference='PENDING'))
 save(dest/'external-observation-inventory.json',inventory)
 m=json.loads((ORIGINAL/'manifest.json').read_bytes());counts={};support={};totals={}
 for r in m['patches']:
  with np.load(ORIGINAL/r['folder']/'model_ready.npz') as z:
   y=z['weak_labels'];u,n=np.unique(y,return_counts=True)
   for c,v in zip(u,n):counts[str(int(c))]=counts.get(str(int(c)),0)+int(v)
   if r['split'] not in support:support[r['split']]={}
   for c,v in zip(u,n):support[r['split']][str(int(c))]=support[r['split']].get(str(int(c)),0)+int(v)
   totals[r['split']]=totals.get(r['split'],0)+1
 release=json.loads((EXTERNAL/'original_release_readiness.json').read_bytes());save(dest/'release-manifest.json',dict(version='PREPARED_NOT_PUBLISHED',original_manifest_sha256=sha(ORIGINAL/'manifest.json'),patches=82,split_counts=totals,weak_pixel_counts=counts,split_weak_pixel_counts=support,feature_names=m['model_input_bands'],source_rights=release,upload_authorized=False,independent_mining_labels=0))
 # Existing figures are copied byte-for-byte, not recalculated.
 figs=dest/'figures';figs.mkdir()
 previous=Path('outputs/phase25/experiments/external-context-evaluation-v1')
 for name in ['threshold_contexts.png','ablation_contexts.png']:shutil.copyfile(previous/name,figs/name)
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 reaches=list(csv.DictReader((OUT/'reach-exposure.csv').open()));fig,ax=plt.subplots(figsize=(8,4),layout='constrained');ax.bar([r['station'].split('-')[1] for r in reaches],[float(r['candidate_ha']) for r in reaches],color='#237f85');ax.set(ylabel='Assigned upstream candidate area (ha)',title='Current weighted candidates: modelled exposure only\nRepresentative-point routing; cumulative reaches are not independent');fig.savefig(figs/'meghalaya_exposure.png',dpi=200);plt.close(fig)
 architecture='''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="480" viewBox="0 0 1200 480"><rect width="1200" height="480" fill="white"/><style>text{font-family:Arial,sans-serif;fill:#142c43;font-size:16px}.box{fill:#edf5f4;stroke:#237f85;stroke-width:2}.arrow{stroke:#334b63;stroke-width:2;fill:none}</style><defs><marker id="a" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8" fill="#334b63"/></marker></defs><text x="25" y="32" font-size="22">MineChange-India: observed disturbance, investigation and river observability</text><g><rect class="box" x="25" y="65" width="250" height="100"/><text x="40" y="95">Frozen Sentinel-1/2 seasons</text><text x="40" y="120">Masks, common support, CRS</text><text x="40" y="145">Source provenance and hashes</text><rect class="box" x="330" y="65" width="250" height="100"/><text x="345" y="95">Physical evidence contributions</text><text x="345" y="120">Equal / physical / adaptive</text><text x="345" y="145">Coverage + competing explanations</text><rect class="box" x="635" y="65" width="250" height="100"/><text x="650" y="95">UNKNOWN candidate polygons</text><text x="650" y="120">Historical lease screening</text><text x="650" y="145">No mining or illegality labels</text><rect class="box" x="330" y="240" width="250" height="115"/><text x="345" y="270">Independent blinded review</text><text x="345" y="295">Rights, dates, position, adjudication</text><text x="345" y="320">PENDING: accuracy undefined</text><rect class="box" x="635" y="240" width="250" height="115"/><text x="650" y="270">Cached D8 + reach topology</text><text x="650" y="295">Modelled downstream exposure</text><text x="650" y="320">Distance, ambiguity, exclusions</text><rect class="box" x="935" y="240" width="240" height="115"/><text x="950" y="270">River observation gates</text><text x="950" y="295">Relative NDTI + rainfall</text><text x="950" y="320">No mining causality inference</text></g><g class="arrow" marker-end="url(#a)"><path d="M275,115 L330,115"/><path d="M580,115 L635,115"/><path d="M455,165 L455,240"/><path d="M760,165 L760,240"/><path d="M885,297 L935,297"/></g><text x="25" y="410">Original82 development patches and20 frozen external contexts remain separate. TEST sealed; zero operational alerts.</text><text x="25" y="440">Agricultural confusion and negative SSL findings retained. Restricted imagery and reviewer data remain private.</text></svg>'''
 (figs/'methodology.svg').write_text(architecture,encoding='utf-8')
 save(dest/'receipt.json',dict(independent_labels=0,network_requests=0,training=False,dataset=totals,pixels=counts,existing_review_items=30,external_sites=20,outputs={p.relative_to(dest).as_posix():sha(p) for p in dest.rglob('*') if p.is_file()}))
 print(json.dumps(dict(patches=totals,weak_class_counts=counts,weak_split_counts=support,review_evidence=30,publication='BLOCKED_NO_UPLOAD')))



def catchments():
 from shapely.geometry import shape,mapping,box
 from src.phase25.external_cohort import project
 from src.phase25.ngdr_context import archives
 dest=OUT/'catchment-context';dest.mkdir(exist_ok=False);source=Path('outputs/phase25/datasets/core-nrsc-reference-v1/gee/mws_code_development_subset.json');d=json.loads(source.read_bytes())
 if d['truncated']:raise ValueError('Incomplete microwatershed source')
 units=[(f['properties']['uid'],shape(f['geometry'])) for f in d['features']];rec,_=archives('data/Indian Sources');leases=[g for g,_ in rec['leases']];rows=[];lookups={}
 plans={s['id']:s for s in json.loads((EXTERNAL/'plan.json').read_bytes())['sites']}
 for root in [ORIGINAL,EXTERNAL]:
  for patch in json.loads((root/'manifest.json').read_bytes())['patches']:
   pid=patch['patch_id'];window=project(box(*patch['bounds']),patch['crs'],'EPSG:4326');near=window.buffer(.005);file=OUT/(pid+'.json');items=json.loads(file.read_bytes());context=dict(catchments=[dict(type='Feature',geometry=mapping(g.intersection(near)),properties=dict(uid=uid)) for uid,g in units if g.intersects(near)],leases=[dict(type='Feature',geometry=mapping(g.intersection(near)),properties=dict(kind='Historicalmappedlease_NOTexcavation')) for g in leases if g.intersects(near)],historical_mine=[])
   if pid in plans and 'historical_polygon_geometry' in plans[pid]:context['historical_mine']=[dict(type='Feature',geometry=plans[pid]['historical_polygon_geometry'],properties=dict(kind='HistoricalMausTRAINfootprint_NOTchange'))]
   for f in items['candidates']:
    g=shape(f['geometry']);ids=[uid for uid,h in units if g.intersection(h).area>0];rows.append(dict(candidate_id=f['properties']['id'],patch_id=pid,microwatershed_ids=';'.join(ids),intersected_units=len(ids),coverage_status='CACHED_PATCH_CLIPPED_CONTEXT_NOT_COMPLETE_CATCHMENT' if ids else 'UNKNOWN',downstream_inference='NONE_FROM_INTERSECTION;use_separateD8model'))
   lookups[pid]=context
 table(dest/'intersections.csv',rows);save(dest/'map-context.json',lookups);save(dest/'integrity.json',dict(source=str(source),source_sha256=sha(source),map_sha256=sha(dest/'map-context.json'),csv_sha256=sha(dest/'intersections.csv')))
 print('Cached microwatershed intersections',sum(r['intersected_units']>0 for r in rows),'of',len(rows))



def final_review():
 source=OUT/'blinded-review';dest=OUT/'completion/blinded-review';dest.mkdir(exist_ok=False)
 for name in ['sites.geojson','sites.kml','aliases.json']:shutil.copyfile(source/name,dest/name)
 with (source/'review_A.csv').open(newline='',encoding='utf-8') as f:rows=list(csv.DictReader(f))
 ids=[r['review_id'] for r in rows]
 if len(ids)!=73 or len(ids)!=len(set(ids)):raise ValueError('Review identities/aliases changed')
 fields=list(rows[0])+['before_interpretation','after_interpretation','reviewer_independence_confirmation','second_review_adjudication_reference']
 for r in rows:
  for k in fields:r.setdefault(k,'')
 for name in ['review_A.csv','review_B.csv']:table(dest/name,rows)
 text=(source/'README.md').read_text(encoding='utf-8')
 text+='\nFINAL consolidated forms include separate before/after interpretation and reviewer independence/adjudication fields. All decision fields are blank. Each reviewer receives a separate empty copy; the coordinator retains completed original30 responses separately. Final sites are73 review rows, not73 independent mines. The existing30 Sentinel-only ZIP remains at outputs/phase23i_review/share_reviewer_B.zip (source audit recorded in the parent completion receipt); do not substitute shared model-input imagery for independent references. Its later follow-up view is retrospective and must not establish a 2023-25 change label. No predictions, scored candidates or coordinator context files belong in this folder. No Planet/NRSC raw pixels or panels are included.\n'
 (dest/'README.md').write_text(text,encoding='utf-8')
 save(dest/'integrity.json',{p.name:sha(p) for p in dest.iterdir() if p.is_file()})
 print('Final blinded package:73 unique review IDs, blank interpretations/decisions')



def source_contract():
 sources=['outputs/phase4a_river_feasibility/receipt.json','outputs/phase12c_brahmani/receipt.json','outputs/phase12c_brahmani/stations.csv',(ORIGINAL/'config.json').as_posix(),'outputs/phase23i_review/crosswalk.json','outputs/phase23i_review/s2_10m/metadata.json','outputs/phase23i_review/share_reviewer_B.zip']
 b=json.loads(Path(sources[1]).read_bytes())
 for station in ['Talcher upstream SW3','Talcher far downstream 2416']:sources.append('outputs/phase12c_brahmani/'+b['observations'][station]['support_raster'])
 save(OUT/'completion/source-contract.json',{p:sha(p) for p in sources})

def verify():
 files('.')
 for receipt in [OUT/'completion/receipt.json',OUT/'completion/blinded-review/integrity.json']:
  d=json.loads(receipt.read_bytes());entries=d['outputs'] if 'outputs' in d else d
  for n,h in entries.items():
   if sha(receipt.parent/n)!=h:raise ValueError('Completion artifact changed')
 print('Final completion and reviewer artifacts verified; no experiments rerun')
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--verify',action='store_true');a=p.parse_args()
 if a.verify:verify()
 else:run();catchments();final_review();source_contract()
