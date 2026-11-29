"""Isolated, label-free research variant; frozen Investigation V3.1 is never altered."""
import numpy as np
from src.phase25.investigation import combine


def field(v, name):
    return np.asarray(v.get(name, np.full(next(iter(v.values())).shape, np.nan)), float)


def fit_quality(rows):
    """Equal capped contribution per TRAIN spatial group, never labels or evaluation rows."""
    if not rows or any(r['split'] != 'train' for r, _ in rows):
        raise ValueError('TRAIN-only quality fitting')
    names = ['optical', 'sar', 'dw', 'follow', 'seasonal_amplitude']
    groups = sorted({r['group_id'] for r, _ in rows})
    values = {k: [] for k in names}
    for group in groups:
        vv = [v for r, v in rows if r['group_id'] == group]
        for name in names:
            arrays = []
            for v in vv:
                if name == 'follow': a = field(v, 'follow_count')
                elif name == 'seasonal_amplitude':
                    aa = []
                    for s in ['before', 'after']:
                        x = abs(field(v, s+'_late_NDVI')-field(v, s+'_early_NDVI'))
                        x[(field(v, s+'_late_count') < 2) | (field(v, s+'_early_count') < 2)] = np.nan
                        aa.append(x)
                    a = np.fmax(*aa)
                else:
                    a = np.minimum(field(v, 'before_'+name+'_count'), field(v, 'after_'+name+'_count'))
                arrays.append(a.ravel())
            a = np.concatenate(arrays);a = np.sort(a[np.isfinite(a) & (a > 0)])
            if len(a): values[name].extend(a[np.linspace(0,len(a)-1,min(2048,len(a)),dtype=int)].tolist())
    q = {k: max(float(np.quantile(a,.9)), .05 if k=='seasonal_amplitude' else 2.) if a else None for k,a in values.items()}
    return dict(schema='research-quality/1',groups=groups,group_cap=2048,q90=q,fit_split='train',labels_used=False)


def agriculture(v, parts, fit, mode):
    """Continuous competing-context attenuation, NOT agriculture classification."""
    if mode not in ['pair','retrospective']: raise ValueError('Timing mode')
    crop = np.fmax(field(v,'before_crops'),field(v,'after_crops'))
    count = np.minimum(field(v,'before_dw_count'),field(v,'after_dw_count'))
    q = fit['q90']['dw']
    known = np.isfinite(crop) & np.isfinite(count) & (count >= 2)
    crop = np.clip(crop,0,1)
    # A historical crop map strengthens existing spectral context only; never a stand-alone veto.
    crop = np.where(field(v,'land_cover')==40,np.sqrt(crop),crop)
    quality = np.clip(count/q,0,1) if q else np.zeros_like(crop)
    crop = np.where(known,crop*quality,0.)
    temporal=[]
    for s in ['before','after']:
        a = abs(field(v,s+'_late_NDVI')-field(v,s+'_early_NDVI'))
        valid = (field(v,s+'_early_count')>=2)&(field(v,s+'_late_count')>=2)
        temporal.append(np.where(valid,np.clip(a/(fit['q90']['seasonal_amplitude'] or .05),0,1),np.nan))
    fluctuation = np.fmax(*temporal)
    # If subseason observations are absent, context attenuation is explicitly not a phenology test.
    change = np.minimum(parts['values'][0],parts['values'][1])
    pair = np.where(np.isfinite(fluctuation),fluctuation,change)
    penalty = crop*pair
    recovery = np.full(crop.shape,np.nan);persistence=recovery.copy()
    if mode == 'retrospective':
        loss = field(v,'before_NDVI')-field(v,'after_NDVI')
        exposure = field(v,'after_BSI')-field(v,'before_BSI')
        ok = (field(v,'follow_count')>=2)&(loss>.05)&(exposure>.02)&np.isfinite(field(v,'follow_NDVI'))&np.isfinite(field(v,'follow_BSI'))
        recovery = np.where(ok,np.clip((field(v,'follow_NDVI')-field(v,'after_NDVI'))/np.maximum(loss,.05),0,1),np.nan)
        persistence = np.where(ok,np.clip((field(v,'follow_BSI')-field(v,'before_BSI'))/np.maximum(exposure,.02),0,1),np.nan)
        # Equal arithmetic combination of distinct bounded reversibility diagnostics; not calibrated.
        penalty = np.where(ok,crop*(pair+recovery+1-persistence)/3,penalty)
    return dict(penalty=np.clip(penalty,0,1),crop_context=crop,crop_known=known,subseason_known=np.isfinite(fluctuation),recovery=recovery,bare_persistence=persistence)


def quality_maps(v, parts, fit):
    shape=parts['valid'].shape;q=np.ones((7,*shape),float)
    for family,name in [(0,'optical'),(1,'optical'),(2,'sar')]:
        n=np.minimum(field(v,'before_'+name+'_count'),field(v,'after_'+name+'_count'))
        scale=fit['q90'][name]
        q[family]=np.where(np.isfinite(n),np.clip(n/scale,0,1),0) if scale else 0
    scale=fit['q90']['follow'];n=field(v,'follow_count')
    q[3]=np.where(np.isfinite(n),np.clip(n/scale,0,1),0) if scale else 0
    # No look-angle/aspect/shadow QA exists: do not fabricate SAR terrain reliability.
    # Terrain/geology/environment retain frozen availability only, no invented accuracy discount.
    return q


def revised(parts, weights, v, fit, mode, threshold=60, reliability=False, penalty=False):
    z=combine(parts,weights,threshold)
    if reliability:
        w=np.asarray(weights,float);w=w/w.sum();a=parts['values'];q=quality_maps(v,parts,fit)
        mass=np.where(np.isfinite(a),q*w[:,None,None],0);total=mass.sum(0)
        c=np.divide(np.nan_to_num(a)*mass*100,total[None],out=np.zeros_like(a),where=total[None]>0)
        score=c.sum(0);score[~np.isfinite(z['score'])|(total<.6)]=np.nan
        z=dict(z,score=score,contributions=c,quality_mass=total)
    else:z['quality_mass']=z['coverage'].copy()
    diagnostics=agriculture(v,parts,fit,mode)
    if penalty:z['score']=z['score']*(1-diagnostics['penalty'])
    a=parts['values'];s=z['score']
    z['candidate']=np.isfinite(s)&(s>=threshold)&(a[0]>=.25)&(a[1]>=.25)&((s-z['alternative'])>=10)
    z['diagnostics']=diagnostics
    return z


def match_water_records(records, station_name, longitude, latitude, start, end):
    """Name AND coordinate AND exact date-range gate; no nearby-station substitution."""
    from datetime import datetime
    import math
    selected=[]
    for r in records:
        if str(r.get('Station','')).strip().upper()!=station_name.upper():continue
        try:
            date=datetime.strptime(r['Data Acquisition Time'],'%d-%m-%Y %H:%M')
            lon,lat=float(r['Longitude']),float(r['Latitude'])
        except (ValueError,TypeError,KeyError):continue
        if not all(math.isfinite(x) for x in [lon,lat]):continue
        # Coordinate precision tolerance only, not hydrological proximity (about 1 metre).
        if abs(lon-longitude)>1e-5 or abs(lat-latitude)>1e-5:continue
        if start<=date<end:selected.append(r)
    return selected
