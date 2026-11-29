"""Synthetic invariants only; no mining ground truth or real model training."""
from datetime import datetime
import numpy as np
import pytest
from src.phase25.investigation import components,combine,PHYSICAL
from src.phase25.research_strengthening import fit_quality,agriculture,revised,match_water_records,quality_maps


def fixture():
    a=lambda n:np.full((8,8),n,dtype=float)
    v={}
    for s,n,b in [('before',.7,-.2),('after',.3,.2)]:
        v.update({s+'_NDVI':a(n),s+'_BSI':a(b),s+'_NDWI':a(-.2),s+'_VV':a(-10 if s=='before' else -13),s+'_VH':a(-14 if s=='before' else -16),s+'_optical_count':a(20),s+'_sar_count':a(10),s+'_dw_count':a(20),s+'_crops':a(.25),s+'_built':a(0),s+'_early_NDVI':a(n-.1),s+'_late_NDVI':a(n+.1),s+'_early_count':a(5),s+'_late_count':a(5)})
    v.update(follow_NDVI=a(.65),follow_BSI=a(-.1),follow_count=a(20),land_cover=a(40),slope=a(15),surface_water=a(0),rainfall=a(20))
    fit=fit_quality([({'split':'train','group_id':'a'},v)])
    p=components(v,dict(ndvi=.3,soil=.1,sar=2,rain=100),retrospective=True)
    return v,p,fit


def test_train_only_and_order_invariant_group_statistics():
    v,_,_=fixture()
    with pytest.raises(ValueError,match='TRAIN-only'):fit_quality([({'split':'validation','group_id':'b'},v)])
    rows=[({'split':'train','group_id':g},v) for g in ['b','a']]
    assert fit_quality(rows)==fit_quality(rows[::-1])
    assert fit_quality(rows)['labels_used'] is False


def test_continuous_crop_context_not_cropland_blanket_veto():
    v,p,fit=fixture();d=agriculture(v,p,fit,'pair')
    assert np.all((d['penalty']>0)&(d['penalty']<1))
    v['before_early_NDVI'][:]=v['before_late_NDVI'];v['after_early_NDVI'][:]=v['after_late_NDVI']
    assert np.all(agriculture(v,p,fit,'pair')['penalty']==0)


def test_pair_does_not_read_future_values():
    v,p,fit=fixture();p['values'][3]=np.nan;w=PHYSICAL.copy();w[3]=0
    before=revised(p,w,v,fit,'pair',reliability=True,penalty=True)
    for key in v:
        if key.startswith('follow'):v[key][:]=np.nan
    after=revised(p,w,v,fit,'pair',reliability=True,penalty=True)
    assert np.allclose(before['score'],after['score'],equal_nan=True)
    assert np.array_equal(before['candidate'],after['candidate'])


def test_recovery_and_bare_persistence_are_bounded_and_retrospective_only():
    v,p,fit=fixture();a=agriculture(v,p,fit,'retrospective')
    assert np.allclose(a['recovery'],.875) and np.allclose(a['bare_persistence'],.25)
    assert np.isnan(agriculture(v,p,fit,'pair')['recovery']).all()


def test_missing_crop_context_is_unknown_not_verified_negative():
    v,p,fit=fixture();v['before_crops'][:]=np.nan;v['after_crops'][:]=np.nan
    a=agriculture(v,p,fit,'pair');assert not a['crop_known'].any();assert not a['penalty'].any()


def test_attenuation_never_increases_score_or_changes_nominal_support():
    v,p,fit=fixture();b=combine(p,PHYSICAL);z=revised(p,PHYSICAL,v,fit,'retrospective',penalty=True)
    assert np.array_equal(np.isfinite(z['score']),np.isfinite(b['score']))
    assert np.all(z['score']<=b['score']);assert not np.any(z['candidate']&~b['candidate'])


