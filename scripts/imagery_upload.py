"""Bounded local image previews and contract-qualified RGB pair screening. No training."""
import base64,hashlib,io,json,warnings
from datetime import date
from email.parser import BytesParser
from email.policy import default
from pathlib import Path
import numpy as np
from PIL import Image,UnidentifiedImageError
from rasterio.io import MemoryFile
from rasterio import Env
from shapely.geometry import box,Point,shape
from rasterio.warp import transform_geom
from pyproj import Transformer
from scripts.investigation_dataset import OUT
from scripts.investigation_portal import inspect_upload,UPLOADS,RF,RF_SHA,studio_files
from src.phase25.dataset import sha

MAX_BYTES=8_000_000
MAX_PIXELS=2048*2048


def png(rgba):
    image=Image.fromarray(rgba.astype('uint8'));image.thumbnail((1024,1024),Image.Resampling.BILINEAR)
    b=io.BytesIO();image.save(b,format='PNG');return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()


def allowed_grid(root,ds):
    if ds.crs.to_epsg()!=32646 or ds.transform.b!=0 or ds.transform.d!=0 or ds.transform.a<=0 or ds.transform.e>=0:
        raise ValueError('This geographic image needs an approved north-up EPSG:32646 grid. No automatic warping is performed.')
    if ds.width>256 or ds.height>256:raise ValueError('Geographic uploads are limited to 256 × 256 native pixels. Export a small approved window; do not resize it.')
    m=json.loads((Path(root)/OUT/'manifest.json').read_bytes());g=box(*ds.bounds)
    if not any(r['split'] in ['train','validation'] and shape(transform_geom(r['crs'],ds.crs.to_string(),box(*r['bounds']).__geo_interface__)).buffer(1e-8).covers(g) for r in m['patches']):
        raise ValueError('No approved development coverage for this geographic image. Frozen TEST and unknown regions remain blocked.')


def decode(root,raw):
    if not raw or len(raw)>MAX_BYTES:raise ValueError('Choose an image smaller than 8 MB; the pair must also total less than 8 MB.')
    geo=None;rgb=None;valid=None
    is_tiff=raw[:4] in [b'II*\x00',b'MM\x00*',b'II+\x00',b'MM\x00+']
    if is_tiff:
        with warnings.catch_warnings():
            warnings.simplefilter('ignore',category=__import__('rasterio').errors.NotGeoreferencedWarning)
            with MemoryFile(raw) as m,m.open() as ds:
                if ds.subdatasets:raise ValueError('Use one image per TIFF file, not a multipage TIFF.')
                if ds.width*ds.height>MAX_PIXELS or ds.count>64:raise ValueError('Preview limit: 4 megapixels and at most 64 TIFF bands.')
                if ds.crs:
                    allowed_grid(root,ds)  # Header gate BEFORE reading any georeferenced pixels.
                    geo=dict(crs=ds.crs.to_string(),affine=list(ds.transform)[:6],resolution=[abs(ds.transform.a),abs(ds.transform.e)],bounds=list(ds.bounds))
                    colors=[c.name for c in ds.colorinterp]
                    if not all(c in colors for c in ['red','green','blue']) or set(ds.dtypes)!={'uint8'}:
                        raise ValueError('This TIFF has no explicit native 8-bit RGB display bands. Use Advanced Settings for the named multi-sensor stack; bands will not be guessed.')
                    a=ds.read([colors.index(c)+1 for c in ['red','green','blue']],masked=True)
                    valid=~np.ma.getmaskarray(a).any(0);rgb=a.filled(0).transpose(1,2,0)
                    rgba=np.dstack([rgb,valid.astype('uint8')*255]);tags=ds.tags()
                    return dict(width=ds.width,height=ds.height,format='TIFF',mode='RGB',geography=geo,acquisition_date=tags.get('acquisition_date') or tags.get('date') or None,source_sha256=hashlib.sha256(raw).hexdigest(),preview=png(rgba),valid_pixels=int(valid.sum())),rgb,valid
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('error',Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(raw)) as image:
                if image.format not in ['JPEG','PNG','TIFF']:raise ValueError('Supported formats: JPG, PNG and TIFF. Renaming another format is not sufficient.')
                if image.width*image.height>MAX_PIXELS:raise ValueError('Preview limit: 4 megapixels. Choose a smaller display image.')
                if getattr(image,'n_frames',1)!=1:raise ValueError('Use one still image per file, not an animated or multipage image.')
                if image.mode not in ['RGB','RGBA','L','LA','P']:raise ValueError('This image has unsupported radiometry. Use the advanced named-band GeoTIFF workflow; no automatic spectral conversion is performed.')
                mode=image.mode;fmt=image.format;rgba=np.asarray(image.convert('RGBA'));valid=rgba[:,:,3]>0
                return dict(width=image.width,height=image.height,format=fmt,mode=mode,geography=None,acquisition_date=None,source_sha256=hashlib.sha256(raw).hexdigest(),preview=png(rgba),valid_pixels=int(valid.sum())),rgba[:,:,:3],valid
    except (UnidentifiedImageError,Image.DecompressionBombError,Image.DecompressionBombWarning) as e:
        raise ValueError('The file could not be read safely as a supported satellite display image.') from e


