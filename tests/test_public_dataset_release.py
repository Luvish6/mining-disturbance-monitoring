"""Focused offline public release contracts; no acquisition, fitting or TEST payloads."""
import copy
import json
from pathlib import Path

import pytest

from scripts import package_minechange_india as release


def row(split='train'):
    group=next(f'{x}:557' for x in range(70,100) if release.partition(f'{x}:557')==split)
    x,y=map(int,group.split(':'))
    left,bottom=x*5000+150,y*5000+150
    return dict(patch_id='fixture',group_id=group,split=split,crs='EPSG:32646',shape=[32,32],affine=[30,0,left,0,-30,bottom+960],bounds=[left,bottom,left+960,bottom+960])


def test_spatial_contract_accepts_train_and_validation():
    a,b=row(),row('validation');b['patch_id']='fixture_val'
    release.check_spatial([a,b])


@pytest.mark.parametrize('fault',['test','duplicate','wrong_group','bad_grid','bad_crs','core_escape','overlap'])
def test_spatial_contract_fails_closed(fault):
    a=row();rows=[a]
    if fault=='test':a['split']='test'
    elif fault=='duplicate':rows.append(copy.deepcopy(a))
    elif fault=='wrong_group':a['split']='validation'
    elif fault=='bad_grid':a['affine'][0]=20
    elif fault=='bad_crs':a['crs']='EPSG:4326'
    elif fault=='core_escape':a['bounds'][0]-=300
    elif fault=='overlap':
        b=copy.deepcopy(a);b['patch_id']='other';rows.append(b)
    with pytest.raises(ValueError):release.check_spatial(rows)


def test_public_metadata_uses_allowlist():
    value={'before':{'s2_ids':['verified-product'],'s2_dates_ms':[1],'token':'private','order':'restricted','order_ids':['private'],'url':'private'},'relative_orbit':77,'private_path':'secret'}
    assert release.metadata_only(value)=={'before':{'s2_ids':['verified-product'],'s2_dates_ms':[1]},'relative_orbit':77}


def test_context_and_future_semantics():
    assert release.definition('rainfall')[1:] == ('mm','AFTER seasonal total minus BEFORE seasonal total; coarse context')
    assert len(release.ANNOTATION)==24
    assert 'temporal_persistence' in release.ANNOTATION
    assert {'ngdr_lithology_code','ngdr_lease_presence'} <= release.EXCLUDED.keys()
    assert len(release.QUALITY)==8


def test_annotation_functions_have_no_restricted_dependencies():
    records,code=release.label_dependency_audit()
    assert len(records)==2
    assert all(r['status']=='OPEN_SOURCE_INPUTS_ONLY_NO_NGDR_OR_LICENSED_IMAGERY' for r in records)
    compile(code,'published_rules','exec')


def test_actual_release_integrity_and_class_support():
    archive=release.OUT/'MineChange-India-v1.0.zip'
    if not archive.exists():pytest.skip('Local ignored release not present in a fresh clone')
    verified=release.verify(archive)
    assert verified['patches_loaded']==82
    assert verified['checksums_verified']>=500
    stats=json.loads((release.PACKAGE/'statistics.json').read_bytes())
    assert stats['class_counts']['train']=={'0':20777,'1':84,'2':1,'3':0,'4':588,'255':50230}
    assert stats['class_counts']['validation']=={'0':3057,'1':84,'2':0,'3':0,'4':95,'255':9052}
    assert stats['verified_mining_labels']==0
    assert stats['provenance_status_counts']=={'INCOMPLETE_LEGACY_ORIGINAL_IDS':80,'EXACT_CACHED_EXPORT_METADATA':2}
    for filename in ['README.md','DATASET_CARD.md','LICENSE','ATTRIBUTION.md','CITATION.cff','zenodo-metadata.json','dataset-metadata.json','huggingface-metadata.json','feature_dictionary.csv']:
        assert (release.PACKAGE/filename).is_file()
    manifest=json.loads((release.PACKAGE/'manifest.json').read_bytes())
    assert not set(manifest['predictor_bands']) & (set(release.EXCLUDED)|set(release.ANNOTATION))
    kaggle=json.loads((release.PACKAGE/'dataset-metadata.json').read_bytes())
    assert len(kaggle['title'])<=50 and kaggle['isPrivate']
    assert 'REPLACE_WITH_KAGGLE_OWNER/' in kaggle['id']



def test_archive_rejects_path_traversal(tmp_path,monkeypatch):
    import zipfile
    monkeypatch.setattr(release,'QA',tmp_path/'qa')
    archive=tmp_path/'unsafe.zip'
    with zipfile.ZipFile(archive,'w') as z:z.writestr('../escape.txt','not allowed')
    with pytest.raises(ValueError,match='Unsafe archive'):release.verify(archive)
    assert not (tmp_path/'escape.txt').exists()


def test_verify_does_not_trust_stale_extraction(tmp_path,monkeypatch):
    import zipfile
    monkeypatch.setattr(release,'QA',tmp_path/'qa')
    extracted=release.QA/'extracted';extracted.mkdir(parents=True)
    (extracted/'entry.txt').write_text('stale',encoding='utf-8')
    archive=tmp_path/'changed.zip'
    with zipfile.ZipFile(archive,'w') as z:z.writestr('entry.txt','different valid CRC payload')
    with pytest.raises(ValueError,match='Archive/extraction byte mismatch'):release.verify(archive)
