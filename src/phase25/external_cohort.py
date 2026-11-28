"""Score-blind external context cohort; historical sources are never change labels."""
import json,math,hashlib,sqlite3,struct
from pathlib import Path
import numpy as np
from shapely.geometry import shape,box,Point,mapping
from shapely.ops import unary_union
from shapely import from_wkb,make_valid
from pyproj import Transformer
from src.phase25.core_reference import transform,save,table
from src.phase25.dataset import sha
from scripts.investigation_dataset import OUT as ORIGINAL

ROOT=Path('outputs/phase25/datasets/known-mine-external-v1')
MAUS=Path('data/reference_discovery_20261108/raw/global_mining_polygons_v2.gpkg')
SPLIT=Path('outputs/phase22b_maus_frozen/split.json')
CORE=Path('data/Indian Sources/Mining_data_pan_india.geojson')
METRIC='EPSG:7755'
SEASONS={'before':['2023-11-01','2024-04-01'],'after':['2024-11-01','2025-04-01'],'follow':['2025-11-01','2026-04-01']}

def rank(x):return hashlib.sha256(('42:known-mine:'+str(x)).encode()).hexdigest()
def project(g,src,dst=METRIC):return transform(Transformer.from_crs(src,dst,always_xy=True).transform,g)

def gpkg_geometry(blob):
    if blob[:2]!=b'GP':raise ValueError('GeoPackage geometry header')
    flags=blob[3];envelope=(flags>>1)&7
    if struct.unpack('<i' if flags&1 else '>i',blob[4:8])[0]!=4326:raise ValueError('Expected source WGS84 geometry, no CRS guessing')
    if envelope not in {0,1,2,3,4}:raise ValueError('Invalid GeoPackage envelope')
    return make_valid(from_wkb(blob[8+{0:0,1:32,2:48,3:48,4:64}[envelope]:]))

