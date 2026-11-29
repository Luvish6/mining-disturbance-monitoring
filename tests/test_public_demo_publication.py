from pathlib import Path
import hashlib
import json
import pytest
from scripts.audit_publication import public_demo_inventory


def test_public_release_is_exact_reviewed_text_subset():
    p=Path('frontend/demo-data/release.json');inventory=public_demo_inventory(p.read_bytes())
    assert len(inventory)==23
    assert all(Path(n).suffix in {'.json','.csv'} for n in inventory)
    for name,expected in inventory.items():assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==expected


def test_modified_release_fails_closed():
    raw=Path('frontend/demo-data/release.json').read_bytes()
    with pytest.raises(ValueError):public_demo_inventory(raw+b' ')


def test_public_context_and_test_payloads_are_excluded():
    base=Path('frontend/demo-data');s=json.loads((base/'__experimental__/studio/snapshot.json').read_bytes())
    assert len(s['patches'])==3 and all(p['split']=='train' for p in s['patches'])
    for row in s['patches']:
        p=json.loads((base/'__experimental__/studio'/(row['id']+'.json')).read_bytes())
        assert not p['context'] and set(p['modes'])=={'pair'}
        assert all(v is None for a in p['modes']['pair']['contributions'][3:] for r in a for v in r)
    g=json.loads((base/'local/geo.json').read_bytes());assert not g['districts'] and not g['aois']
