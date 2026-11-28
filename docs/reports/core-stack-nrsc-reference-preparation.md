# CoRE Stack + NRSC acquisition and reference preparation

28 November 2026. **Context and review leads only; zero admitted mining labels.** All 82 original patches, feature arrays, weak labels, frozen spatial groups, weights, sensitivity results and models are unchanged. No fitting, scoring retuning, frozen TEST payload access or data publication.

## Actual acquisitions

| Source | Verified result | Meaning / limitation |
|---|---|---|
| Local catalogue-linked Mining_data_pan_india.geojson | 1,431 WGS84-default GeoJSON points, 498,699 bytes; all valid; 39 duplicate coordinates / 1,392 unique | 781 blank-clearance rows + 650 populated rows. The latter have 611 unique coordinates and 613 unique proposal names, **not a verified 628-site crosswalk**. Per-point dates and positional uncertainty absent. Catalogue credits Pande et al. (2020), but does not give an original-data license. |
| IndiaSAT v4 2023-24, 2024-25, 2025-26 | Three accessible IMAGE assets, predicted_label, nominal 10 m geographic grid; 83,968/83,968 supported cells per year over all 82 patches / 20 groups | Categorical outputs, not independent ground truth. Separate nearest-sampled 30 m sidecars preserve masks; no new spatial detail. |
| Stream order | 83,945/83,968 supported development cells; source grid 0.00027778 degrees | Context only, not a water-quality or flow-direction measurement. |
| Lithology | 79 intersecting source records clipped to authorized footprints; patch area coverage >=99.99998% | Compare existing 358 NGDR records / 83,968 mapped cells. Scale, date and positional accuracy absent; possibly shared underlying sources, not independent evidence. |
| Microwatershed v2 | Both catalogue code and hyperlink assets accessible; 57 clipped records each, identical UID sets | Geometry differs only at numerical precision: maximum matched-UID Hausdorff difference 2.56e-9 m, symmetric difference 1.38e-6 m2. These are numerical comparisons, **not positional accuracy**. Global alias equivalence remains unproved; both paths/properties retained. |
| Drainage | 400 intersecting features; **400 retrieved**, complete intersecting subset | Clipped development fragments cannot establish catchment-wide mine-to-river connectivity. Source ORDER/start_node/end_node fields retained privately; no unverified routing added. |
| Lineament | Accessible coarse geographic raster metadata | Legend/coding/date and exact rights unresolved; pixels not fetched or upsampled into evidence. |

GEE used **57 requests / 3,081,350 response-body bytes**, including authentication/metadata and raster responses, within one persistent 60-request / 100 MB budget. The original200-feature drainage receipt remains intact; a source-metadata-verified bounded continuation retrieved the remaining200 with unique IDs. Twenty small group rasters supply 82 exact-grid sidecars plus validity masks. Rechecking completed acquisition used **zero additional requests**. Public catalogue workbook and a few pinned publisher code files were separate small metadata downloads; their sizes/hashes are retained. No nationwide archive or duplicate mining dataset download.

### Mining locations and provenance

Two source-tagged Meghalaya locators: Mawmluh Limestone Mine (91.714558594 E, 25.256268103 N; East Khasi Hills), and Kylleng-Pyndengsohiong Uranium Project (91.175702986 E, 25.292703418 N; source West Khasi Hills). **Zero mining points overlap the existing 82 patches.** Names describe clearance/project records, not proof of activity or excavation. Blank-state points cannot be assigned to a state from names alone. The IIT Delhi paper reports a filtered 628-mine clearance study, whereas this combined file has 1,431 points; author crosswalk and original record dates are needed to establish exact correspondence.

### LULC dates, legend and independence

The catalogue links resolve the three exact requested `projects/corestack-datasets/assets/datasets/lulc_v4/pan_india/lulc_v4_<year>_<year+1>` assets. Class codes: 0 background/ignore; 1 built-up; 2/3/4 seasonal water; 5 crops; 6 trees; 7 barren; 8/9 single cropping; 10 double; 11 triple/annual/perennial; 12 shrubs/scrubs; 13 orchard plantation. Catalogue example code provides the legend; all acquired integer values passed range checks.

