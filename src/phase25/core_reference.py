"""CoRE Stack/NRSC private context and blinded evidence; never label admission."""
import csv,json,zipfile,xml.etree.ElementTree as ET,posixpath,hashlib,math
from pathlib import Path
import numpy as np
from shapely.geometry import shape,box,mapping,Point
from shapely.ops import unary_union
from shapely import transform as _transform

def transform(fn,geom):
    return _transform(geom,fn,interleaved=False)

from pyproj import Transformer
from src.phase25.dataset import sha

ROOT=Path('outputs/phase25/datasets/core-nrsc-reference-v1')
DATA=Path('outputs/phase25/datasets/minechange-india-investigation-v3_1')
MINING=Path('data/Indian Sources/Mining_data_pan_india.geojson')
NEW=Path('data/Indian Sources/RA330DEC2024041844011100054PSANSTUCSRHTDF.zip')
WINDOWS={'before':['2023-11-01','2024-04-01'],'after':['2024-11-01','2025-04-01']}


def save(path,data):
    path=Path(path);raw=(json.dumps(data,indent=2,allow_nan=False)+'\n').encode()
    if path.exists():
        if path.read_bytes()!=raw:raise ValueError('Immutable receipt mismatch: '+path.name)
    else:path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)


def table(path,rows):
    with Path(path).open('x',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def catalogue(path):
    ns={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'};relkey='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id';out={}
    with zipfile.ZipFile(path) as z:
        strings=[''.join(x.itertext()) for x in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('s:si',ns)] if 'xl/sharedStrings.xml' in z.namelist() else []
        rel={x.attrib['Id']:x.attrib['Target'] for x in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
        for sheet in ET.fromstring(z.read('xl/workbook.xml')).findall('s:sheets/s:sheet',ns):
            target=rel[sheet.attrib[relkey]];file=target.lstrip('/') if target.startswith('/') else posixpath.normpath('xl/'+target);xml=ET.fromstring(z.read(file));rf=posixpath.dirname(file)+'/_rels/'+posixpath.basename(file)+'.rels';relations={e.attrib['Id']:e.attrib['Target'] for e in ET.fromstring(z.read(rf))} if rf in z.namelist() else {}
            links={e.attrib['ref']:relations[e.attrib[relkey]] for e in xml.findall('s:hyperlinks/s:hyperlink',ns) if relkey in e.attrib};rows=[]
            for row in xml.findall('s:sheetData/s:row',ns):
                cells={}
                for c in row.findall('s:c',ns):
                    v=c.find('s:v',ns);v=v.text if v is not None else ''.join(c.itertext());v=strings[int(v)] if c.attrib.get('t')=='s' else v
                    if v or c.attrib['r'] in links:cells[c.attrib['r']]=dict(value=v,hyperlink=links.get(c.attrib['r']))
                if cells:rows.append(cells)
            out[sheet.attrib['name']]=rows
    return out


def validated_points(features):
    rows=[];seen=set();duplicates=0
    for f in features:
        g=shape(f['geometry'])
        if g.geom_type!='Point' or not g.is_valid or not(-180<=g.x<=180 and -90<=g.y<=90):raise ValueError('Invalid geographic mine point')
        duplicate=g.wkb in seen;duplicates+=duplicate;seen.add(g.wkb)
        rows.append(dict(id=f.get('id'),geometry=mapping(g),properties=f.get('properties',{}),duplicate=duplicate))
    return rows,duplicates


def guarded_geometry(geom,protected):
    """Header/geometry guard only; no protected imagery or label access."""
    g=transform(Transformer.from_crs(4326,32646,always_xy=True).transform,shape(geom))
    return not any(g.intersects(p) for _,p in protected)


def prepare():
    from scripts.phase25b_cached import backup_gate
    from scripts.investigation_portal import studio_files
    from scripts.phase22n_temporal import guards
    backup_gate('D:/ResearchBackups/mining-monitoring/pre-minechange-india-20261125');studio_files(Path('.'))
    m=json.loads((DATA/'manifest.json').read_bytes());_,protected=guards()
    d=json.loads(MINING.read_bytes());rows,duplicates=validated_points(d['features']);to_geo=Transformer.from_crs(32646,4326,always_xy=True).transform
    patches=[(r,transform(to_geo,box(*r['bounds']))) for r in m['patches']]
    tagged=[r for r in rows if 'meghalaya' in str(r['properties']).lower()];overlaps=[]
    for r in rows:
        hits=[p['patch_id'] for p,g in patches if g.covers(shape(r['geometry']))]
        if hits:overlaps.append(dict(id=r['id'],patches=hits))
    compact=catalogue(ROOT/'catalogue.xlsx');save(ROOT/'catalogue-compact.json',compact)
    inventory=dict(source_sha256=sha(MINING),bytes=MINING.stat().st_size,features=len(rows),geometry='Point',crs='GeoJSON default WGS84 lon/lat (no explicit CRS member); source positional accuracy unverified',duplicate_coordinates=duplicates,unique_coordinates=len(rows)-duplicates,clearance_populated=sum(bool(r['properties'].get('state')) for r in rows),clearance_blank=sum(not r['properties'].get('state') for r in rows),meghalaya_tagged=tagged,patch_overlaps=overlaps,dates='Per-point acquisition/reference dates absent; catalogue attribution Pande et al2020',paper_roster='1431=781blank+650populated; cannot certify equality to628filtered paper clearance sites without original crosswalk',license='Catalogue: Published by Pande et al2020; re-published here. Explicit original dataset license not supplied. Private lead inventory; redistribution withheld',unknown_mining_change=True)
    save(ROOT/'mining_inventory.json',inventory)
    plan=dict(schema='core-nrsc-private/1',created='2026-11-28',dataset_sha256=sha(DATA/'manifest.json'),patches=m['patches'],windows=WINDOWS,budget=dict(max_requests=60,max_bytes=100000000,response_cap=2000000),sampling='All82originalTRAIN/VALfootprints; no substitutions, selection by scores or TEST payloads',test_sealed=True,context_only=True,assets={
      'lulc_before':'projects/corestack-datasets/assets/datasets/lulc_v4/pan_india/lulc_v4_2023_2024',
      'lulc_after':'projects/corestack-datasets/assets/datasets/lulc_v4/pan_india/lulc_v4_2024_2025',
      'lulc_follow':'projects/corestack-datasets/assets/datasets/lulc_v4/pan_india/lulc_v4_2025_2026',
      'stream_order':'projects/corestack-datasets/assets/datasets/Stream_Order_Raster_India',
      'drainage':'projects/corestack-datasets/assets/datasets/drainage-line/pan_india_drainage_lines',
      'lithology':'projects/ext-datasets/assets/datasets/Lithology_pan_india',
      'mws_code':'projects/corestack-datasets/assets/datasets/hydrological_boundaries/microwatershed',
      'mws_hyperlink':'projects/corestack-datasets/assets/datasets/India_mws_uid_area_gt_500',
      'lineament':'projects/ext-datasets/assets/datasets/Lineament_pan_india',
      'indiasat_reference':'projects/ee-indiasat/assets/IndiaSat',
      'farmforest':'projects/ee-indiasat/assets/Polygon_Groundtruth/FarmForest_Groundtruth',
      'water_reference':'projects/ee-mtpictd/assets/GTSeasonal',
      'cropping_reference':'projects/ee-indiasat/assets/Polygon_Groundtruth/CSEI_Correct_Data_2022_GT1_GT2',
      'plantation_reference':'projects/ee-indiasat/assets/Polygon_Groundtruth/Plantation_groundtruth',
      'karnataka_reference':'projects/ee-indiasat/assets/Karnataka_Crop_Survey_Files/Deduplicated_Core_Points_From_Clustering_Phenology',
      'dicra_reference':'projects/ee-indiasat/assets/Polygon_Groundtruth/Dicra_TN_Groundtruth'})
    save(ROOT/'plan.json',plan);print(json.dumps({k:inventory[k] for k in ['features','duplicate_coordinates','clearance_populated','clearance_blank','meghalaya_tagged','patch_overlaps']}))


def nrsc():
    from src.phase25.liss3_evidence import extract,metadata,indices,flags
    from scripts.phase25_liss3_review import crop,inspect_source
    import rasterio
    plan=json.loads((ROOT/'plan.json').read_bytes());out=ROOT/'nrsc';out.mkdir(exist_ok=True)
    receipt=extract(NEW,out/'raw');save(out/'archive.json',receipt)
    folder=out/'raw'/NEW.stem;meta=metadata(next(folder.glob('*.meta')))
    if metadata(folder/'BAND_META.txt')!=meta:raise ValueError('Contradictory metadata')
    source=inspect_source(folder,meta);save(out/'metadata.json',dict(product=meta,grid=source,abs_accuracy='UNKNOWN; zero metadata fields not measured error',quality='CloudPercentNA; provider cloud/haze/shadow mask absent',permissions=json.loads(Path('config/phase25_nrsc_permissions_v1.json').read_bytes())))
    rows=[]
    for r in plan['patches']:
        try:
            x,valid,inside,grid,cov=crop(folder,meta,r['bounds']);q=flags(x,valid);ix=indices(x)
            row=dict(patch_id=r['patch_id'],split=r['split'],group_id=r['group_id'],**cov,bright_proxy=int(q['bright_neutral_proxy'].sum()),dark_proxy=int(q['dark_surface_proxy'].sum()),clear_ground_percent=None,independent_registration_m=None)
            rows.append(row)
        except ValueError as exc:rows.append(dict(patch_id=r['patch_id'],split=r['split'],group_id=r['group_id'],aoi_native_pixel_centres=0,valid_signal_cells=0,valid_signal_percent=0.,all_band_zero_cells=None,out_of_range_cells=None,bright_proxy=None,dark_proxy=None,clear_ground_percent=None,independent_registration_m=None))
    if not(out/'coverage.csv').exists():table(out/'coverage.csv',rows)
    # Blinded side-by-side panels for the three previously authorized TRAIN windows only.
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from scripts.phase25b_cached import tif
    from matplotlib.ticker import MaxNLocator
    old=Path('outputs/phase25/datasets/nrsc-liss3-evidence-v1/raw/before');before_folder=next(old.iterdir());bm=metadata(next(before_folder.glob('*.meta')))
    aois=json.loads(Path('outputs/phase25/datasets/competing-supplement-v1/manual_aoi.geojson').read_bytes())['features'];panels=[]
    for i,f in enumerate(aois,1):
        p=f['properties'];b,bv,bi,bg,bc=crop(before_folder,bm,p['bounds_utm46n']);a,av,ai,ag,ac=crop(folder,meta,p['bounds_utm46n']);dest=out/f'review_{i:02d}';dest.mkdir(exist_ok=True)
        if not(dest/'after_native_sr.tif').exists():tif(dest/'after_native_sr.tif',a,ag,['green','red','nir','swir']);tif(dest/'after_unknown_quality.tif',np.full(ag.shape,255,'uint8'),ag,['UNVERIFIED_CLOUD_HAZE_SHADOW'],dtype='uint8',nodata=255)
        fig,axes=plt.subplots(2,2,figsize=(9,8),layout='constrained')
        for col,(x,g,date) in enumerate([(b,bg,'2024-01-17'),(a,ag,'2024-12-30')]):
            extent=[g.affine[2],g.affine[2]+g.shape[1]*24,g.affine[5]-g.shape[0]*24,g.affine[5]]
            axes[0,col].imshow(np.nan_to_num(np.moveaxis(np.clip(x[[2,1,0]]/.5,0,1),0,-1),nan=1),extent=extent,interpolation='nearest');axes[0,col].set_title(date+' FCC NIR/red/green')
            im=axes[1,col].imshow(np.ma.masked_invalid(indices(x)['NDVI']),vmin=-1,vmax=1,cmap='RdYlGn',extent=extent,interpolation='nearest');fig.colorbar(im,ax=axes[1,col],label='NDVI (dimensionless)')
        for ax in axes.flat:ax.set(xlabel='UTM46N easting (m)',ylabel='Northing (m)');ax.ticklabel_format(style='plain',useOffset=False);ax.xaxis.set_major_locator(MaxNLocator(3));ax.yaxis.set_major_locator(MaxNLocator(4))
        fig.suptitle(f'Independent sensor evidence window{i:02d};24m grid\nFixed FCC0-0.5; clouds/haze/shadow and positional accuracy UNKNOWN; no labels')
        fig.savefig(dest/'blinded_pair_v2.png',dpi=160);plt.close(fig)
        save(dest/'georeferencing.json',dict(before=dict(crs=bg.crs,affine=list(bg.affine),shape=list(bg.shape),date='2024-01-17'),after=dict(crs=ag.crs,affine=list(ag.affine),shape=list(ag.shape),date='2024-12-30'),correction_applied=False,independent_control_offsets=None))
        panels.append(dict(aoi_id=p['aoi_id'],before_valid_percent=bc['valid_signal_percent'],after_valid_percent=ac['valid_signal_percent'],path=dest.as_posix(),registration='No qualified independent stable controls; no new texture-only accuracy estimate',reviewer_sharing='BLOCKED_PENDING_EXACT_PRODUCT_TERMS'))
    summary=dict(product_id=meta['ProductID'],item_id=meta['OTSProductID'],date='2024-12-30',sensor='Resourcesat2A_LISSIII',resolution_m=24,native_resolution_m=23.5,scale=.0001,bands=['green','red','nir','swir'],patches=len(rows),signal_coverage_by_split={s:dict(patches=sum(r['split']==s for r in rows),min_percent=min(r['valid_signal_percent'] for r in rows if r['split']==s),max_percent=max(r['valid_signal_percent'] for r in rows if r['split']==s)) for s in ['train','validation']},panels=panels,clear_ground='UNKNOWN',registration='Independent controls unavailable; no corrections or invented RMSE/CE90',archive_sha256=sha(NEW),test_payload_access=False)
    save(out/'summary.json',summary);print(json.dumps(summary))


def integrate():
    """Sidecar context only; no feature, pseudo label, scoring or default app change."""
    import rasterio
    from rasterio.windows import from_bounds
    from affine import Affine
    from scripts.phase25b_cached import tif
    from src.phase25.features import Grid
    from shapely import make_valid
    plan=json.loads((ROOT/'plan.json').read_bytes());rows=[];COMP.clear();out=ROOT/'context-v2';out.mkdir(exist_ok=True)
    for r in plan['patches']:
        folder=ROOT/'gee'/r['group_id'].replace(':','_');receipt_path=folder/'receipt.json'
        if not receipt_path.exists():continue
        rec=json.loads(receipt_path.read_bytes());source=folder/'context.tif'
        if sha(source)!=rec['sha256']:raise ValueError('Corrupt acquired context')
        with rasterio.open(source) as ds:
            w=from_bounds(*r['bounds'],ds.transform)
            if not np.allclose([w.col_off,w.row_off,w.width,w.height],np.round([w.col_off,w.row_off,w.width,w.height]),atol=1e-8,rtol=0):raise ValueError('Non-integer context patch alignment')
            a=ds.read(window=w);grid=Grid(ds.crs.to_string(),tuple(ds.window_transform(w))[:6],a.shape[1:])
            if grid.shape!=(32,32) or not np.allclose(grid.affine,r['affine'],atol=1e-8,rtol=0):raise ValueError('Frozen patch grid mismatch')
        valid=np.isfinite(a)&(a!=-9999)
        for i,name in enumerate(rec['bands']):
            if name.startswith('lulc_'):valid[i]&=a[i]!=0
        dest=out/r['patch_id'];dest.mkdir(exist_ok=True)
        if not(dest/'context.tif').exists():tif(dest/'context.tif',np.where(valid,a,np.nan),grid,rec['bands']);tif(dest/'validity.tif',valid.astype('uint8'),grid,rec['bands'],dtype='uint8',nodata=255)
        with rasterio.open(r['source_observations']) as ds:v=dict(zip(ds.descriptions,ds.read(masked=True).astype('float32').filled(np.nan)))
        for i,name in enumerate(rec['bands']):
            for code in np.unique(a[i][valid[i]]):rows.append(dict(patch_id=r['patch_id'],split=r['split'],group_id=r['group_id'],layer=name,class_code=int(code),cells=int(((a[i]==code)&valid[i]).sum()),source='CoRE Stack',temporal='2025-26 retrospective' if name=='lulc_follow' else 'annual context; not frozen seasonal observation' if name.startswith('lulc_') else 'static context'))
        # Compare broad categories only: probabilities are summaries, not DW class IDs.
        for s,key in [('before','lulc_before'),('after','lulc_after')]:
            if key not in rec['bands']:continue
            idx=rec['bands'].index(key);lu=a[idx];mask=valid[idx]
            for category,codes,wc,dw in [('crop',[5,8,9,10,11],40,'crops'),('built',[1],50,'built'),('bare',[7],60,'bare'),('water',[2,3,4],80,'water')]:
                dw_values=v.get(s+'_'+dw,np.full((32,32),np.nan));wc_values=v.get('land_cover',np.full((32,32),np.nan));wc_mask=mask&np.isfinite(wc_values);dw_mask=mask&np.isfinite(dw_values)
                COMP.append(dict(patch_id=r['patch_id'],split=r['split'],group_id=r['group_id'],season=s,category=category,indiasat_cells=int((mask&np.isin(lu,codes)).sum()),indiasat_support=int(mask.sum()),worldcover2021_common_cells=int(wc_mask.sum()),worldcover2021_category_cells=int((wc_mask&(wc_values==wc)).sum()),dw_common_cells=int(dw_mask.sum()),dw_probability_mean=float(dw_values[dw_mask].mean()) if dw_mask.any() else None,interpretation='Unequal dates/estimands; not reference agreement or accuracy'))
    table(out/'class_counts.csv',rows);table(out/'landcover_comparison.csv',COMP)
    geo=ROOT/'gee/lithology_development_subset.json';coverage=[]
    if geo.exists():
        fs=json.loads(geo.read_bytes())['features'];geoms=[make_valid(shape(f['geometry'])) for f in fs];u=unary_union(geoms);to_utm=Transformer.from_crs(4326,32646,always_xy=True).transform;u=transform(to_utm,u)
        for r in plan['patches']:
            with rasterio.open(DATA/r['folder']/'ngdr_context.tif') as ds:mapped=int(ds.read(1,masked=True).count())
            g=box(*r['bounds']);coverage.append(dict(patch_id=r['patch_id'],split=r['split'],core_lithology_area_fraction=u.intersection(g).area/g.area,ngdr_mapped_cells=mapped))
        table(out/'lithology_coverage.csv',coverage)
    a=json.loads((ROOT/'gee/mws_code_development_subset.json').read_bytes())['features'];b=json.loads((ROOT/'gee/mws_hyperlink_development_subset.json').read_bytes())['features'];aa={f['properties']['uid']:shape(f['geometry']) for f in a};bb={f['properties']['uid']:shape(f['geometry']) for f in b}
    same=set(aa)==set(bb) and all(aa[k].equals(bb[k]) for k in aa)
    summary=dict(patches=len({r['patch_id'] for r in rows}),bands=rec['bands'],group_rasters=20,original_features_unchanged=True,annual_convention='July1-June30 in pinned publisher v4runner; exact assets lack date properties and temporal-correction lineage. Not certified as causal/pair-only predictors',follow_only_retrospective=True,mws_clipped_uid_count=len(aa),mws_code_vs_hyperlink_equal_on_subset=same,mws_global_equivalence='NOT_ESTABLISHED',drainage_subset='200/400 clipped intersecting features; truncated, not adequate for complete routing',geology_native_scale='Not specified in retrieved asset metadata; no30m accuracy claim',lineament='Accessible ~0.0017x0.00193degree raster metadata only; coding/date/rights unclear, not resampled into evidence',indiasat_original_license='V4rows blank; V3CCBY4.0 does not automatically license V4. Provider confirmation required for redistribution',reference_collections='All7 queried collections have zero intersections with authorized82patches',hydrology='Clipped watershed/stream context cannot prove directed mine-to-reach connectivity; Lukha/Myntdu linkage remains UNKNOWN',operational_alerts=0)
    save(out/'summary.json',summary);print(json.dumps(summary))

COMP=[]


def review_package():
    """Location-first blinded review; no scores, masks, predictions or class decisions."""
    import xml.etree.ElementTree as E
    import rasterio
    from scripts.phase22n_temporal import guards
    plan=json.loads((ROOT/'plan.json').read_bytes());_,protected=guards();to_geo=Transformer.from_crs(32646,4326,always_xy=True).transform;to_utm=Transformer.from_crs(4326,32646,always_xy=True).transform
    out=ROOT/'review-v3';out.mkdir(exist_ok=True);GEOMS.clear();selected=[];used=set();groups=set();coordinator=[]
    def add(lon,lat,geom,source,source_date,state,district,role,overlap='',scope='EXTERNAL_UNASSIGNED'):
        if not guarded_geometry(geom,protected):return False
        center=Point(lon,lat)
        if any(transform(to_utm,center).distance(transform(to_utm,Point(s['longitude'],s['latitude'])))<1000 for s in selected):return False
        sid='REF'+hashlib.sha256((source+json.dumps(geom,sort_keys=True)).encode()).hexdigest()[:10].upper()
        row=dict(site_id=sid,latitude=lat,longitude=lon,state=state or 'SOURCE_UNSPECIFIED',district=district or 'SOURCE_UNSPECIFIED',source=source,source_date=source_date,development_patch_overlap=overlap,required_before='2023-11-01 to2024-03-31',required_after='2024-11-01 to2025-03-31',reference_evidence='Independent historical imagery dates/rights/registration REQUIRED',review_status='UNKNOWN_NOT_ADMITTED',spatial_scope=scope,geometry_role='Neutral review search window, NOT observed mine boundary')
        selected.append(row);GEOMS.append(dict(type='Feature',geometry=geom,properties=row));coordinator.append(dict(site_id=sid,intended_investigation_context=role,not_ground_truth=True));return True
    # Development contexts selected from source leases / historical land cover, never scores.
    lease_geoms=[]
    # Existing derived known-lease context avoids reprinting restricted owner attributes.
    candidates=[]
    for r in sorted(plan['patches'],key=lambda x:x['patch_id']):
        if r['split']!='train' or r['group_id'] in groups:continue
        with rasterio.open(DATA/r['folder']/'ngdr_context.tif') as ds:
            a=ds.read(list(ds.descriptions).index('NGDR_LEASE_PRESENCE_NOT_EXCAVATION')+1,masked=True).filled(0);lease=bool(np.any(a==1))
        with rasterio.open(r['source_observations']) as ds:wc=ds.read(list(ds.descriptions).index('land_cover')+1) if 'land_cover' in ds.descriptions else np.full(ds.shape,np.nan)
        role='mining_context' if lease else 'agriculture_context' if np.any(wc==40) else 'construction_context' if np.any(wc==50) else 'stable_land_hypothesis' if np.mean(np.isin(wc,[10,20]))>.5 else 'uncertain_context'
        candidates.append((role,r))
    for role in ['mining_context','agriculture_context','construction_context','stable_land_hypothesis','uncertain_context']:
        count=0
        for actual,r in candidates:
            if actual!=role or r['group_id'] in groups:continue
            geom=mapping(transform(to_geo,box(*r['bounds'])));center=shape(geom).centroid
            from scripts.phase22n_temporal import DISTRICTS
            districts=json.loads(DISTRICTS.read_bytes())['features'];district=' / '.join(f['properties']['GAUL2_NAME'] for f in districts if shape(f['geometry']).intersects(shape(geom))) or 'SOURCE_UNSPECIFIED'
            if add(center.x,center.y,geom,'Existing NGDR known lease / ESA WorldCover2021; source-only selection','Lease archive2022; WorldCover2021','Meghalaya',district,role,r['patch_id'],'EXISTING_TRAIN'):
                count+=1;groups.add(r['group_id'])
            if count>=3:break
    # Source-tagged Meghalaya locations and up to8 separated populated clearance sites.
    fs=json.loads(MINING.read_bytes())['features'];tagged=[f for f in fs if f['properties'].get('state')];tagged.sort(key=lambda f:(not('meghalaya' in str(f['properties']).lower()),hashlib.sha256(str(f['id']).encode()).hexdigest()))
    states=set();external=0
    for f in tagged:
        p=f['properties'];state=p.get('state','');lon,lat=f['geometry']['coordinates']
        if state in states and state!='meghalaya':continue
        g=transform(to_utm,Point(lon,lat)).buffer(480,cap_style=3);geom=mapping(transform(to_geo,g))
        if add(lon,lat,geom,'CoRE Stack catalogue Pande-derived clearance locator (not activity footprint)','Historical clearance; exact row date absent',state,p.get('district_o') or p.get('district'),'mining_context'):
            states.add(state);external+=1
        if external>=10:break
    # Reuse Maus official development roster only, never open sealed_TEST or source TEST labels.
    old=json.loads(Path('outputs/phase22b_maus_frozen/development.json').read_bytes())['sites'];n=0
    for r in sorted(old,key=lambda x:hashlib.sha256(str(x['group']).encode()).hexdigest()):
        if r['split']!='train':continue
        lon,lat=r['longitude'],r['latitude'];g=transform(Transformer.from_crs(r['crs'],4326,always_xy=True).transform,box(*r['bounds']))
        if add(lon,lat,mapping(g),'Mausv2historical locator from existing development manifest; CC BY-SA4.0','2019reference mosaic',r['state'],'SOURCE_UNSPECIFIED','mining_context',scope='HISTORICAL_TRAIN_EXTERNAL_TO_CURRENT82'):n+=1
        if n>=4:break
    table(out/'reference_candidates.csv',selected);save(out/'reference_candidates.geojson',dict(type='FeatureCollection',features=GEOMS));save(out/'coordinator_contexts_PRIVATE.json',coordinator)
    kml=E.Element('kml',xmlns='http://www.opengis.net/kml/2.2');doc=E.SubElement(kml,'Document')
    for f in GEOMS:
        mark=E.SubElement(doc,'Placemark');E.SubElement(mark,'name').text=f['properties']['site_id'];E.SubElement(mark,'description').text='UNKNOWN; review both frozen seasons; search window not mine footprint';polygon=E.SubElement(mark,'Polygon');ring=E.SubElement(E.SubElement(polygon,'outerBoundaryIs'),'LinearRing');E.SubElement(ring,'coordinates').text=' '.join(f'{x},{y},0' for x,y in f['geometry']['coordinates'][0])
    E.ElementTree(kml).write(out/'reference_candidates.kml',encoding='utf-8',xml_declaration=True)
    fields=['site_id','latitude','longitude','state','district','source','source_date','required_before','required_after','reviewer_id','review_time_utc','before_capture_date','after_capture_date','imagery_provider_and_url','rights_confirmation','positional_evidence_and_error_m','before_interpretation','after_interpretation','disturbance_verdict','cause_interpretation','quality','confidence','geometry_path','notes']
    template=[{k:r.get(k,'') for k in fields} for r in selected];save(out/'workbook_input.json',dict(fields=fields,rows=template))
    instructions='''# Independent historical imagery review â€” beginner workflow

Private package, all sites UNKNOWN. Context roles in coordinator_contexts_PRIVATE.json are coordinator-only hypotheses, not reference categories. Do not send that file, model scores, pseudo masks, overlays or evidence rankings to reviewers.

1. Open Google Earth Pro on desktop. File > Open > reference_candidates.kml. Each rectangle is a search window, NOT a mine or changed boundary. Use site_id to join files, never row order. External locations are unassigned and must remain separate from the existing experiment until a geographic evaluation protocol is frozen.
2. Use View > Historical Imagery. Find genuinely acquired imagery within1November2023â€“31March2024 and within1November2024â€“31March2025. Record the displayed acquisition dates and provider; a GoogleEarth/Wayback release date is not an image capture date. If no usable dated pair is available, record UNKNOWN/missing; do not substitute an outside-window image silently.
3. Inspect the whole window at identical scale, note clouds,haze,shadow,seasonality,registration,roads/fields and exposed surfaces. Digitize conservative interiors as separate polygons only where actual evidence supports an observation. Record uncertainty and source rights. Do not assume a mine location changed or that no lease means no mining.
4. Give two independently authenticated reviewers SEPARATE copies of the EMPTY master workbook. Each completes only their own Review A/B sheet without access to the other's answers. Do not circulate one progressively filled workbook. All interpretation/confidence/identity fields start blank; excavation/other/uncertain are allowed disturbance verdicts. Mining attribution requires independent supporting evidence; visible exposure alone is insufficient.
5. Keep provider pixels/screenshots local unless their specific sharing terms permit them. Google Earth access does not grant bulk imagery redistribution. NRSC panels in ../nrsc remain owner-private: external sharing blocked pending exact-product permission. Planet raw imagery is not included or authorized for reviewers here.
6. Return separate forms plus source URLs, real capture dates, conservative WGS84 polygons, documented<=30m positional suitability and independent mining/non-mining attribution. Coordinator then checks identity,rights,dates,coverage,registration,agreement and frozen split with the EXISTING reference-admission module. Disagreement requires independent adjudication, not majority invented labels. No automatic import or label admission is performed by this package.
7. Historical2019Maus,2019LULC and clearance records are locator/context evidence only. Stable,agriculture and construction names are investigation hypotheses until reviewed. Missing/uncertain/unusable evidence cannot become negative labels. Meghalaya UAV survey access remains pending.
'''
    (out/'manual_review_instructions.md').write_text(instructions,encoding='utf-8')
    save(out/'summary.json',dict(candidates=len(selected),contexts={k:sum(x['intended_investigation_context']==k for x in coordinator) for k in sorted({x['intended_investigation_context'] for x in coordinator})},current_train_overlap=sum(bool(x['development_patch_overlap']) for x in selected),external_unassigned=sum(x['spatial_scope']=='EXTERNAL_UNASSIGNED' for x in selected),verified_labels=0,scoring_used_for_selection=False,missing_construction_context=not any(x['intended_investigation_context']=='construction_context' for x in coordinator)))
    print(json.dumps(json.loads((out/'summary.json').read_bytes())))

GEOMS=[]
