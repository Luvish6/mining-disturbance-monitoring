"""One frozen compatible SSL replay; no fit, threshold change or RGB transfer."""
import json,time
from pathlib import Path
import numpy as np,rasterio,torch
from scipy.stats import spearmanr
from scripts.indian_ssl_pilot import Encoder
from src.phase25.minemind import change
from src.phase25.external_cohort import ROOT,ORIGINAL,save,table
from src.phase25.dataset import sha
from scripts.investigation_portal import filtered
from src.phase25.investigation import combine
from scripts.external_cohort_acquire import validate
from scripts.phase25b_cached import tif
from src.phase25.features import Grid

def run():
 start=time.perf_counter();out=ROOT/'frozen_ssl'
 if out.exists():raise ValueError('Preserve frozen SSL replay')
 base=Path('outputs/indian_ssl_pilot_v1');manifest=json.loads((base/'manifest.json').read_bytes());old=json.loads((base/'metrics.json').read_bytes());checkpoint=base/'encoder.pt'
 if sha(checkpoint)!=manifest['encoder_sha256']:raise ValueError('Frozen SSL hash changed')
 weights=torch.load(checkpoint,map_location='cpu',weights_only=True);model=Encoder();model.load_state_dict(weights['state'],strict=True);model.eval().requires_grad_(False);torch.set_num_threads(2)
 center=np.asarray(weights['center']);spread=np.asarray(weights['spread']);threshold=old['calibration']['thresholds']['ssl'];plan=json.loads((ROOT/'plan.json').read_bytes());accepted={r['id']:r for r in json.loads((ROOT/'acquisition.json').read_bytes())['accepted']};cfg=json.loads((ORIGINAL/'config.json').read_bytes());rows=[];out.mkdir()
 for r in plan['sites']:
  if r['id'] not in accepted:continue
  rec=accepted[r['id']];source=ROOT/r['id']/'observations.tif'
  if sha(source)!=rec['sha256']:raise ValueError('External source mismatch')
  v=validate(source.read_bytes(),r,rec['bands']);payload=json.loads((ROOT/'processed'/r['id']/'studio.json').read_bytes());p=payload['modes']['pair'];parts=dict(values=np.asarray(p['contributions'],float),valid=np.asarray(p['valid'],bool),competitors=np.asarray(p['competitors'],float));w=combine(parts,cfg['adaptive_weights']['pair'],60)
  a=np.stack([v['before_VV'],v['before_VH'],v['before_ssl_NDVI'],v['before_ssl_NDTI']]);b=np.stack([v['after_VV'],v['after_VH'],v['after_ssl_NDVI'],v['after_ssl_NDTI']]);mask=np.isfinite(a).all(0)&np.isfinite(b).all(0)&np.isfinite(w['score'])&(v['slope']<=25)
  for s in ['before','after']:mask&=(v[s+'_sar_count']>=2)&(v[s+'_ssl_count']>=2)
  scores=np.full(mask.shape,np.nan)
  if mask.any():scores[mask]=change(model,a[:,mask].T,b[:,mask].T,center,spread,'both')[0]
  ss=filtered(dict(candidate=mask&(scores>=threshold)));ws=filtered(dict(candidate=mask&w['candidate']));union=(ss|ws).sum();corr=spearmanr(scores[mask],w['score'][mask]).statistic if mask.sum()>1 and np.std(scores[mask]) and np.std(w['score'][mask]) else np.nan
  rows.append(dict(id=r['id'],context=r['role'],common_cells=int(mask.sum()),frozen_ssl_threshold=threshold,ssl_candidate_cells=int(ss.sum()),adaptive_candidate_cells=int(ws.sum()),ssl_candidate_ha=float(ss.sum()*.09),adaptive_candidate_ha=float(ws.sum()*.09),candidate_jaccard=float((ss&ws).sum()/union) if union else None,score_spearman=float(corr) if np.isfinite(corr) else None,reference_status='PENDING',repeatability='UNDEFINED:noindependentscene-disjointreplicashere',accuracy=None))
  tif(out/(r['id']+'.tif'),np.stack([scores,mask,ss,ws]).astype('float32'),Grid(r['crs'],tuple(r['affine']),tuple(r['shape'])),['FROZEN_SSL_DISTANCE_NOT_PROBABILITY','COMMON_SUPPORT','SSL_UNKNOWN_CANDIDATE','ADAPTIVE_UNKNOWN_CANDIDATE'])
 table(out/'comparison.csv',rows);save(out/'receipt.json',dict(checkpoint_sha256=sha(checkpoint),normalization='UnchangedcheckpointTRAINcenter/spread',threshold=threshold,fit=False,sites=len(rows),runtime_seconds=time.perf_counter()-start,mask='Identicalpair-onlysupport;originalSSL<=25degreeconstraintonlyforpairedcomparison;mainweightedresultsunrestrictedbyslope',warning='Cross-methodrankingagreementisnotaccuracyorreplicarepeatability;miningreferencespending',sha256={p.name:sha(p) for p in out.iterdir() if p.is_file()}));print(json.dumps(json.loads((out/'receipt.json').read_bytes())))
if __name__=='__main__':run()
