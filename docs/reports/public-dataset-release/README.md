# MineChange-India v1.0 — preparation and publication record

Prepared 2026-11-29; subsequently published by the authors on Zenodo. **Version DOI: https://doi.org/10.5281/zenodo.24655531**. See [published citation and verification](published.md). The sections below describe the historical preparation; the archive is unchanged. This is an isolated open-source subset of the verified private 82-patch V3.1 bundle, not the website's three-window demonstration. The private dataset, historical results and TEST seal are unchanged.

## Artifact and verification

- ZIP: `outputs/public_dataset/MineChange-India-v1.0/MineChange-India-v1.0.zip`
- Size: 20,406,381 bytes (19.46 MiB).
- SHA-256: `a36e3128fb356d76b4d5131e8d2546cab953dac0349991a4396722d2ae79e3b8`
- 82 non-overlapping 32 × 32 patches; 70 TRAIN in 17 groups, 12 VALIDATION in 3 groups. No TEST samples.
- EPSG:32646; original 30 m grid, affines and bounds. Original 5 km groups, 120 m interior guard, at least 240 m cross-split separation retained. These are spatial blocks, not independent mine identities.
- 33 predictor channels, 8 separate quality-count fields, 24 annotation-only slots (23 populated; missing burn flag remains explicit).
- Original 45 slots map to 33 predictors + 4 QA fields + 8 exclusions; four additional existing optical/SAR counts are preserved. All 37 eligible populated original slots survive.
- CRC, safe extraction, 515 SHA-256 file checksums, all 82 offline NPZ loads, TIFF/NPZ equality, CRS/affine/band order and spatial separation passed. 661 original private files rehashed unchanged.
- Full source manifest SHA-256: `ce8279c4cab99b9295b2cafa31eff298fea24abeee648eaa64982606403a3106`.

## Source eligibility and provenance

Source-specific official terms and attribution are retained in `rights_and_provenance_audit.json` and package `ATTRIBUTION.md`: modified Copernicus Sentinel, NASA/USGS SRTM, ESA WorldCover 2021 v200, CHIRPS v2, JRC GSW v1.4, Dynamic World and MODIS observation-count diagnostics. The public-demo audit's three-window allowlist remains unchanged; it does not cap this separately audited data package.

Original scene IDs are incomplete for 80 legacy patches. Their source collections, seasonal windows, cached producer lineage, grids and source hashes are established, but they are **not original-scene certified**. Exact source-scene re-extraction is therefore not fully reproducible. Two supplemental patches retain exact cached product/date/orbit metadata. Later query results are never substituted for original scene identities. These transparent scientific provenance limits do not nullify the identified open-source redistribution grants. The prior bundled-data release blockers are resolved only for this new isolated subset; historical certification gates remain unchanged.

Excluded entirely: both NGDR fields (lithology and lease presence), NRSC/Planet pixels and derivatives, CoRE/IndiaSATv4 products, Bhuvan numeric products, Maus-derived masks, reviewer identities/decisions, checkpoints, credentials, private order records and TEST data. Six entirely missing predictor fields are removed: fire history, roads, legacy geology, mining context and before/after burn flags. A separate all-missing annotation burn slot documents abstention support; it is not observed no-fire evidence.

The inherited weak-rule source functions and exact historical threshold configuration are supplied. The label functions use open Sentinel observations, later follow-up observations, Dynamic World and supplemental WorldCover; they do not depend on NGDR, NRSC, Planet, CoRE or IndiaSATv4. Weak masks were copied and compared byte-for-byte, not regenerated. No excluded-source derivatives are retained.

## Scientific interpretation

Primary seasons: [2023-11-01, 2024-04-01) and [2024-11-01, 2025-04-01). Follow-up [2025-11-01, 2026-04-01) is strictly annotation-only. This is retrospective weak supervision, not prospective early warning. Dynamic World is model-derived context, not reference truth. Coarse CHIRPS and other aligned context do not become independent 30 m observations. Rainfall is AFTER-minus-BEFORE seasonal total in mm.

| Split | Stable hypothesis | Persistent exposure | Agriculture context | Construction context | Other transient | Ignore |
|---|---:|---:|---:|---:|---:|---:|
| TRAIN | 20,777 | 84 | 1 | 0 | 588 | 50,230 |
| VALIDATION | 3,057 | 84 | 0 | 0 | 95 | 9,052 |

Zero independently verified mining labels. Class 2 has one cell; class 3 is unsupported. Stable is not verified mining-free. No mining attribution, illegality, calibrated probability or independent accuracy is established. Labels share inputs with features; agreement with them is not independent validation. Shared scenes/coarse products may correlate blocks.

## Release contents and use

README, DATASET_CARD, LICENSE, ATTRIBUTION, CITATION.cff, feature/annotation dictionaries, manifest, WGS84 footprints, source-qualified provenance, separate TRAIN/VAL JSONL, class/support statistics, checksums, original weak-rule code/config, offline NumPy loader and visualizer, and permitted paired RGB/weak-mask previews are in the ZIP. Dependencies reuse NumPy/Rasterio/Matplotlib; no network or model required.

```powershell
# From the extracted MineChange-India-v1.0 folder:
python examples/load_dataset.py . --verify
python examples/visualize.py . --output preview.png
```

The loader was executed successfully on all 82 extracted samples; the plot example executed and the representative panel was visually checked. Focused tests cover official split preservation, duplicates/overlap/grid rejection, metadata privacy, future-input separation, source dependencies, archive traversal and stale extraction, statistics and metadata.

## Deposit metadata and remaining actions

Title: **MineChange-India: A Multi-Sensor Weakly Annotated Dataset for Mining-Related Land Disturbance Research**. Version: **1.0**. Recommended license: **CC BY 4.0 for project curation/metadata/annotations where rights apply**, with all upstream notices and grants preserved; no blanket relicensing of public-domain or third-party material.

`ZENODO_DESCRIPTION.txt` and `zenodo-metadata.json` are ready-to-copy drafts. Hugging Face card/config loads metadata paths; use the provided NumPy loader for multiband arrays. Kaggle uses a shorter platform title and an explicit owner placeholder. Before any future deposit, the owner must approve upload, confirm the full creator list and replace the Kaggle account slug. No DOI, ORCID, permission or creator identity has been invented. Missing original IDs, unsupported classes and label circularity stay disclosed; this package is usable for weak-supervision research, not certified mining reference data.

No GEE, downloads, training, scientific experiment reruns or external publication occurred. Only safe scripts/tests and aggregate documentation are committed; all raster/NPZ/PNG/ZIP payloads remain ignored locally.
