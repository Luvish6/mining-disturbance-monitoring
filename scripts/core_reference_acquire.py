"""One locked, metered CoRE Stack context session; only frozen development footprints."""
import json,io
from pathlib import Path
import numpy as np
import rasterio
from rasterio.features import geometry_mask
from affine import Affine
from shapely.geometry import box,mapping
from shapely.ops import unary_union
from src.phase25.core_reference import ROOT,DATA,save,sha,guarded_geometry
from src.phase25.acquisition import MeteredHttp,BudgetStop
from scripts.phase22w_ablation import acquire_lock


def run():
    from scripts.investigation_portal import studio_files
    from scripts.phase22n_temporal import guards
    studio_files(Path('.'));plan=json.loads((ROOT/'plan.json').read_bytes())
    if sha(DATA/'manifest.json')!=plan['dataset_sha256'] or plan['patches']!=json.loads((DATA/'manifest.json').read_bytes())['patches']:raise ValueError('Frozen source/footprints changed')
    _,protected=guards()
    from rasterio.warp import transform_geom
    for r in plan['patches']:
        if r['split'] not in ['train','validation'] or not guarded_geometry(transform_geom(r['crs'],'EPSG:4326',mapping(box(*r['bounds']))),protected):raise ValueError('Protected TEST geometry or invalid split')
    out=ROOT/'gee';out.mkdir(exist_ok=True)
    if (out/'completed.json').exists():
        for receipt in out.glob('*/receipt.json'):
            if sha(receipt.parent/'context.tif')!=json.loads(receipt.read_bytes())['sha256']:raise ValueError('Cached context changed')
        print(json.dumps(dict(status='VERIFIED_CACHE_REUSE',new_requests=0,traffic=MeteredHttp(out/'http-ledger.jsonl',**plan['budget']).summary(),initial_raster_receipt=json.loads((out/'completed.json').read_bytes()))));return
    lock=acquire_lock(Path('outputs/phase25/receipts/.acquire.lock'));meter=MeteredHttp(out/'http-ledger.jsonl',**plan['budget']);meta={};errors={}
    try:
        import ee
        from google.oauth2.credentials import Credentials
        from config.settings import project_id
        ee.data.setMaxRetries(0);ee.Initialize(credentials=Credentials(None,**ee.oauth.get_credentials_arguments()),project=project_id(),http_transport=meter)
        for key,asset in plan['assets'].items():
            path=out/(key+'_metadata.json')
            if path.exists():meta[key]=json.loads(path.read_bytes());continue
            try:meta[key]=ee.data.getAsset(asset);save(path,meta[key])
            except BudgetStop:raise
            except Exception as exc:
                errors[key]=dict(error_type=type(exc).__name__,message=str(exc)[:350]);save(out/(key+'_unavailable.json'),errors[key])
        # Per-source metadata and licenses retained; access is not redistribution permission.
        geometries=[mapping(box(*r['bounds'])) for r in plan['patches']];region=ee.Geometry.MultiPolygon([g['coordinates'] for g in geometries],proj='EPSG:32646',geodesic=False)
        for key,md in meta.items():
            if md.get('type')!='TABLE':continue
            dest=out/(key+'_development_subset.json')
            if dest.exists():continue
            try:
                fc=ee.FeatureCollection(plan['assets'][key]).filterBounds(region)
                result=ee.Dictionary(dict(count=fc.size(),features=fc.limit(200).map(lambda f:f.intersection(region,1)).toList(200))).getInfo()
                result['truncated']=result['count']>200;result['source_asset']=plan['assets'][key];save(dest,result)
            except BudgetStop:raise
            except Exception as exc:errors[key+'_subset']=dict(error_type=type(exc).__name__,message=str(exc)[:350])
        images=[];bands=[]
        for key in ['lulc_before','lulc_after','lulc_follow','stream_order']:
            if key not in meta or meta[key].get('type')!='IMAGE':continue
            names=[b['id'] for b in meta[key]['bands']]
            band='predicted_label' if 'predicted_label' in names else names[0]
            images.append(ee.Image(plan['assets'][key]).select([band]).rename(key));bands.append(key)
        if images:
            image=ee.Image.cat(images).toFloat();groups={}
            for r in plan['patches']:groups.setdefault(r['group_id'],[]).append(r)
            for group,rows in groups.items():
                folder=out/group.replace(':','_');folder.mkdir(exist_ok=True);path=folder/'context.tif';receipt=folder/'receipt.json'
                if receipt.exists():
                    if sha(path)!=json.loads(receipt.read_bytes())['sha256']:raise ValueError('Cached acquisition changed')
                    continue
                footprint=unary_union([box(*r['bounds']) for r in rows]);x0,y0,x1,y1=footprint.bounds;width=round((x1-x0)/30);height=round((y1-y0)/30);affine=Affine(30,0,x0,0,-30,y1)
                # Exact union mask on server AND locally; never request neighboring TEST pixels.
                clip=ee.Geometry.MultiPolygon([mapping(box(*r['bounds']))['coordinates'] for r in rows],proj='EPSG:32646',geodesic=False)
                raw=ee.data.computePixels(dict(expression=image.clip(clip).unmask(-9999,False),fileFormat='GEO_TIFF',bandIds=bands,grid=dict(dimensions=dict(width=width,height=height),affineTransform=dict(scaleX=30,shearX=0,translateX=x0,shearY=0,scaleY=-30,translateY=y1),crsCode='EPSG:32646')))
                with rasterio.io.MemoryFile(raw) as f,f.open() as ds:
                    if ds.shape!=(height,width) or ds.crs.to_epsg()!=32646 or not np.allclose(list(ds.transform)[:6],list(affine)[:6],atol=1e-8,rtol=0) or ds.count!=len(bands):raise ValueError('Context grid mismatch')
                    arr=ds.read().astype('float32');valid=geometry_mask([mapping(footprint)],out_shape=ds.shape,transform=affine,invert=True)
                    if np.any((arr!=-9999)&~valid[None]):raise ValueError('Server returned outside allowed development union')
                    for i,name in enumerate(bands):
                        if name.startswith('lulc_') and np.any((arr[i]!=-9999)&((arr[i]<0)|(arr[i]>13)|(arr[i]!=np.floor(arr[i])))):raise ValueError('Unexpected LULC class encoding')
                with path.open('xb') as f:f.write(raw)
                save(receipt,dict(group=group,patches=[r['patch_id'] for r in rows],sha256=sha(path),bands=bands,shape=[height,width],crs='EPSG:32646',affine=list(affine)[:6],native_resolution={k:meta[k]['bands'][0].get('grid',meta[k]['bands'][0].get('crs_transform')) for k in bands},resampling='Default nearest neighbor categorical sampling at30m; not independent30m observations',nodata=-9999,follow_only_retrospective=True,plan_sha256=sha(ROOT/'plan.json'),rights='Source-specific catalogue permissions; no automatic redistribution'))
                print(json.dumps(dict(group=group,bytes=len(raw),traffic=meter.summary())),flush=True)
        save(out/'completed.json',dict(traffic=meter.summary(),metadata=list(meta),errors=errors,rasters=len(list(out.glob('*/receipt.json'))),context_only=True))
    except Exception as exc:
        save(out/'stopped.json',dict(error_type=type(exc).__name__,message=str(exc)[:350],traffic=meter.summary(),status='PARTIAL_RETAINED_NO_AUTOMATIC_RETRY'));print(json.dumps(dict(stopped=type(exc).__name__,traffic=meter.summary())),flush=True)
    finally:lock.unlink(missing_ok=True)



