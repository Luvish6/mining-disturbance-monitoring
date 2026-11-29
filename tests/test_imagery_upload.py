"""Upload contract fixtures only. No fitted models, reference labels or research scoring."""
import io,json
from pathlib import Path
import numpy as np
import pytest
from PIL import Image
from rasterio.io import MemoryFile
from rasterio import Affine
import scripts.imagery_upload as api
import scripts.investigation_portal as portal
from scripts.investigation_dataset import OUT
from src.phase25.dataset import sha


def display(width=32,height=32,mode='RGB'):
    b=io.BytesIO();Image.new(mode,(width,height)).save(b,format='PNG');return b.getvalue()


def tiff(value=50,transform=Affine(30,0,100000,0,-30,100960),width=32,nodata=None):
    with MemoryFile() as m:
        with m.open(driver='GTiff',width=width,height=width,count=3,dtype='uint8',crs='EPSG:32646',transform=transform,photometric='RGB',nodata=nodata) as ds:
            x=np.full((3,width,width),value,dtype='uint8')
            if nodata is not None:x[:,0,0]=nodata
            ds.write(x)
        return m.read()


def body(before,after,dates=True,aligned=True):
    parts=[('before',before,'before.tif'),('after',after,'after.tif')]
    if dates:parts.extend([('before_date',b'2024-01-17',None),('after_date',b'2025-01-11',None)])
    if aligned:parts.append(('aligned',b'confirmed',None))
    raw=b''
    for key,value,name in parts:
        raw+=b'--fixture\r\nContent-Disposition: form-data; name="'+key.encode()+b'"'+(b'; filename="'+name.encode()+b'"' if name else b'')+b'\r\n\r\n'+value+b'\r\n'
    return raw+b'--fixture--\r\n','multipart/form-data; boundary=fixture'


@pytest.fixture
def root(tmp_path,monkeypatch):
    p=tmp_path/OUT;p.mkdir(parents=True)
    (p/'manifest.json').write_text(json.dumps(dict(patches=[dict(split='train',group_id='a',crs='EPSG:32646',bounds=[100000,100000,100960,100960])])))
    (p/'config.json').write_text(json.dumps(dict(scales={})))
    model=tmp_path/portal.RF;model.parent.mkdir(parents=True);model.write_bytes(b'fixture model, not pickled user data')
    monkeypatch.setattr(api,'RF_SHA',sha(model));monkeypatch.setattr(portal,'RF_SHA',sha(model))
    class Model:
        n_features_in_=3;classes_=np.array([0,1]);seen=[]
        def predict_proba(self,x):
            self.seen.append(x.copy());p=np.where(x[:,0]>0,.8,.2);return np.stack([1-p,p],axis=1)
    instance=Model();monkeypatch.setattr(portal.pickle,'loads',lambda _:instance)
    monkeypatch.setattr(portal,'UPLOADS',{});monkeypatch.setattr(api,'UPLOADS',portal.UPLOADS)
    return tmp_path,instance


def test_single_rgb_preview_never_calls_a_pair_or_static_model(root):
    path,model=root;r=api.image_post(path,'/__studio__/image-preview',display(),True,'image/png')
    assert r['status']=='PREVIEW_ONLY' and not r['inference_available'] and not model.seen
    assert r['image']['width']==32 and r['image']['geography'] is None


def test_rights_corruption_and_preview_size_fail_closed(root):
    path,_=root
    with pytest.raises(ValueError,match='rights'):api.image_post(path,'/__studio__/image-preview',display(),False,'image/png')
    with pytest.raises(ValueError,match='read safely'):api.decode(path,b'<html>not imagery</html>')
    with pytest.raises(ValueError,match='megapixels'):api.decode(path,display(2049,2049))


def test_ordinary_pair_compares_without_invented_geography_or_inference(root):
    path,model=root;raw,ctype=body(display(),display());r=api.pair(path,raw,ctype)
    assert r['status']=='PREVIEW_ONLY' and r['overlay'] is None and not model.seen
    assert 'candidate_pixels' not in r and any('resolution' in s for s in r['issues'])


def test_dimensions_must_match_and_no_resizing(root):
    path,model=root;raw,c=body(display(),display(16,16));r=api.pair(path,raw,c)
    assert any('dimensions differ' in s for s in r['issues']) and not model.seen
    assert r['images']['before']['width']==32 and r['images']['after']['width']==16


def test_native_aligned_geographic_pair_reuses_frozen_signed_rgb_and_mask(root):
    path,model=root;raw,c=body(tiff(40,nodata=0),tiff(60,nodata=0));r=api.pair(path,raw,c)
    assert r['status']=='EXPERIMENTAL_RGB_CHANGE' and r['overlay'].startswith('data:image/png')
    assert r['valid_pixels']==1023 and r['candidate_pixels']==1023 and r['cutoff']==.65
    assert len(model.seen)==1 and model.seen[0].shape==(1023,3) and np.all(model.seen[0]==20)
    assert r['operational_alerts']==0 and r['mining_attribution']=='UNKNOWN'
    api.image_post(path,'/__studio__/image-forget',json.dumps({'id':r['upload_id']}).encode(),False,'')
    with pytest.raises(ValueError,match='expired'):api.image_post(path,'/__studio__/image-result',json.dumps({'id':r['upload_id']}).encode(),False,'')