Pinned publisher commit `a0dffaae26fb86c195eac62b7b7ebaa2fe3b8aa7` uses **July 1-June 30** filenames and supports next-year temporal correction. The exact GEE assets lack annual dates/scene IDs/correction-lineage properties. Thus annual maps are not the frozen November-March seasonal estimand and cannot be certified as prospective pair-only features. **All new context stays outside scoring; 2025-26 is retrospective only.** V4 catalogue license cells are blank; do not transfer V3's CC BY 4.0 automatically.

`context-v2/landcover_comparison.csv` compares crops/built/barren/water against actual cached Dynamic World probability summaries and WorldCover 2021 categories with explicit supports. `vegetation_comparison.csv` compares tree/shrub/orchard context with dated WorldCover vegetation. A matching DW vegetation channel is unavailable and remains missing. Unequal dates, taxonomies and probability-versus-class definitions prevent accuracy interpretation.

### Historical reference collections

All seven queried collections had **zero intersections** with the authorized development footprints:

| Collection | Published annotation context | Catalogue rights |
|---|---|---|
| IndiaSat | 2019; greenery/water/built/barren | CC BY 4.0 |
| FarmForest | 2019 Google Earth Pro manual crop/tree polygons | CC BY 4.0 |
| GTSeasonal water | 2022 field visits, geotagged photos, interpreted polygons | CC BY 4.0 |
| Cropping frequency | 2021-22 Raichur QField; 88 validated records claimed | WELL Labs original terms unresolved |
| Plantation | 2021 TIST + Google Earth; 149 validated polygons claimed | TIST original terms unresolved |
| Karnataka Crop Survey | 2021-22 OGD cleaned/deduplicated observations | Original OGD terms need verification |
| DICRA TN | March 8-26, 2023; publisher explicitly says unvalidated | ICRISAT original terms unresolved |

These are historical land-use references, never automatic 2023-25 mining-change labels. No irrelevant nationwide reference payload was retrieved.

## New NRSC evidence

Original `RA330DEC2024041844011100054PSANSTUCSRHTDF.zip` unchanged; ZIP-member CRC and SHA-256 verified. Archive SHA-256 `9886b724c1b5d4d9433ac25daa90df50a2d70be13955a74aba2e56e1bafcac73`. Product ID 253996251: Resourcesat-2A / LISS-III, acquired **30 December 2024**, atmospherically corrected geophysical product. Green/red/NIR/SWIR bands 2/3/4/5, scale0.0001, valid range0-10000; EPSG:32646, 24 m output / 23.5 m native; undeclared NoData additionally screened for all-band-zero padding. No blue, true RGB or unsupported BSI fabricated.

All **70 TRAIN + 12 VAL** patches have **100% valid signal**. A separate 300 m reference-only window around Mawmluh has625/625valid native signal cells (100%); the Kylleng-Pyndengsohiong window is outside delivered raster bounds and remains unmeasured. Neither external site was added to TRAIN/VAL or given a label. Protected TEST sites were not sampled. This is NOT measured clear-ground coverage: CloudPercent is NA, provider cloud/haze/shadow masks absent, quality code Q uninterpreted. Bright/dark diagnostics are proxies only. Across/along accuracy fields 0.0 are not measured error. No qualified independent stable-landmark control set was supplied; absolute accuracy/offset uncertainty remain undefined, no correction applied.

Three owner-private native-grid FCC + NDVI panels compare 17 January 2024 with 30 December 2024, alongside the preserved 11 January 2025 evidence. Earlier 17 March/12 November 2024 LISS-IV assessments remain unchanged (coverage/obscuration limitations retained). New December imagery adds an actual AFTER-season date with complete valid signal, **not certified better clarity or registration**. Visible vegetation/exposed-tone differences require independent interpretation; illumination, seasonality, mixed pixels and geometric uncertainty remain alternatives. No mining or stable labels generated. Exact-product reviewer-sharing/redistribution rights remain unresolved under the Bhoonidhi EULA; do not send these panels externally yet.

## Existing sources reused, not downloaded again