def aoi(lon,lat):
    epsg=32600+min(60,max(1,int((lon+180)//6)+1));crs=f'EPSG:{epsg}';p=project(Point(lon,lat),'EPSG:4326',crs)
    x=round(p.x/30)*30-960;y=round(p.y/30)*30+960;b=[x,y-1920,x+1920,y]
    g=project(box(*b),crs);return dict(longitude=lon,latitude=lat,crs=crs,bounds=b,affine=[30,0,x,0,-30,y],shape=[64,64],geometry=mapping(project(box(*b),crs,'EPSG:4326'))),g

def separated(g,protected,chosen):return not g.intersects(protected) and all(g.distance(h)>=20000 for h in chosen)

def local_guards():
    from scripts.phase25b_cached import backup_gate
    from scripts.investigation_portal import studio_files
    from scripts.phase22n_temporal import guards
    backup_gate('D:/ResearchBackups/mining-monitoring/pre-minechange-india-20261125');studio_files(Path('.'))
    split=json.loads(SPLIT.read_bytes())
    if sha(SPLIT)!='603bcaf9a2aa817dd42d7cdd7a09906c6f8bd80e3bba58da00f8cdf75baebb60' or sha(MAUS)!=split['maus_sha256']:raise ValueError('Frozen historical split/source identity changed')
    m=json.loads((ORIGINAL/'manifest.json').read_bytes());regions=[]
    _,test=guards();regions.extend(project(g,'EPSG:32646') for _,g in test)
    # Whole original development blocks plus5km, not merely patch centres.
    for k in {r['group_id'] for r in m['patches']}:
        x,y=map(int,k.split(':'));regions.append(project(box(x*5000,y*5000,(x+1)*5000,(y+1)*5000),'EPSG:32646').buffer(5000))
    old=Path('outputs/phase25/datasets/minemind-geography-v1/plan.json')
    if old.exists():
        for r in json.loads(old.read_bytes())['aois']:regions.append(project(box(*r['bounds']),r['crs']).buffer(5000))
    old=Path('outputs/phase25/experiments/minemind-cached-v1/metrics.json')
    if old.exists():
        for r in json.loads(old.read_bytes())['sites'].values():regions.append(project(box(*r['bounds']),r['crs']).buffer(10000))
    ids=[fid for r in split['groups'].values() if r['split'] in ['test','excluded'] for fid in r['ids']]
    # TEST exclusions use spatial-index bounding metadata only, never its label geometry.
    with sqlite3.connect('file:'+MAUS.as_posix()+'?mode=ro',uri=True) as c:
        rows=c.execute('SELECT id,minx,maxx,miny,maxy FROM rtree_mining_polygons_geom WHERE id IN ('+','.join('?' for _ in ids)+')',ids).fetchall()
        for _,x0,x1,y0,y1 in rows:regions.append(project(box(x0,y0,x1,y1),'EPSG:4326').buffer(2050))
    return unary_union(regions),split,m

def load_sources(split):
    allowed={fid:(gid,r) for gid,r in split['groups'].items() if r['split']=='train' for fid in r['ids']};mines=[]
    # No TEST geometry is selected from the GeoPackage.
    with sqlite3.connect('file:'+MAUS.as_posix()+'?mode=ro',uri=True) as c:
        for fid,geom in c.execute('SELECT fid,geom FROM mining_polygons WHERE fid IN ('+','.join('?' for _ in allowed)+')',list(allowed)):
            g=gpkg_geometry(geom);gid,r=allowed[fid];mines.append(dict(fid=fid,group_id=gid,state=r['states'][0],geometry=g,metric=project(g,'EPSG:4326')))
    points=json.loads(CORE.read_bytes())['features'];dedup=[];seen=set()
    for f in points:
        key=tuple(f['geometry']['coordinates'])
        if key in seen:continue
        seen.add(key);p=project(shape(f['geometry']),'EPSG:4326');matches=[m['fid'] for m in mines if p.distance(m['metric'])<=1000]
        dedup.append(dict(id=f['id'],coordinates=list(key),historical_polygon_ids_within1km=matches,interpretation='Possible same site;1km linkage is proximity,not proven mine identity'))
    return mines,points,dedup

def source_pool():
    ROOT.mkdir(parents=True,exist_ok=True);protected,split,m=local_guards();mines,points,dedup=load_sources(split)
    save(ROOT/'source_deduplication.json',dict(maus_train_only_polygons=len(mines),core_records=len(points),core_unique_coordinates=len(dedup),core_duplicates=len(points)-len(dedup),cross_source_point_links=sum(bool(r['historical_polygon_ids_within1km']) for r in dedup),links=dedup,maus_sha256=sha(MAUS),core_sha256=sha(CORE),frozen_split_sha256=sha(SPLIT),test_geometries_read=False,source_dates='Maus2019;Pandeper-recorddateabsent;not2023-25change'))
    return protected,split,m,mines,points

def freeze():
    protected,split,m,mines,points=source_pool();selected=[];chosen=[];excluded=[];point_metrics=[project(shape(f['geometry']),'EPSG:4326') for f in points]
    def add(base,g,role,name,state,source,history,prior):
        if not separated(g,protected,chosen):excluded.append(dict(source=source,reason='Protected/development buffer or20km cohort separation'));return False
        sid='kmc_'+rank(source+str(base['bounds']))[:12]
        selected.append(dict(id=sid,**base,role=role,name=name,state=state,source_ids=source,source_date=history,prior_use=prior,reference_status='PENDING_INDEPENDENT_REFERENCE',mining_attribution='UNKNOWN',split='external',group_id='external-'+str(len(selected)+1),source_positional_uncertainty_m=None));chosen.append(g);return True
    maw=next(f for f in points if f['properties'].get('proposal')=='Mawmluh Limestone Mine');lon,lat=maw['geometry']['coordinates'];base,g=aoi(lon,lat)
    add(base,g,'mining_context','Mawmluh Limestone Mine','Meghalaya','CoRE:'+maw['id'],'Historical clearance record; no row date','Prior source context only; no scoring fit; no historical mine polygon available here')
    groups={}
    for row in mines:groups.setdefault(row['group_id'],[]).append(row)
    candidates=[]
    for gid,rows in groups.items():
        union=unary_union([r['metric'] for r in rows]);largest=max(rows,key=lambda r:r['metric'].area);p=largest['geometry'].representative_point();base,g=aoi(p.x,p.y)
        candidates.append((rank(gid),rows,base,g))
    states={'Meghalaya'}
    for _,rows,base,g in sorted(candidates,key=lambda r:r[0]):
        state=rows[0]['state']
        if state in states:continue
        source='MausV2:'+','.join(str(r['fid']) for r in rows)
        if add(base,g,'mining_context','Historical mine complex '+rows[0]['group_id'],state,source,'2019Sentinel2mosaic reference','HistoricalMausTRAINcontext;notfreshindependenttestofpriorstaticRGBmodels'):
            selected[-1]['historical_polygon_ids']=[r['fid'] for r in rows];selected[-1]['historical_polygon_geometry']=mapping(unary_union([r['geometry'] for r in rows]));states.add(state)
        if len(selected)>=10:break
    # Old independent land-cover annotations locate comparison contexts, not negative labels.
    pool=json.loads((ROOT/'comparison_source_pool.json').read_bytes())
    for role,n,asset,code in [('agriculture_context',4,'farmforest',5),('built_context',3,'indiasat',3),('stable_hypothesis',3,'farmforest',6)]:
        count=0
        for f in sorted(pool[asset]['features'],key=lambda f:rank(f['id'])):
            if int(f['properties']['class'])!=code:continue
            p=shape(f['geometry']).representative_point();base,g=aoi(p.x,p.y)
            if any(g.distance(m['metric'])<2000 for m in mines):continue
            # Do not assume historical polygons are complete; this is only a known-site proximity exclusion.
            if any(g.distance(p)<2000 for p in point_metrics):continue
            if add(base,g,role,'Historical land-cover context '+f['id'],'SOURCE_UNSPECIFIED',asset+':'+f['id'],'2019annotation;currentconditionunverified','Newcomparisoncontext;notindependentnegative'):
                selected[-1]['reference_source_geometry']=f['geometry'];count+=1
            if count==n:break
    achieved={role:sum(r['role']==role for r in selected) for role in ['mining_context','agriculture_context','built_context','stable_hypothesis']}
    payload=dict(schema='known-mine-external/1',sites=selected,selection_counts=achieved,targets=dict(mining_context=10,agriculture_context=4,built_context=3,stable_hypothesis=3),seed=42,geometry='64x64/30m nativeUTM; snapped30m;historicalmineinteriorrepresentativepoint;Mawclearancelocatornotpit',seasons=SEASONS,default_threshold=60,minimum_component_cells=4,minimum_common_coverage=.7,minimum_sar_coverage=.9,weights_and_scales_source=(ORIGINAL/'config.json').as_posix(),weights_and_scales_sha256=sha(ORIGINAL/'config.json'),original_manifest_sha256=sha(ORIGINAL/'manifest.json'),source_dedup_sha256=sha(ROOT/'source_deduplication.json'),pool_sha256=sha(ROOT/'comparison_source_pool.json'),guards='OriginalTESTgeometrymetadata;alloriginaldevelopmentblocks+5km;MausTEST/excludedbbox+2050m;existinggeographicSSLblocks+5km;previousGevra/Bhubapplications+10km;20km cohort edge separation',budget=dict(max_requests=80,max_bytes=100000000,response_cap=5000000),no_replacements=True,reference_labels=None,test_sealed=True,operational_alerts=0,limitations='HistoricalsurfacefootprintsandLULCcontextarenotdatedcurrentmining-change/stablelabels;sourcecompletenessandabsoluteaccuracyunknown;historicalMausTRAINsourcesnotnewstaticmodeltest',selection_scores_used=False)
    save(ROOT/'selection_exclusions.json',excluded);save(ROOT/'plan.json',payload);(ROOT/'plan.sha256').write_text(sha(ROOT/'plan.json')+'\n');print(json.dumps(dict(sites=len(selected),counts=achieved,plan_sha256=sha(ROOT/'plan.json'),states=[r['state'] for r in selected])))
