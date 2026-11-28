# Known-mine external investigation cohort

## Frozen design and safeguards

Twenty label-blind contexts were frozen before inference:10 mining,4 agriculture,3 built and3 potentially stable hypotheses. Mawmluh plus nine historical Maus TRAIN complexes span10 source-state labels. Contexts are not reference labels. Source identifiers and39 duplicate coordinate aliases remain preserved (1,431 CoRE records/1,392 unique coordinates). The496 within1km historical polygon associations indicate proximity, not established identity. No selected tropical-reference bounding-index match exists.

All AOIs are64x64 cells at30m (1.92km squares), at least20km edge-separated. Original development blocks, prior application/SSL windows and protected TEST metadata buffers were excluded. Historical Maus TRAIN sources were reused; this is not an untouched test of historical static models. No TEST pixels or labels were read. Original82 dataset, scoring configuration and frozen source split were hash-verified; old models, reviewer packages and results remain intact. Stable backup gate passed.

Plan SHA256:11f640fb723ff3b4988276f1db4c55f637a5aab756cf4e0f87b0bd0e0a6e2b5f.

## Acquisition and actual dataset

One persistent80-request/100MB cap:55 counted requests and17,788,994 response-body bytes, including authentication/metadata and bounded context queries. Smoke passed before remaining rasters. Twenty63-band observation rasters acquired;19 eligible windows retained (77,824 grid cells). One stable hypothesis failed common/SAR support at18.75%; no substitution. Eligible common coverage88.501%-100%. The rejected site's GAUL2015 India administrative match is missing; this is unresolved boundary metadata, not proof of being outside India. Other administrative names are dated2015 and may differ from current states/UTs.

Private dataset: `outputs/phase25/datasets/known-mine-external-v1/` (74,828,354 bytes including manifests and review products at final inventory). Includes source-scene IDs/dates/orbits, raster hashes, affine/CRS, band definitions, finite masks, source-specific coarseness, provenance,114 method rows and304 inventoried files. Final inventory hash is recorded privately; later integrity verification rejects alterations. Finite support does not establish cloud-free ground truth. Legacy/current queried scene metadata are not raw-product provenance certification.

CHIRPS, MODIS and annual context retain coarse native resolution; alignment does not create30m evidence. Roads remain missing. Annual IndiaSAT is separate context with unresolved correction lineage; follow-up is retrospective only. Pair scoring excludes future information. No labels were generated.

## Frozen results

Threshold60, minimum4 connected cells, unchanged original weights/scales; no fitting or recalibration. [Aggregate results](known-mine-external-results.csv): pair equal196.20ha/173clusters, physical235.89ha/201, adaptive233.46ha/198. Retrospective equal121.86ha/119, physical189.27ha/165, adaptive188.64ha/171. Runtime6.372s. Component contributions, competing explanations and uncertainty remain in the private per-site CSV. Candidate area is not verified mining expansion.

Compatible frozen8D SSL replay took3.028s, unchanged normalization/checkpoint and cutoff0.8932516574859619. Checkpoint SHA256:2c5e93513f662496255fbb7af9fb5517d0475deaa99c1ce9bb503de2d3d3c825. On75,226 identical supported cells, SSL1443 candidate cells/129.87ha versus adaptive2555/229.95ha. Original SSL slope restriction applies only to that matched comparison, not the main scoring. Cross-method ranking/Jaccard is agreement, not accuracy or scene-replica repeatability. No new independent replicas exist.

## Independent review and release

Twenty neutral AOIs have blinded CSV/GeoJSON/KML and blank two-reviewer XLSX/instructions under `review/`. Coordinator contexts and predictions stay separate. All reference validation PENDING: zero admitted labels; precision/recall/F1/IoU undefined. Require dated independent pairs, rights, positional evidence, conservative change polygons, alternative-cause assessment and adjudication. Historical footprints/exterior pixels are not positive/negative change masks.

Mawmluh owner-only NRSC17Jan2024/30Dec2024 native24m context has6400/6400 valid signal cells per date; clear-ground and registration unknown. External sharing BLOCKED pending exact-product rights. No Planet imagery added. Existing23-lead review package preserved.

[Original release readiness](known-mine-release-readiness.json): no public dataset upload. Copernicus-only subsets require attribution and completed provenance; bundled NGDR/CoRE/IndiaSAT and NRSC/Planet/private review products remain restricted or unresolved. Author code license and source-specific redistribution review remain gates.

## Application and verification

Existing Investigation Studio dataset selector preserves original82 and independently exposes19 eligible external sites; one rejected site shown. Before/after,14 layer controls, three weighting presets, both timings and CSV/GeoJSON exports reused. Corrupt/missing external assets fail closed without replacing historical views. UNKNOWN/REVIEW_REQUIRED and zero operational alerts throughout.

Focused Python37passed; frontend16passed; TypeScript/production build passed. Actual loopback browser114 site/mode/preset interactions and19 exports matched server scoring; original82 restored; Brahmani16 matched pairs preserved. Desktop and480px layout checked; responsive table/file-input overflow fixed. No console errors. Private screenshots: `outputs/phase25/qa/known-mine-external-v1/external-desktop.png` and `external-narrow.png`. Blank review fields and frozen plan/config/source identities checked offline. Final staged publication audit passed:610 files/4,567,482 bytes; manual source-rights review remains required.

Reproduce from project root using the existing environment:

```powershell
python -B -m scripts.external_cohort_acquire acquire
# Existing complete cache verifies without HTTP; do not regenerate frozen selection.
npm --prefix frontend run build
python -B -m scripts.phase8_planet_portal --without-planet --port 5188
# Open http://127.0.0.1:5188/#explorer-studio and select Known-Mine External Cohort.
```

Next action: independent blinded historical review and product-rights clarification; no training, label promotion, TEST access or public release authorized.
