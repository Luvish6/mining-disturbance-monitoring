"""Offline, lossless publication subset. No acquisition, scoring, fitting or label generation."""
import argparse,ast,csv,hashlib,json,shutil,zipfile
from collections import Counter
from pathlib import Path
import numpy as np
import rasterio
from affine import Affine
from shapely.geometry import box
from src.phase3.spatial import partition

ROOT=Path(__file__).resolve().parents[1]
PRIVATE=ROOT/'outputs/phase25/datasets/minechange-india-investigation-v3_1'
PARENT=ROOT/'outputs/phase25/datasets/minechange-india-multiclass-v2'
SUP=ROOT/'outputs/phase25/datasets/competing-supplement-v1'
OUT=ROOT/'outputs/public_dataset/MineChange-India-v1.0'
PACKAGE=OUT/'MineChange-India-v1.0'
QA=ROOT/'outputs/phase25/qa/public-dataset-release-v1'
TITLE='MineChange-India: A Multi-Sensor Weakly Annotated Dataset for Mining-Related Land Disturbance Research'
MANIFEST_SHA='ce8279c4cab99b9295b2cafa31eff298fea24abeee648eaa64982606403a3106'
QUALITY=['before_optical_count','after_optical_count','before_sar_count','after_sar_count','before_dw_count','after_dw_count','fire_before_count','fire_after_count']
EXCLUDED={'ngdr_lithology_code':'NGDR redistribution unresolved','ngdr_lease_presence':'NGDR redistribution unresolved','fire_history':'entirely missing; no fire absence inferred','roads':'entirely missing; OSM/other source not released','geology':'entirely missing legacy context','mining_context':'entirely missing legacy context','burn_before':'entirely missing; no observed unburned classification','burn_after':'entirely missing; preserved only as missing annotation dependency'}
FOLLOW=['follow_B4','follow_B3','follow_B2','follow_NDVI','follow_BSI','follow_NDWI','follow_count']
ANNOTATION=FOLLOW+['temporal_persistence']+[s+'_'+p+'_'+b for s in ['before','after'] for p in ['early','late'] for b in ['NDVI','BSI','count']]+['follow_built','follow_crops','follow_dw_count','burn_after']
WINDOWS={'before':['2023-11-01','2024-04-01'],'after':['2024-11-01','2025-04-01'],'follow':['2025-11-01','2026-04-01']}
CLASSES={'0':'potentially stable hypothesis','1':'persistent unattributed exposure; NOT mining attribution','2':'agriculture-context temporal variability; NOT verified agriculture','3':'construction-context transition; NOT verified construction','4':'other transient unattributed disturbance','255':'uncertain / ignore'}
SOURCES={
 'sentinel':dict(collections=['COPERNICUS/S1_GRD','COPERNICUS/S2_SR_HARMONIZED'],license='Copernicus Sentinel legal notice',url='https://sentinels.copernicus.eu/documents/247904/690755/Sentinel_Data_Legal_Notice',native='S1 GRD spacing10m/effective resolution not certified; S2 optical10/20m',attribution='Contains modified Copernicus Sentinel data 2023-2026'),
 'srtm':dict(collections=['USGS/SRTMGL1_003'],license='NASA/USGS public-domain data / JPL use policy',url='https://developers.google.com/earth-engine/datasets/catalog/USGS_SRTMGL1_003',native='30m; February2000',attribution='NASA/USGS/JPL SRTM GL1 v3; doi:10.5067/MEaSUREs/SRTM/SRTMGL1.003'),
 'worldcover':dict(collections=['ESA/WorldCover/v200/2021'],license='CC-BY-4.0',url='https://developers.google.com/earth-engine/datasets/catalog/ESA_WorldCover_v200',native='10m;2021',attribution='ESA WorldCover project2021 v200; doi:10.5281/zenodo.7254221'),
 'chirps':dict(collections=['UCSB-CHG/CHIRPS/DAILY'],license='public domain; copyright waived',url='https://chc.ucsb.edu/data/chirps',native='0.05degree; daily seasonal totals',attribution='Climate Hazards Center, CHIRPS v2; Funk et al.2015 doi:10.1038/sdata.2015.66'),
 'jrc':dict(collections=['JRC/GSW1_4/GlobalSurfaceWater'],license='Copernicus free use with acknowledgment',url='https://developers.google.com/earth-engine/datasets/catalog/JRC_GSW1_4_GlobalSurfaceWater',native='30m;1984-2021 occurrence',attribution='Source: EC JRC/Google; Pekel et al.2016 doi:10.1038/nature20584'),
 'dw':dict(collections=['GOOGLE/DYNAMICWORLD/V1'],license='CC-BY-4.0',url='https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_DYNAMICWORLD_V1',native='10m; paired seasonal probability medians',attribution='This dataset is produced for the Dynamic World Project by Google in partnership with National Geographic Society and the World Resources Institute. Contains modified Copernicus Sentinel data. Brown et al.2022 doi:10.1038/s41597-022-01307-4'),
 'modis':dict(collections=['MODIS/061/MCD64A1'],license='NASA LP DAAC unrestricted use/sale/redistribution',url='https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MCD64A1',native='500m; monthly. Burn flags unavailable here; counts only',attribution='NASA LP DAAC MCD64A1.061; doi:10.5067/MODIS/MCD64A1.061')}