def complete_drainage():
    """Finish the known400-feature subset under the SAME ledger; no new geography."""
    plan=json.loads((ROOT/'plan.json').read_bytes());out=ROOT/'gee';target=out/'drainage_development_subset_complete.json'
    if target.exists():
        expected=json.loads((out/'drainage_completion_receipt.json').read_bytes())['complete_subset_sha256']
        if sha(target)!=expected:raise ValueError('Complete drainage cache changed')
        print('Complete drainage cache hash verified; no request');return
    if sha(DATA/'manifest.json')!=plan['dataset_sha256'] or plan['patches']!=json.loads((DATA/'manifest.json').read_bytes())['patches']:raise ValueError('Frozen source/footprints changed')
    initial=json.loads((out/'drainage_development_subset.json').read_bytes())
    if initial['count']!=400 or len(initial['features'])!=200:raise ValueError('Unexpected partial roster; no arbitrary expansion')
    lock=acquire_lock(Path('outputs/phase25/receipts/.acquire.lock'));meter=MeteredHttp(out/'http-ledger.jsonl',**plan['budget'])
    try:
        import ee
        from google.oauth2.credentials import Credentials
        from config.settings import project_id
        ee.data.setMaxRetries(0);ee.Initialize(credentials=Credentials(None,**ee.oauth.get_credentials_arguments()),project=project_id(),http_transport=meter)
        md=ee.data.getAsset(plan['assets']['drainage']);old=json.loads((out/'drainage_metadata.json').read_bytes())
        if md!=old:raise ValueError('Drainage asset metadata changed; no payload request')
        geometry=ee.Geometry.MultiPolygon([mapping(box(*r['bounds']))['coordinates'] for r in plan['patches']],proj='EPSG:32646',geodesic=False)
        fc=ee.FeatureCollection(plan['assets']['drainage']).filterBounds(geometry)
        rest=ee.FeatureCollection(fc.toList(200,200)).map(lambda f:f.intersection(geometry,1)).getInfo()['features']
        joined=initial['features']+rest;ids=[f['id'] for f in joined]
        if len(joined)!=400 or len(set(ids))!=400:raise ValueError('Duplicate/missing drainage IDs; no automatic retry')
        save(target,dict(count=400,features=joined,truncated=False,source_asset=initial['source_asset'],original_partial_sha256=sha(out/'drainage_development_subset.json')))
        save(out/'drainage_completion_receipt.json',dict(traffic=meter.summary(),features=400,complete_subset_sha256=sha(target),geography_changed=False,original_receipts_preserved=True));print(json.dumps(meter.summary()))
    finally:lock.unlink(missing_ok=True)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--complete-drainage',action='store_true');a=p.parse_args();ROOT=a.root
    complete_drainage() if a.complete_drainage else run()