def multipart(raw,content_type):
    if len(raw)>MAX_BYTES or not content_type.startswith('multipart/form-data;'):raise ValueError('Upload a before/after pair using the two file selectors (8 MB combined).')
    if len(content_type)>1024 or '\r' in content_type or '\n' in content_type:raise ValueError('Invalid paired-upload content type.')
    message=BytesParser(policy=default).parsebytes(('Content-Type: '+content_type+'\r\nMIME-Version: 1.0\r\n\r\n').encode()+raw)
    if message.defects:raise ValueError('The paired upload is truncated or malformed.')
    if not message.is_multipart():raise ValueError('The paired upload is incomplete.')
    values={};allowed={'before','after','before_date','after_date','aligned'}
    for part in message.iter_parts():
        key=part.get_param('name',header='content-disposition')
        if key not in allowed or key in values or part.is_multipart():raise ValueError('Unexpected or duplicate paired-upload field.')
        values[key]=part.get_payload(decode=True) or b''
    if not values.get('before') or not values.get('after'):raise ValueError('Add both the before and after image.')
    for key in ['before_date','after_date','aligned']:
        if len(values.get(key,b''))>32:raise ValueError('Invalid pair metadata.')
    return values


def pair(root,raw,content_type):
    v=multipart(raw,content_type);b,bx,bm=decode(root,v['before']);a,ax,am=decode(root,v['after']);issues=[]
    if (b['width'],b['height'])!=(a['width'],a['height']):issues.append('Pixel dimensions differ. Export the same footprint on the same grid; do not stretch an image to match.')
    if not b['geography'] or not a['geography']:issues.append('Geographic alignment and ground resolution cannot be verified from these display files. Visual comparison only; use aligned RGB GeoTIFFs for automatic screening.')
    elif b['geography']!=a['geography']:issues.append('The CRS, pixel grid, extent or resolution differs. No automatic registration, reprojection or resizing is applied.')
    dates={s:(v.get(s+'_date',b'').decode('ascii',errors='replace') or item['acquisition_date']) for s,item in [('before',b),('after',a)]}
    try:
        if not dates['before'] or not dates['after'] or date.fromisoformat(dates['before'])>=date.fromisoformat(dates['after']):raise ValueError()
    except ValueError:issues.append('Provide ordered acquisition dates: the before date must precede the after date.')
    if v.get('aligned')!=b'confirmed':issues.append('Confirm both images depict the same area and that stable landmarks align. Shared grids alone do not establish positional accuracy.')
    model=Path(root)/RF;available=model.exists() and sha(model)==RF_SHA
    if not available:issues.append('The verified RGB change checkpoint is unavailable. Previews remain usable; no substitute model will run.')
    result=dict(status='PREVIEW_ONLY',images={'before':b,'after':a},issues=issues,model_available=available,model='Frozen 100-tree RGB difference RF',cutoff=.65,operational_alerts=0,mining_attribution='UNKNOWN',geography=None,overlay=None,source_hashes={s:i['source_sha256'] for s,i in [('before',b),('after',a)]},dates=dates,limitations='Experimental RGB benchmark transfer only. Sensor, season, radiometry and resolution may differ from training. Votes are not calibrated mining probabilities. Clouds, illumination and registration errors can resemble change. No mining attribution or operational alerts.')
    result['date_provenance']={s:'USER_SUPPLIED' if v.get(s+'_date') else 'TIFF_METADATA_UNVERIFIED' for s in ['before','after']}
    if issues:return result
    valid=bm&am
    if not valid.any():raise ValueError('The pair has no common valid pixels. No screening result was generated.')
    # The same six named native uint8 bands and signed differences as the existing endpoint.
    from rasterio import Affine
    with Env(GDAL_TIFF_INTERNAL_MASK=True),MemoryFile() as m:
        with m.open(driver='GTiff',width=b['width'],height=b['height'],count=6,dtype='uint8',crs=b['geography']['crs'],transform=Affine(*b['geography']['affine'])) as ds:
            ds.write(np.concatenate([bx.transpose(2,0,1),ax.transpose(2,0,1)]));ds.descriptions=tuple(s+'_'+c for s in ['before','after'] for c in ['R','G','B']);ds.write_mask(valid.astype('uint8')*255);ds.update_tags(before_date=dates['before'],after_date=dates['after'])
        data=inspect_upload(root,m.read())
    if data['rgb_probabilities'] is None:raise ValueError('The RGB model contract could not be verified. No inference result is available.')
    prob=np.asarray(data['rgb_probabilities'],float);mask=valid&np.isfinite(prob)&(prob>=.65);rgba=np.zeros((*mask.shape,4),dtype='uint8');rgba[mask]=[243,176,80,220]
    result.update(status='EXPERIMENTAL_RGB_CHANGE',upload_id=data['id'],geography=b['geography'],overlay=png(rgba),valid_pixels=int(valid.sum()),candidate_pixels=int(mask.sum()),candidate_valid_pct=float(mask.sum()/valid.sum()*100))
    return result