- Maus v2 GeoPackage exists (24,657,920 bytes, 44,929 global features by container metadata); existing authenticated Indian count1,204, CC BY-SA4.0, historical2019 context. Only original TRAIN development locator metadata reused; no TEST geometry/labels opened.
- Tropical reference GeoPackages both present (200 points / 200 hand-validated polygons by container counts). Previous verified audit:14 India-coded points and18 Indian 2019 polygons, no admitted target-window change references. ODbL/DbCL and imagery rights remain separate. Annual predictions excluded.
- MineNetCD remains a separate RGB benchmark; no payload, prediction, TEST evaluation or training reopened.
- Existing NGDR 16 leases/358 lithology records and 30 human reviews retained. Agreement on visible disturbance is not mining attribution; admitted positives/negatives remain0/0.
- Planet raw imagery was not opened or included. Existing access restrictions remain. Meghalaya government UAV access is pending; no survey observations substituted.

## Final private handoff and manual actions

Root: `outputs/phase25/datasets/core-nrsc-reference-v1/`.

- `context-v2/`:82 georeferenced four-band sidecars, validity TIFFs, class/comparison CSVs and `readonly_layers.json` for optional read-only loading. **No default Studio/scoring change.**
- `nrsc/`: archive/metadata receipts, coverageCSV, native crops and `review_01..03/blinded_pair.png` with per-date georeferencing. Owner-private; not reviewer-sharing approved.
- **`review-v3/`**: `reference_candidates.csv`, `.geojson`, `.kml`, `reference_review_template.xlsx`, `manual_review_instructions.md`. Twenty-three leads:9 overlap existing TRAIN,10 external unassigned clearance locators,4 historical Maus TRAIN locators. Coordinator-only hypotheses:15 mining-context,3 agriculture,1 built-up/construction,3 stable-land,1 uncertain. These are selection contexts, not verified reference classes. Give reviewers separate EMPTY copies; identities, imagery dates, interpretations and verdicts are blank.
- `plan.json`, catalogue/source registries, hash inventory, dataset card and traffic receipts preserve exact sources and missingness. Earlier private draft `context/`, `review/`, `review-v2/` retained but superseded: QA corrected a positional lease-band lookup, NoData handling and district metadata before final delivery.

**Next actions:** (1) Open final KML in Google Earth Pro; two independent reviewers find actual within-window captures, record independent imagery provenance/rights, conservative interiors, positional suitability and alternative causes. Return separate forms; do not share scores or coordinator contexts. (2) Ask CoRE Stack for the original628 crosswalk, V4 licensing and temporal-correction lineage. (3) Request NRSC exact-product external-review permissions and independent geometric/quality evidence; follow up pending UAV access. No additional bulk download is implied.

## Verification

52 focused Python tests;16 frontend tests passed. All82 original source/weak-label hashes, original scoring/evaluation hashes and frozen geometry guards rechecked. Existing production portal smoke:82 patches, authorized200, unauthorized403, root200, operational alerts0; owned server stopped. Workbook rendered and both reviewer sheets verified blank. Completed GEE cache reuse made zero requests. Source-only publication/privacy audit required before commit; all third-party geodata, ZIPs, rasters, restricted panels and workbook stay private.

Code entry points: `python -B -m scripts.core_reference {prepare,nrsc,integrate,review} --root <private-version-directory>` and `python -B -m scripts.core_reference_acquire --root <same-directory>`. Prepare requires the cached public catalogue workbook and original source files. Existing environment reused; no dependency installation. Acquisition refuses changed source hashes or protected geometries, uses the persistent cap and lock, and reuses verified completed rasters without network. New versions must use new directories, not overwrite frozen products.

Sources: [CoRE Stack catalogue](https://docs.google.com/spreadsheets/d/1xS5d7vgyjyoqqnmmajKDZBx9qS6GqyAdSbNDR62ot2Y/edit?gid=0), [official LULC methodology](https://core-stack.org/lulc/), [pinned V4 runner](https://github.com/core-stack-org/core-stack-backend/blob/a0dffaae26fb86c195eac62b7b7ebaa2fe3b8aa7/computing/lulc/v4/temporal_correction/runner.py), [IIT Delhi paper](https://www.cse.iitd.ac.in/~aseth/mining-characterization.pdf), [Bhoonidhi EULA entry](https://bhoonidhi.nrsc.gov.in/bhoonidhi/registration.html), [NRSC licensing](https://www.nrsc.gov.in/nrscnew/pnp_order_license.php), [existing reference admission](../reference/REAL_REFERENCE_PROTOCOL.md).