def test_geographic_grid_alignment_cannot_be_attested_away(root):
    path,model=root;raw,c=body(tiff(),tiff(transform=Affine(15,0,100000,0,-15,100960)))
    r=api.pair(path,raw,c);assert any('pixel grid' in s for s in r['issues']) and not model.seen


def test_unapproved_or_frozen_test_geography_is_blocked(root):
    path,model=root
    with pytest.raises(ValueError,match='coverage'):api.decode(path,tiff(transform=Affine(30,0,200000,0,-30,200960)))
    p=path/OUT/'manifest.json';d=json.loads(p.read_bytes());d['patches'][0]['split']='test';p.write_text(json.dumps(d))
    with pytest.raises(ValueError,match='coverage'):api.decode(path,tiff())
    assert not model.seen


def test_dates_and_alignment_confirmation_required(root):
    path,model=root;raw,c=body(tiff(),tiff(60),dates=False,aligned=False);r=api.pair(path,raw,c)
    assert r['status']=='PREVIEW_ONLY' and len(r['issues'])==2 and not model.seen


def test_changed_or_missing_model_does_not_run_a_fallback(root):
    path,model=root;(path/portal.RF).write_bytes(b'changed')
    raw,c=body(tiff(),tiff(60));r=api.pair(path,raw,c)
    assert r['status']=='PREVIEW_ONLY' and not r['model_available'] and not model.seen


def test_multipart_missing_duplicate_truncated_and_unknown_fields_rejected():
    with pytest.raises(ValueError):api.multipart(b'--fixture--','multipart/form-data; boundary=fixture')
    raw,c=body(display(),display());raw=raw.replace(b'name="after"',b'name="before"')
    with pytest.raises(ValueError,match='duplicate'):api.multipart(raw,c)
    raw,c=body(display(),display())
    with pytest.raises(ValueError,match='truncated'):api.multipart(raw[:-15],c)


def test_cached_location_lookup_never_acquires_or_guesses(root,monkeypatch):
    path,_=root
    data=dict(id='approved',split='train',crs='EPSG:32646',bounds=[100000,100000,100960,100960])
    monkeypatch.setattr(api,'studio_files',lambda _: {'studio/approved.json':('application/json',json.dumps(data).encode())})
    lon,lat=api.Transformer.from_crs('EPSG:32646','EPSG:4326',always_xy=True).transform(100480,100480)
    r=api.locate(path,json.dumps(dict(longitude=lon,latitude=lat)).encode());assert r['matches'][0]['id']=='approved'
    assert api.locate(path,b'{"longitude":0,"latitude":0}')['status']=='NO_CACHED_COVERAGE'
    for raw in [b'{"longitude":"NaN","latitude":0}',b'{"longitude":true,"latitude":0}',b'{"longitude":181,"latitude":0}']:
        with pytest.raises(ValueError):api.locate(path,raw)

@pytest.mark.parametrize('route',['image-preview','image-pair','image-result','image-forget','locate'])
def test_new_http_routes_preserve_origin_and_size_guards(tmp_path,monkeypatch,route):
    from scripts.phase8_planet_portal import handler,ThreadingHTTPServer
    from threading import Thread
    from http.client import HTTPConnection
    monkeypatch.setattr(api,'image_post',lambda *a,**k:dict(status='SYNTHETIC_CONTRACT_ONLY'))
    with ThreadingHTTPServer(('127.0.0.1',0),handler(tmp_path,{},'127.0.0.1',{})) as server:
        thread=Thread(target=server.serve_forever);thread.start()
        def request(headers):
            c=HTTPConnection('127.0.0.1',server.server_port);c.request('POST','/__studio__/'+route,body=b'{}',headers={'Host':'127.0.0.1',**headers});r=c.getresponse();status=r.status;r.read();c.close();return status
        try:
            assert request({})==403
            assert request({'Sec-Fetch-Site':'same-origin','Origin':'https://untrusted.invalid'})==403
            assert request({'Sec-Fetch-Site':'same-origin','Content-Length':'9000000'})==413
            assert request({'Sec-Fetch-Site':'same-origin'})==200
        finally:server.shutdown();thread.join()

def test_rgb_difference_keeps_negative_sign_and_zero_candidates(root):
    path,model=root;raw,c=body(tiff(60),tiff(40));r=api.pair(path,raw,c)
    assert np.all(model.seen[0]==-20) and r['candidate_pixels']==0
    assert r['status']=='EXPERIMENTAL_RGB_CHANGE' and r['mining_attribution']=='UNKNOWN'


def test_legacy_named_rgb_missing_dates_cannot_trigger_model(root):
    from tests.test_investigation import upload_bytes
    path,model=root;r=portal.inspect_upload(path,upload_bytes())
    assert r['rgb_probabilities'] is None and not model.seen and r['images']['before']