def locate(root,raw):
    obj=json.loads(raw)
    try:lon=float(obj['longitude']);lat=float(obj['latitude'])
    except (ValueError,TypeError,KeyError):raise ValueError('Enter longitude and latitude as decimal degrees.')
    if isinstance(obj['longitude'],bool) or isinstance(obj['latitude'],bool) or not np.isfinite([lon,lat]).all() or not -180<=lon<=180 or not -90<=lat<=90:raise ValueError('Longitude must be −180 to 180 and latitude −90 to 90.')
    assets=studio_files(root);matches=[]
    for key,(_,body) in assets.items():
        if not key.endswith('.json') or key.endswith('snapshot.json'):continue
        data=json.loads(body);x,y=Transformer.from_crs('EPSG:4326',data['crs'],always_xy=True).transform(lon,lat)
        if box(*data['bounds']).covers(Point(x,y)):matches.append(dict(id=data['id'],split=data['split'],dataset='external' if key.startswith('studio-external/') else 'development'))
    return dict(status='CACHED_COVERAGE' if matches else 'NO_CACHED_COVERAGE',matches=matches,operational_alerts=0,message='Only existing approved cached coverage is queried. No new satellite requests, live inference, or TEST access.')


def image_post(root,path,raw,rights,content_type):
    if path in ['/__studio__/image-result','/__studio__/image-forget']:
        obj=json.loads(raw);pid=obj.get('id')
        if not isinstance(pid,str) or not pid.startswith('upload-'):raise ValueError('Invalid temporary upload identifier.')
        if path.endswith('forget'):UPLOADS.pop(pid,None);return dict(status='CLEARED')
        if pid not in UPLOADS:raise ValueError('This temporary upload expired or was cleared. Please upload it again.')
        return UPLOADS[pid]
    if path=='/__studio__/locate':return locate(root,raw)
    if not rights:raise ValueError('Confirm private-use rights and that the files contain no frozen TEST imagery.')
    if path=='/__studio__/image-preview':
        info,_,_=decode(root,raw)
        return dict(status='PREVIEW_ONLY',image=info,inference_available=False,message='Single-image mining inference is unavailable for ordinary RGB. The static research U-Net requires calibrated green/red/NIR bands, not this RGB display image.',operational_alerts=0)
    if path=='/__studio__/image-pair':return pair(root,raw,content_type)
    raise ValueError('Unknown image upload endpoint.')
