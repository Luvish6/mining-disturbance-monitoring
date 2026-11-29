"""Release documents generated from actual package statistics; no publishing actions."""
import json,re
from pathlib import Path

def write_docs(root,title,stats,m,rights):
 def text(name,value):
  p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(re.sub(r'(?m)^-(?=[^\s-])', '- ', value) if p.suffix=='.md' else value,encoding='utf-8')
 def dump(name,value):text(name,json.dumps(value,indent=2,allow_nan=False)+'\n')
 description=(f'{title}. Version 1.0 contains {stats["patches"]} non-overlapping georeferenced 32 × 32 pixel patches on a 30 m grid in Meghalaya, India: 70 TRAIN and 12 VALIDATION patches in frozen 5 km spatial groups. '
 'It provides 33 predictor channels from paired Sentinel-1/Sentinel-2 observations and open terrain, land-cover, rainfall and surface-water context, eight separate quality-count fields, explicit validity masks, and unchanged algorithm-generated weak annotations. '
 'Primary observation windows are 1 November 2023–31 March 2024 and 1 November 2024–31 March 2025 (half-open end dates 1 April). Later 1 November 2025–31 March 2026 observations and auxiliary label-generation inputs are strictly annotation-only. '
 'Labels describe potentially stable conditions, persistent unattributed exposure, agriculture-context variability, construction-context transition, other transient disturbance and uncertain/ignore. They are NOT verified mining ground truth, evidence of illegality or independently validated model accuracy. '
 'Class 2 has one cell; class 3 has no support. Missing context is not absence of the phenomenon. Georeferencing is EPSG:32646; aligned coarse products do not become independent 30 m measurements. '
 'Original constituent scene IDs are incomplete for 80 legacy patches; collection/window/producer lineage and source hashes are retained, and newer query IDs are not substituted for originals. Two supplemental patches retain exact cached acquisition metadata. '
 'NGDR fields, NRSC/Planet imagery and derivatives, unauthorized context, private reviews, checkpoints and sealed TEST data are excluded. This is a curated open-source subset, not the full private 45-slot bundle. '
 'CC BY 4.0 applies to project curation/annotations to the extent copyright applies; upstream Copernicus, ESA WorldCover, Dynamic World, NASA/USGS, CHIRPS and JRC notices remain applicable. No DOI or platform upload has been performed.')
 dump('zenodo-metadata.json',dict(title=title,upload_type='dataset',description=description,creators=[dict(name='Ramchandani, Luvish')],version='1.0',publication_date='2026-11-29',access_right='open',license='cc-by-4.0',keywords=['remote sensing','Sentinel-1','Sentinel-2','weak supervision','land disturbance','India','geospatial dataset','mining research']))
 text('ZENODO_DESCRIPTION.txt',description+'\n')
 dump('dataset-metadata.json',dict(title='MineChange-India: Weak Land Disturbance',id='REPLACE_WITH_KAGGLE_OWNER/minechange-india',subtitle='82 georeferenced weakly annotated Sentinel/context patches; not verified mining labels',description=description,licenses=[dict(name='CC-BY-4.0')],isPrivate=True,keywords=['remote sensing','weak supervision','sentinel','geospatial']))
 dump('huggingface-metadata.json',dict(license='cc-by-4.0',task_categories=['image-segmentation'],language=['en'],pretty_name=title,tags=['geospatial','multispectral','weak-supervision','sentinel-1','sentinel-2'],configs=[dict(config_name='default',data_files=[dict(split='train',path='splits/train.jsonl'),dict(split='validation',path='splits/validation.jsonl')])]))
 text('CITATION.cff',f'''cff-version: 1.2.0
message: "Please cite this dataset and the upstream sources listed in ATTRIBUTION.md."
type: dataset
title: "{title}"
version: "1.0"
date-released: "2026-11-29"
authors:
  - family-names: Ramchandani
    given-names: Luvish
license: CC-BY-4.0
repository-code: "https://github.com/Luvish6/mining-disturbance-monitoring"
# No DOI or ORCID has been invented. Creator name follows the existing public Git author record.
''')
 text('LICENSE','''SPDX-License-Identifier: CC-BY-4.0
Creative Commons Attribution 4.0 International
https://creativecommons.org/licenses/by/4.0/
Legal code: https://creativecommons.org/licenses/by/4.0/legalcode.en

The project-authored curation, metadata and algorithmic annotations in this release are licensed under CC BY 4.0 to the extent copyright or database rights apply. You may share and adapt them, including commercially, subject to attribution, a license link and indication of changes. There is no warranty. This notice incorporates the linked legal code by reference; it is not a replacement for the legal code.

This license does not relicense third-party material or impose new restrictions on public-domain data. Upstream grants and required notices remain in ATTRIBUTION.md and rights_and_provenance_audit.json. Copernicus Sentinel/JRC use notices, ESA WorldCover/Dynamic World CC BY 4.0, NASA/USGS data policies and CHIRPS public-domain status are preserved. No restricted-source material is licensed by this document. No trademark, privacy, publicity, mineral right or regulatory permission is granted.

The title describes a research application, not verified mining ground truth or a guarantee of scientific fitness. No institutional endorsement is implied.
''')
 text('ATTRIBUTION.md','# Source attribution and redistribution scope\n\n'+''.join('## '+k+'\n\n'+v['attribution']+'\n\nTerms: '+v['license']+'. '+v['url']+'\n\nNative support: '+v['native']+'. Alignment does not improve native resolution.\n\n' for k,v in rights['sources'].items())+'The labels and derived features are modified/algorithmic products. No source institution endorses the classifications. WorldCover/Dynamic World are contextual predictions, not reference labels. Attribution to public Git author Luvish Ramchandani identifies curation, not a fabricated external reviewer.\n')
 classes='\n'.join('- '+k+': '+v for k,v in m['classes'].items())
 readme=f'''# {title}

**Version 1.0 — prepared locally, not uploaded. Weak annotations, NOT verified mining ground truth.**

## Contents and contracts

- 82 non-overlapping 32 × 32 patches at 30 m in EPSG:32646. 70 TRAIN / 12 VALIDATION; spatial groups and original assignments unchanged; TEST is not included.
- 33 predictor channels, eight separate quality fields and 24 annotation-only slots (one entirely missing burn flag is retained only to express abstention dependency). The original 45 slots map to 33 predictors, four moved quality fields and eight exclusions. Four additional existing SAR/optical count fields are preserved as QA.
-`patches/<patch_id>/sample.npz`: `features`(33,32,32), `validity` of identical shape, `weak_labels` uint8(32,32), `label_valid`, `quality_counts`(8,32,32), `quality_validity`, `affine`, `crs`. NaN means missing; never zero-fill silently. `label_valid` is only weak-label availability, not verified-reference validity.
-`features.tif`,`validity.tif`,`weak_labels.tif`: same grid; float missing=-9999, weak ignore=255, validity values 0/1 with nodata 255. NPZ feature values equal the retained original channels exactly.
-`annotation_inputs.npz`: separate retrospective/auxiliary inputs with `values`/`validity`, never predictors. Temporal persistence may be missing in supplemental inputs rather than recomputed.
-`manifest.json`,`splits/train.jsonl`,`splits/validation.jsonl`,`footprints.geojson`,`feature_dictionary.csv`,`annotation_dictionary.csv`,`statistics.json`,`provenance/`,`checksums.json`,`SHA256SUMS`.
-`examples/` contains offline loaders/plotting and preserved weak-rule source functions (thresholds in `weak_label_generation_config.json`); packaging does not execute label generation. `previews/` contains deterministic representative permitted RGB/weak-mask plots, not independent interpretations.

## Weak label taxonomy

{classes}

Class counts: `{json.dumps(stats['class_counts'],sort_keys=True)}`. Group counts: `{json.dumps(stats['groups_by_split'])}`. Class 2 has one cell and class 3 has zero cells; do not claim useful supervised coverage for those classes. Stable is not verified mining-free; persistent exposure is not mining attribution. Spatial groups are 5 km blocks with 120 m interior guards and at least 240 m cross-split separation, not independent mines. Supplementary TRAIN windows were context-directed, so sampling is not representative of India. Shared satellite scenes and coarse context can remain correlated between groups.

## Dates, units and leakage

BEFORE=[2023-11-01,2024-04-01); AFTER=[2024-11-01,2025-04-01). FOLLOW=[2025-11-01,2026-04-01) informs retrospective labels only. Never report these labels as prospective early-warning accuracy. Fit any future preprocessing using TRAIN only; the release supplies unnormalized source units and does not fit new normalization.

VV/VH are dB; optical B2/B3/B4 are inherited surface reflectance; index deltas are after-minus-before. NDVI/BSI/NDWI were computed upstream from genuine multispectral observations. Their raw NIR/SWIR channels are not present and cannot be reconstructed from RGB. `rainfall` is AFTER-minus-BEFORE seasonal CHIRPS totals in mm, not a station reading or a causal correction. Surface water is historical occurrence, not current water quality. Observation counts are per-pixel source support, not necessarily independent acquisition days. MODIS burn flags are unavailable; zero usable count is not no fire.

## Provenance qualification and rights

All 82 patches have checked grid/hash/producer lineage and identifiable open source families. 80 legacy patches lack certified original item IDs; two supplements retain exact cached source metadata. Original IDs are left null, never replaced by later queries. Consequently exact source-scene re-extraction is not fully reproducible; byte-identical use of the provided files is supported. This limitation is not a fabricated permission or independent-reference certification. The source legal notices permit redistribution with attribution and do not require that missing original scene identifiers be invented. Previous private-release gates are resolved only for this newly isolated open subset, not for the bundled private dataset.

Excluded: NGDR lithology/leases, all-missing roads/legacy geological/mining context, unsupported fire values, NRSC/Planet pixels or derivatives, CoRE/IndiaSAT v4 products, Maus-derived masks, private reviewer records, checkpoints, raw orders/credentials and sealed TEST. Weak-rule inputs do not depend on those excluded sources. WorldCover/Dynamic World are separately attributed open products, not IndiaSAT v4. See the explicit rights/dependency audit; no blanket license was inferred for excluded material.

## Use

`python examples/load_dataset.py . --verify` verifies every archive member listed in checksums and loads all 82 arrays without pickle. `python examples/visualize.py . --output my-preview.png` renders one permitted pair/mask. Dependencies: NumPy; Rasterio for GeoTIFF use; Matplotlib for plots. No GEE login, checkpoint, model or network call is needed. A Hugging Face JSON configuration loads metadata/path rows, not automatic multiband image tensors; use the NumPy loader for arrays.

## Deposit metadata

`zenodo-metadata.json`and`ZENODO_DESCRIPTION.txt` are ready-to-copy drafts for an open dataset deposit. `CITATION.cff` uses the existing public Git author name; confirm the final creator list before deposit. No DOI is claimed. `huggingface-metadata.json`and the YAML card support Hub metadata. `dataset-metadata.json` is a Kaggle template: replace `REPLACE_WITH_KAGGLE_OWNER` with the actual account; no account identity is invented. No upload/publish command is run or included in the examples.

License: CC BY 4.0 for project curation/annotations where rights exist; upstream notices remain. Preserve ATTRIBUTION.md. No verified mining accuracy, illegality, acidity, NTU or mining-river causality is established.
'''
 yaml='''---
license: cc-by-4.0
language:
- en
task_categories:
- image-segmentation
tags:
- geospatial
- weak-supervision
- sentinel-1
- sentinel-2
configs:
- config_name: default
  data_files:
  - split: train
    path: splits/train.jsonl
  - split: validation
    path: splits/validation.jsonl
---
'''
 text('README.md',yaml+readme);text('DATASET_CARD.md',readme)
 text('examples/load_dataset.py','''"""Offline loader. No pickle, credentials, downloads or training."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np

def inside(root,name):
 p=(root/name).resolve()
 if not p.is_relative_to(root.resolve()):raise ValueError('Unsafe data path')
 return p

def load(root,split=None,verify=False):
 root=Path(root)
 if verify:
  for name,expected in json.loads((root/'checksums.json').read_bytes()).items():
   if hashlib.sha256(inside(root,name).read_bytes()).hexdigest()!=expected:raise ValueError('Checksum failure')
 m=json.loads((root/'manifest.json').read_bytes())
 for row in m['patches']:
  if split and row['split']!=split:continue
  with np.load(inside(root,row['sample']),allow_pickle=False) as z:sample={k:z[k].copy() for k in z.files}
  if not np.array_equal(np.isfinite(sample['features']),sample['validity']):raise ValueError('Validity mismatch')
  yield row,sample

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('root');p.add_argument('--verify',action='store_true');p.add_argument('--split',choices=['train','validation']);a=p.parse_args();print('Loaded',sum(1 for _ in load(a.root,a.split,a.verify)),'patches; labels remain unverified hypotheses')
''')
 text('examples/visualize.py','''"""Display existing reflectance and weak masks only; no inference."""
import argparse,json
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from load_dataset import load
p=argparse.ArgumentParser();p.add_argument('root');p.add_argument('--output',required=True);a=p.parse_args()
root=Path(a.root);m=json.loads((root/'manifest.json').read_bytes());row,s=next(load(root));fig,axs=plt.subplots(1,3,figsize=(9,3))
for i,season in enumerate(['before','after']):
 rgb=np.stack([s['features'][m['predictor_bands'].index(season+'_'+b)] for b in ['B4','B3','B2']],-1);axs[i].imshow(np.clip(np.nan_to_num(rgb)/.3,0,1));axs[i].set_title(season+' RGB / 0.3 stretch')
y=s['weak_labels'].copy();y[y==255]=5;axs[2].imshow(y,vmin=0,vmax=5,interpolation='nearest');axs[2].set_title('WEAK hypotheses; 5=ignore')
for ax in axs:ax.set_axis_off()
fig.suptitle(row['patch_id']+' / not verified mining truth',fontsize=9);fig.tight_layout();fig.savefig(a.output,dpi=150)
''')
 dump('metadata.json',dict(title=title,version='1.0',license='CC-BY-4.0 compilation with upstream notices',prepared_not_published=True,source_manifest_sha256=m['source_manifest_sha256'],classes=m['classes'],windows={'before':['2023-11-01','2024-04-01'],'after':['2024-11-01','2025-04-01'],'follow':['2025-11-01','2026-04-01']},statistics=stats))