def test_poor_count_quality_abstains_and_never_fills_invalid_core():
    v,p,fit=fixture();v['before_optical_count'][:]=2;v['after_optical_count'][:]=2;v['before_sar_count'][:]=2;v['after_sar_count'][:]=2;v['follow_count'][:]=2
    z=revised(p,PHYSICAL,v,fit,'retrospective',reliability=True)
    assert np.isnan(z['score']).all() and not z['candidate'].any()
    p['valid'][:]=False;assert np.isnan(revised(p,PHYSICAL,v,fit,'pair')['score']).all()


def test_terrain_reliability_not_invented_from_slope():
    v,p,fit=fixture();before=quality_maps(v,p,fit);v['slope'][:]=89
    assert np.array_equal(before,quality_maps(v,p,fit))


def test_missing_subseason_features_does_not_invent_crop_periodicity():
    v,p,fit=fixture()
    for name in list(v):
        if '_early_' in name or '_late_' in name:del v[name]
    a=agriculture(v,p,fit,'pair');assert not a['subseason_known'].any();assert np.isfinite(a['penalty']).all()


def test_exact_water_station_date_and_coordinate_gates():
    r={'Station':'A','Longitude':'92.1','Latitude':'25.1','Data Acquisition Time':'01-01-2024 08:30'}
    start,end=datetime(2023,11,1),datetime(2024,4,1)
    assert len(match_water_records([r],'A',92.1,25.1,start,end))==1
    for bad in [{**r,'Station':'Nearby A'},{**r,'Longitude':'92.101'},{**r,'Data Acquisition Time':'01-01-2021 08:30'},{**r,'Latitude':'nan'}]:
        assert not match_water_records([bad],'A',92.1,25.1,start,end)


def test_completed_private_receipts_preserve_baseline_and_module():
    import json
    from pathlib import Path
    from src.phase25.dataset import sha
    root=Path('outputs/phase25/experiments/research-strengthening-v1')
    if not (root/'frozen-protocol.json').exists():pytest.skip('Private research cache not installed')
    spec=json.loads((root/'frozen-protocol.json').read_bytes())
    from scripts.research_strengthening import verify_method_hash
    verify_method_hash(spec['module_sha256'])
    for name,digest in spec['source_hashes'].items():assert sha(Path(name))==digest
    result=json.loads((root/'analysis-v2/results.json').read_bytes())
    assert result['rows']==3636 and result['promotion'] is False and result['baseline_reproduction']=='PASS'
    assert result['independent_mining_accuracy'] is None and result['operational_alerts']==0
    for name,digest in result['outputs'].items():assert sha(root/'analysis-v2'/name)==digest
    receipt=json.loads((root/'presentation/receipt.json').read_bytes())
    for name,digest in receipt['outputs'].items():assert sha(root/'presentation'/name)==digest
    assert receipt['rescored'] is False


def test_source_identity_accepts_only_line_endings(tmp_path,monkeypatch):
    import hashlib
    import scripts.research_strengthening as runner
    p=tmp_path/'method.py';p.write_bytes(b'x=1\r\n');expected=hashlib.sha256(p.read_bytes()).hexdigest();monkeypatch.setattr(runner,'CODE',p)
    p.write_bytes(b'x=1\n');runner.verify_method_hash(expected)
    p.write_bytes(b'x=2\n')
    with pytest.raises(ValueError,match='Frozen method changed'):runner.verify_method_hash(expected)


def test_git_staged_method_matches_actual_executed_source():
    import json,subprocess,tempfile
    from pathlib import Path
    import scripts.research_strengthening as runner
    root=Path('outputs/phase25/experiments/research-strengthening-v1')
    if not (root/'frozen-protocol.json').exists():pytest.skip('Private cache unavailable')
    expected=json.loads((root/'frozen-protocol.json').read_bytes())['module_sha256']
    raw=subprocess.check_output(['git','show',':src/phase25/research_strengthening.py'])
    old=runner.CODE
    try:
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'source.py';p.write_bytes(raw);runner.CODE=p;runner.verify_method_hash(expected)
    finally:runner.CODE=old