def sha(path):
 with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(path,data):
 path.parent.mkdir(parents=True,exist_ok=True)
 path.write_text(json.dumps(data,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def text(path,value):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(value,encoding='utf-8')
def csvout(path,rows):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def inventory(root):
 inv=json.loads((root/'integrity.json').read_bytes())
 for name,expected in inv.items():
  p=(root/name).resolve()
  if not p.is_relative_to(root.resolve()) or sha(p)!=expected:raise ValueError('Private source integrity failure')
 return inv

def check_spatial(rows):
 groups={};seen=set();geoms=[]
 for row in rows:
  if row['split'] not in ['train','validation'] or row['split']!=partition(row['group_id']):raise ValueError('Frozen split violation / TEST')
  if row['patch_id'] in seen or groups.get(row['group_id'],row['split'])!=row['split']:raise ValueError('Duplicate/group leakage')
  seen.add(row['patch_id']);groups[row['group_id']]=row['split']
  if row['crs']!='EPSG:32646' or row['shape']!=[32,32]:raise ValueError('Unexpected grid')
  a=Affine(*row['affine']);g=box(*row['bounds']);bx,by=map(int,row['group_id'].split(':'))
  if (a.a,a.b,a.d,a.e)!=(30,0,0,-30) or list(box(a.c,a.f-960,a.c+960,a.f).bounds)!=row['bounds'] or not box(bx*5000+120,by*5000+120,(bx+1)*5000-120,(by+1)*5000-120).covers(g):raise ValueError('Grid/core mismatch')
  for previous,split in geoms:
   if g.intersection(previous).area>0 or (split!=row['split'] and g.distance(previous)<240):raise ValueError('Spatial overlap / buffer violation')
  geoms.append((g,row['split']))

def metadata_only(value):
 # Explicit public observation metadata fields; no private orders, URLs, identities or candidate predictions.
 if not isinstance(value,dict):return {}
 out={}
 for k,v in value.items():
  if isinstance(v,dict):
   z=metadata_only(v)
   if z:out[k]=z
  elif k in [s+suffix for s in ['s1','s2','dw','fire','rain'] for suffix in ['_ids','_dates_ms']]+['window','direction','relative_orbit','native_support']:
   out[k]=v
 return out

def definition(name):
 if name in ['slope','elevation']:return ('srtm','degrees' if name=='slope' else 'm','terrain context; not current disturbance')
 if name=='land_cover':return ('worldcover','categorical code','2021 historical class; not independently verified current land cover')
 if name=='rainfall':return ('chirps','mm','AFTER seasonal total minus BEFORE seasonal total; coarse context')
 if name=='surface_water':return ('jrc','percent','historical water occurrence; masked missing outside valid support')
 if 'fire_' in name or name.startswith('burn_'):return ('modis','observation count' if 'count' in name else 'binary flag','0 counts are not evidence of no fire; burn flags missing')
 if any(k in name for k in ['crops','built','bare','dw_count']) or name in ['before_water','after_water']:return ('dw','count' if 'count' in name else 'probability0-1','model-derived seasonal context, not reference truth')
 if name.endswith('count'):return ('sentinel','observation count','quality diagnostic only; not a predictive input')
 if 'VV' in name or 'VH' in name:return ('sentinel','dB','seasonal radar composite or signed AFTER-minus-BEFORE dB')
 if any(b in name for b in ['B2','B3','B4']):return ('sentinel','surface reflectance','inherited composite scaling; no additional normalization')
 return ('sentinel','unitless','inherited spectral index or signed difference; raw NIR/SWIR not supplied')

def raster(path,a,row,names,nodata=-9999):
 a=np.asarray(a);a=a[None] if a.ndim==2 else a
 dtype='uint8' if a.dtype==np.uint8 else 'float32'
 if dtype=='float32' and not np.array_equal(a.astype('float32').astype(a.dtype),a,equal_nan=True):raise ValueError('Lossy float conversion')
 path.parent.mkdir(parents=True,exist_ok=True)
 with rasterio.open(path,'w',driver='GTiff',width=32,height=32,count=len(a),dtype=dtype,crs=row['crs'],transform=Affine(*row['affine']),nodata=nodata,compress='deflate') as ds:
  ds.write(np.where(np.isfinite(a),a,nodata).astype(dtype));ds.descriptions=tuple(names)
  ds.update_tags(license='CC-BY-4.0 compilation; upstream source notices retained',label_semantics='WEAK_ALGORITHMIC_HYPOTHESES_NOT_REFERENCE',mining_attribution='UNKNOWN')

def label_dependency_audit():
 records=[];functions=[]
 for name,fn in [('src/phase25/multiclass.py','evidence'),('src/phase25/competing_classes.py','competing_evidence')]:
  p=ROOT/name;tree=ast.parse(p.read_text(encoding='utf-8-sig'));f=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name==fn)
  constants={x.value for x in ast.walk(f) if isinstance(x,ast.Constant) and isinstance(x.value,str)}
  if any(any(t in x.lower() for t in ['ngdr','lithology','lease','planet','bhoonidhi','nrsc','indiasat']) for x in constants):raise ValueError('Unapproved annotation dependency')
  functions.append(ast.unparse(f));records.append(dict(source=name,sha256=sha(p),function=fn,status='OPEN_SOURCE_INPUTS_ONLY_NO_NGDR_OR_LICENSED_IMAGERY'))
 return records,'import numpy as np\n\n'+'\n\n'.join(functions)+'\n'

def label_generation_config():
 path=ROOT/'outputs/phase25/datasets/multiclass-context-v1/frozen_plan.json'
 original=json.loads(path.read_bytes());parent=json.loads((PARENT/'manifest.json').read_bytes())
 if sha(path)!=parent['config_sha256']:raise ValueError('Historical label configuration changed')
 return dict(schema='mci-weak-rules-release/1',source_config_sha256=sha(path),thresholds=original['thresholds'],parent_rule='evidence',supplement_rule='competing_evidence',supplement_constants='Preserved exactly in examples/weak_label_rules.py',labels_copied_not_regenerated=True)


def build():
 if OUT.exists() or QA.exists():raise FileExistsError('Never overwrite an existing release/verification directory')
 if shutil.disk_usage(ROOT).free<512*1024**2:raise ValueError('Need512MiB free for package and extracted verification')
 if sha(PRIVATE/'manifest.json')!=MANIFEST_SHA:raise ValueError('Frozen82patch manifest changed')
 private_inv=inventory(PRIVATE);inventory(PARENT);inventory(SUP)
 m=json.loads((PRIVATE/'manifest.json').read_bytes());pm=json.loads((PARENT/'manifest.json').read_bytes());sup=json.loads((SUP/'extension_manifest.json').read_bytes());check_spatial(m['patches'])
 if not m['test_sealed'] or len(m['patches'])!=82:raise ValueError('Dataset identity failure')
 audit,rules=label_dependency_audit();names=[n for n in m['model_input_bands'] if n not in EXCLUDED and n not in QUALITY]
 if len(names)!=33:raise ValueError('Unexpected eligible predictor contract')
 OUT.mkdir(parents=True);PACKAGE.mkdir();QA.mkdir(parents=True)
 patch_rows=[];counts={};support=Counter();ann_support=Counter();class_groups={};provenance=[];polygons=[]
 for row in m['patches']:
  pid=row['patch_id'];src=PRIVATE/row['folder'];dest=PACKAGE/'patches'/pid;dest.mkdir(parents=True)
  if sha(ROOT/row['source_observations'])!=row['source_sha256'] or sha(ROOT/row['weak_labels_source'])!=row['weak_labels_sha256']:raise ValueError('Parent payload changed')
  with np.load(src/'model_ready.npz',allow_pickle=False) as z:
   original=z['features'];y=z['weak_labels'].copy();valid=z['label_valid'].copy()
   if original.shape!=(45,32,32) or not np.array_equal(z['validity'],np.isfinite(original)) or not np.isin(y,[0,1,2,3,4,255]).all() or not np.array_equal(valid,y!=255):raise ValueError('Private array/label contract')
   x=np.stack([original[m['model_input_bands'].index(n)] for n in names]).astype('float32')
   if not np.array_equal(x,np.stack([original[m['model_input_bands'].index(n)] for n in names]),equal_nan=True):raise ValueError('Lossy source subset')
  with rasterio.open(ROOT/row['weak_labels_source']) as ds:
   if not np.array_equal(y,ds.read(1)):raise ValueError('Inherited weak mask changed')
  with rasterio.open(ROOT/row['source_observations']) as ds:
   if ds.shape!=(32,32) or ds.crs.to_string()!=row['crs'] or list(ds.transform)[:6]!=row['affine']:raise ValueError('Source grid mismatch')
   band_names=list(ds.descriptions)
   is_supp=pid.startswith('mci_supp_')
   if is_supp:
    receipt_path=(ROOT/row['source_observations']).parent/'source_receipt.json';receipt=json.loads(receipt_path.read_bytes());expected=next(p for p in sup['new_train_patches'] if p['patch_id']==pid)['source_receipt_sha256']
    if sha(receipt_path)!=expected:raise ValueError('Supplement band identity failure')
    band_names=receipt['bands']
   elif not all(band_names):raise ValueError('Unverified band order')
   if len(band_names)!=ds.count or len(set(band_names))!=ds.count:raise ValueError('Ambiguous source channels')
   get=lambda n:np.where(((a:=ds.read(band_names.index(n)+1).astype('float32'))==-9999)|(a==ds.nodata),np.nan,a) if n in band_names else np.full((32,32),np.nan,dtype='float32')
   q=np.stack([get(n) for n in QUALITY]);ann=np.stack([get(n) for n in ANNOTATION])
  if np.isinf(x).any() or np.isinf(q).any() or np.isinf(ann).any():raise ValueError('Infinite data')
  for n in EXCLUDED:
   if n not in ['ngdr_lithology_code','ngdr_lease_presence'] and np.isfinite(original[m['model_input_bands'].index(n)]).any():raise ValueError('Expected missing-field gate changed')
  np.savez_compressed(dest/'sample.npz',features=x,validity=np.isfinite(x),weak_labels=y,label_valid=valid,quality_counts=q,quality_validity=np.isfinite(q),affine=np.asarray(row['affine']),crs=np.asarray(row['crs']))
  np.savez_compressed(dest/'annotation_inputs.npz',values=ann,validity=np.isfinite(ann))
  raster(dest/'features.tif',x,row,names);raster(dest/'validity.tif',np.isfinite(x).astype('uint8'),row,names,nodata=255);raster(dest/'weak_labels.tif',y,row,['WEAK_CLASS_NOT_REFERENCE'],nodata=255)
  pr={k:row[k] for k in ['patch_id','split','group_id','crs','affine','bounds','shape']};pr.update(sample='patches/'+pid+'/sample.npz',annotation_inputs='patches/'+pid+'/annotation_inputs.npz',geotiff='patches/'+pid+'/features.tif',labels='patches/'+pid+'/weak_labels.tif',status='UNKNOWN',independent_reference=False,windows=WINDOWS)
  class_count={str(c):int((y==c).sum()) for c in [0,1,2,3,4,255]};pr['weak_counts']=class_count;patch_rows.append(pr);counts.setdefault(row['split'],Counter()).update(class_count)
  for k,v in class_count.items():
   if v:class_groups.setdefault(row['split'],{}).setdefault(k,set()).add(row['group_id'])
  for i,n in enumerate(names):support[n]+=int(np.isfinite(x[i]).sum())
  for i,n in enumerate(ANNOTATION):ann_support[n]+=int(np.isfinite(ann[i]).sum())
  proof=dict(patch_id=pid,source_observations_sha256=row['source_sha256'],source_weak_mask_sha256=row['weak_labels_sha256'],original_scene_ids_status='EXACT_CACHED_EXPORT_METADATA' if is_supp else 'INCOMPLETE_LEGACY_ORIGINAL_IDS',original_scene_ids=None,source_collections=SOURCES,grid=pr['affine'],source_attribution='See ATTRIBUTION.md; no restricted sensor inputs',provenance_limit='Collections/windows/producer-code/hash lineage established; original legacy individual scenes not certified. Current-query identities are NOT substituted for original sources.')
  if is_supp:proof['original_scene_ids']=metadata_only(receipt['source_metadata'])
  else:
   base=next(p for p in pm['patches'] if p['patch_id']==pid);old=json.loads((PARENT/'source_provenance'/Path(base['provenance']).name).read_bytes());proof['legacy_receipt_sha256']=sha(PARENT/'source_provenance'/Path(base['provenance']).name);proof['original_observation_summary']=old['original'];proof['followup_scene_ids']=None
  write(PACKAGE/'provenance'/f'{pid}.json',proof);provenance.append(dict(patch_id=pid,status=proof['original_scene_ids_status']))
  a,b,c,d,e,f=row['affine'];ring=[[c,f],[c,f-960],[c+960,f-960],[c+960,f],[c,f]];polygons.append(dict(type='Feature',geometry=dict(type='Polygon',coordinates=[ring]),properties=dict(patch_id=pid,split=row['split'],group_id=row['group_id'])))
 stats=dict(patches=82,patches_by_split=dict(Counter(p['split'] for p in patch_rows)),groups_by_split={s:len({p['group_id'] for p in patch_rows if p['split']==s}) for s in counts},predictor_features=33,quality_fields=QUALITY,annotation_only_slots=len(ANNOTATION),populated_annotation_slots=sum(v>0 for v in ann_support.values()),source_feature_slots=45,preserved_source_populated_slots=37,excluded_original_fields=EXCLUDED,pixel_cells=82*1024,footprint_area_ha=82*1024*.09,class_counts={s:dict(v) for s,v in counts.items()},class_group_support={s:{c:len(g) for c,g in classes.items()} for s,classes in class_groups.items()},feature_valid_cells=dict(support),annotation_valid_cells=dict(ann_support),provenance_status_counts=dict(Counter(p['status'] for p in provenance)),verified_mining_labels=0,operational_alerts=0)
 write(PACKAGE/'statistics.json',stats)
 manifest=dict(title=TITLE,version='1.0',crs='EPSG:32646',patch_shape=[32,32],grid_m=30,predictor_bands=names,quality_bands=QUALITY,annotation_only_bands=ANNOTATION,classes=CLASSES,source_manifest_sha256=MANIFEST_SHA,source_commit='82151a67714ec9f6959bf95ea636ddb29ffe3bd9',weak_label_semantics='WEAK_ALGORITHMIC_HYPOTHESES_NOT_REFERENCE',test_sealed=True,test_included=False,patches=patch_rows)
 write(PACKAGE/'manifest.json',manifest)
 for split in ['train','validation']:
  text(PACKAGE/'splits'/f'{split}.jsonl',''.join(json.dumps(p,separators=(',',':'))+'\n' for p in patch_rows if p['split']==split))
 from rasterio.warp import transform_geom
 for feature in polygons:feature['geometry']=transform_geom('EPSG:32646','EPSG:4326',feature['geometry'])
 write(PACKAGE/'footprints.geojson',dict(type='FeatureCollection',features=polygons))
 dictionary=[]
 for n in m['model_input_bands']:
  source,unit,note=definition(n);role='excluded' if n in EXCLUDED else 'quality' if n in QUALITY else 'predictor'
  dictionary.append(dict(source_slot=n,release_role=role,release_index=names.index(n) if n in names else '',source=source if n not in EXCLUDED else 'withheld',units=unit,valid_cells=support.get(n,''),native_support=SOURCES[source]['native'] if n not in EXCLUDED else 'not released',note=EXCLUDED.get(n,note)))
 csvout(PACKAGE/'feature_dictionary.csv',dictionary);csvout(PACKAGE/'annotation_dictionary.csv',[dict(name=n,role='ANNOTATION_ONLY_NOT_PREDICTOR',valid_cells=ann_support[n],note='Retrospective or auxiliary weak-label input; missing is not zero') for n in ANNOTATION])
 rights=dict(checked_on='2026-11-29',sources=SOURCES,eligible_patches=82,source_identity_interpretation='80legacy patches have incomplete original scene IDs; source family, windows, producer lineage and bytes are established. These gaps limit scientific reproducibility, not the cited open redistribution grants. No original-ID certification invented.',excluded=EXCLUDED,excluded_products=['NGDR','CoRE/IndiaSATv4','Bhuvan numeric layers','NRSC/Planet and derivatives','Maus-derived/static mining labels','reviewer identities/decisions','sealed TEST','checkpoints'],label_dependencies=audit,annotation_attribution='Copied unchanged; S1/S2, Dynamic World and WorldCover for supplement; missing MODIS burns yield no fire evidence. No excluded-source derivatives retained.',upload_authorized=False)
 write(PACKAGE/'rights_and_provenance_audit.json',rights);text(PACKAGE/'examples/weak_label_rules.py',rules);write(PACKAGE/'weak_label_generation_config.json',label_generation_config())
 documentation(stats,manifest,rights)
 visualizations(patch_rows,names)
 checksums={p.relative_to(PACKAGE).as_posix():sha(p) for p in sorted(PACKAGE.rglob('*')) if p.is_file()};write(PACKAGE/'checksums.json',checksums);text(PACKAGE/'SHA256SUMS',''.join(h+'  '+name+'\n' for name,h in checksums.items()))
 archive=OUT/'MineChange-India-v1.0.zip'
 with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for p in sorted(PACKAGE.rglob('*')):
   if p.is_file():z.write(p,Path(PACKAGE.name)/p.relative_to(PACKAGE))
 result=verify(archive)
 for name,digest in private_inv.items():
  if sha(PRIVATE/name)!=digest:raise ValueError('Private dataset modified during packaging')
 result.update(zip_path=archive.relative_to(ROOT).as_posix(),zip_bytes=archive.stat().st_size,zip_sha256=sha(archive),private_files_unchanged=len(private_inv),statistics=stats,upload_performed=False)
 write(OUT/'verification.json',result);text(OUT/'MineChange-India-v1.0.zip.sha256',sha(archive)+'  '+archive.name+'\n');print(json.dumps(result,indent=2))


def documentation(stats,m,rights):
    # Release-specific templates use measured package statistics.
    from scripts.public_dataset_docs import write_docs
    write_docs(PACKAGE,TITLE,stats,m,rights)


def visualizations(rows,names):
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 from matplotlib.colors import ListedColormap
 selected=[]
 for split in ['train','validation']:
  subset=[r for r in rows if r['split']==split]
  selected.extend([next(r for r in subset if any(r['weak_counts'][k] for k in ['1','2','4'])),next(r for r in subset if not any(r['weak_counts'][k] for k in ['1','2','4']))])
 fig,axs=plt.subplots(len(selected),3,figsize=(9,10));cmap=ListedColormap(['#527f65','#c88838','#6ba3cf','#ad6aa6','#dc705a','#d7d7d7'])
 for i,row in enumerate(selected):
  with np.load(PACKAGE/row['sample'],allow_pickle=False) as z:x=z['features'];y=z['weak_labels'];display=y.copy();display[y==255]=5
  for j,season in enumerate(['before','after']):
   rgb=np.stack([x[names.index(season+'_'+b)] for b in ['B4','B3','B2']],-1);rgb=np.clip(np.nan_to_num(rgb)/.3,0,1);axs[i,j].imshow(rgb);axs[i,j].set_title(season+' RGB (0-0.3 stretch)',fontsize=9)
  axs[i,2].imshow(display,cmap=cmap,vmin=-.5,vmax=5.5,interpolation='nearest');axs[i,2].set_title('Unverified weak mask; gray=ignore',fontsize=9)
  for ax in axs[i]:ax.set_xticks([]);ax.set_yticks([])
  axs[i,0].set_ylabel(row['split']+' / '+row['patch_id'],fontsize=7)
 fig.suptitle('MineChange-India | unchanged weak hypotheses, NOT mining ground truth',fontsize=11);fig.tight_layout();(PACKAGE/'previews').mkdir();fig.savefig(PACKAGE/'previews/representative_patches.png',dpi=180);plt.close(fig)


def verify(archive):
 root=QA/'extracted';existing=root.exists();root.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(archive) as z:
  if z.testzip() is not None:raise ValueError('Archive CRC failure')
  for info in z.infolist():
   p=(root/info.filename).resolve()
   if not p.is_relative_to(root.resolve()) or (info.external_attr>>16)&0o170000==0o120000:raise ValueError('Unsafe archive member')
  if not existing:z.extractall(root)
  elif {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}!=set(z.namelist()):raise ValueError('Unexpected extracted member inventory')
  else:
   for info in z.infolist():
    with z.open(info) as source:
     if hashlib.file_digest(source,'sha256').hexdigest()!=sha(root/info.filename):raise ValueError('Archive/extraction byte mismatch')
 pkg=root/'MineChange-India-v1.0';checks=json.loads((pkg/'checksums.json').read_bytes())
 for name,digest in checks.items():
  p=(pkg/name).resolve()
  if not p.is_relative_to(pkg.resolve()) or sha(p)!=digest:raise ValueError('Extracted integrity mismatch')
 m=json.loads((pkg/'manifest.json').read_bytes());check_spatial(m['patches'])
 if len(m['patches'])!=82 or Counter(r['split'] for r in m['patches'])!={'train':70,'validation':12}:raise ValueError('Release population mismatch')
 if len(m['predictor_bands'])!=33 or len(set(m['predictor_bands']))!=33:raise ValueError('Feature dictionary mismatch')
 for r in m['patches']:
  with np.load(pkg/r['sample'],allow_pickle=False) as z:
   if z['features'].shape!=(33,32,32) or not np.array_equal(np.isfinite(z['features']),z['validity']) or not np.array_equal(z['weak_labels']!=255,z['label_valid']):raise ValueError('Loader contract mismatch')
   with rasterio.open(pkg/r['geotiff']) as ds:
    a=ds.read(masked=True).filled(np.nan)
    if not np.array_equal(a,z['features'],equal_nan=True) or list(ds.descriptions)!=m['predictor_bands'] or list(ds.transform)[:6]!=r['affine'] or ds.crs.to_string()!=r['crs']:raise ValueError('GeoTIFF/NPZ alignment mismatch')
 if any(n in m['predictor_bands'] for n in EXCLUDED) or set(m['predictor_bands'])&set(ANNOTATION):raise ValueError('Restricted/future predictor leakage')
 for p in pkg.rglob('*'):
  if p.is_file() and p.suffix in ['.json','.jsonl','.md','.py','.cff','.csv']:
   content=p.read_text(encoding='utf-8')
   if 'C:\\Users\\' in content or 'C:\\Projects\\' in content or 'refresh_token' in content or 'access_token' in content:raise ValueError('Private content detected')
 return dict(crc_pass=True,extraction_pass=True,checksums_verified=len(checks),patches_loaded=82,georeferencing_pass=True,spatial_split_pass=True,test_payloads_included=False,restricted_layers_included=False,weak_labels_unmodified=True)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--verify',action='store_true');args=p.parse_args()
 if args.verify:print(json.dumps(verify(OUT/'MineChange-India-v1.0.zip'),indent=2))
 else:build()
