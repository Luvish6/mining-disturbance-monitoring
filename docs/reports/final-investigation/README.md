# Final research and application consolidation

## Problem and defensible scope

The original objective was early detection of illegal artisanal mining and downstream river degradation. Available evidence supports a narrower result: **potential land-disturbance screening, historical lease-context investigation, modelled downstream exposure and quality-gated optical river comparisons**. Neither mining type/legality nor degradation/causation is established. Indian supervised validation remains NO-GO, candidates UNKNOWN/REVIEW_REQUIRED, operational alerts zero.

No new training, GEE requests, downloads or discrimination tuning. Reused the completed5,472external settings at41d4dc2; preserved the original82, all20external sites (19eligible), models, prior results and TEST. No optional TRAIN-only discrimination revision was necessary for completion.

## Automated validation closure

[Final automated external-reference evaluation](../automated-external-validation/README.md) supersedes student-review next steps. Student-led annotation is not required. Published independent labels were screened automatically; none matches the frozen mining-change evaluation gates. Accuracy/confusion matrix remain undefined. Existing human reviews and73blank rows are optional historical documentation,not reference truth. No new reviewer tasks or development phases are proposed. Historical footprint co-location and NRSC qualification are explicitly separate from accuracy.

## Method and equations

Seasons:[2023-11-01,2024-04-01),[2024-11-01,2025-04-01);2025-26follow-up is retrospective only. Source-registered CRS/affines, valid masks and observation counts remain attached. Define clip(x)=min(1,max(0,x)), delta=after-before:

- Vegetation v=clip((-deltaNDVI-0.05)/(0.30-0.05)).
- Soil b=clip((deltaBSI-0.02)/(0.10-0.02)).
- SAR s=clip(max(abs(deltaVV),abs(deltaVH))/1.8411405086517334), in dB. Absolute SAR change is nonspecific to mining/moisture/crops.
- Retrospective persistence p=min(clip((beforeNDVI-followNDVI)/0.30),clip((followBSI-beforeBSI)/0.10)); unavailable in pair mode.
- Terrain provides neutral0.5 where known, not a flat-slope mining assumption. Mapped coal/limestone context0.6, other lithology0.25; neither is mining attribution. Lease overlap has zero scoring weight.
- Environment averages available non-water/non-fire and neutral rainfall-context support; coarse rainfall is not a calibrated causal correction.

For family evidence u_j, availability a_j and normalized weights w_j:coverage C=sum(a_j*w_j);score S=100*sum(a_j*w_j*u_j)/C. Reject unknown core support or C<0.60. Require v>=0.25,b>=0.25,at least2valid optical/SAR observations each season and non-water NDWI<0. The v/b prerequisites correspond to deltaNDVI<=-0.1125 and deltaBSI>=0.04 with the frozen scales. Keep S>=threshold, S-max(competing evidence)>=10, and4-neighbour components>=4cells (0.36ha at30m). Score distributions and thresholds are not calibrated mining probabilities.

Physical weights (vegetation,soil,SAR,persistence,terrain,geology,environment):0.25,0.25,0.20,0.15,0.025,0.05,0.075. Equal weights are1/7; available-weight normalization applies. Adaptive weights use TRAIN-only availability and pairwise absolute-correlation redundancy:physical_weight*coverage/(1+mean_abs_correlation), then normalize. Pair weights:0.276536,0.275420,0.249779,0,0.033940,0.062905,0.101419. No new fitting or external-cohort threshold selection. Exact configurations remain in hashed original config.json.

Competing agriculture uses seasonal-median Dynamic World crop probability times scaled absolute NDVI change; WorldCover crop fallback applies only if DW is missing. Construction uses positive built-probability change; terrain/fire provide alternative hypotheses. These incomplete heuristics are not reference truth.

```mermaid
flowchart LR
 A[Registered Sentinel seasons and masks] --> B[Layer evidence and competing explanations]
 B --> C[Equal / physical / frozen adaptive score]
 C --> D[UNKNOWN candidate polygons]
 D --> E[Historical lease context: not legality]
 D --> F[Cached D8 and reach topology: modelled exposure]
 F --> G[Station water-support gates]
 G --> H[NDTI and rainfall if supported]
 D --> I[Blinded independent evidence and adjudication]
 I --> J[Validation pending: accuracy undefined]
```

Standalone architecture SVG and research figures are private under `outputs/phase25/experiments/final-investigation-v1/completion/figures/`. No restricted imagery is included in Git.

## Completed comparisons and honest negative findings

[External discrimination tables/figures](../external-context-evaluation/README.md) remain authoritative: agriculture145.53ha/9.94%valid versus mining-context72.63ha/2.01%, adaptive60. Maharashtra53.46ha at60,30.87at70,14.40at80; SAR-zero49.05ha.88.22%candidate NDVI recovery but retrospective42.66ha remains. Finite modest DW crop probabilities bypass the stronger missing-DW cropland fallback; persistence is additive rather than a recovery veto. No thresholds changed. Contexts are not confirmed current mining/non-mining labels, so no false-positive rate or accuracy follows.

Frozen SSL gives fewer agricultural-context candidates (45.09vs145.53ha on matched support), without independent evidence of higher specificity. Original Phase15C remains the primary screening baseline and SSL an ablation. [Saved MineMind comparisons](../minemind-comparison.csv), [negative learning findings](../final-model-experiment-consolidation.md), [original82sensitivity](../investigation-evaluation/README.md) and [RGB benchmark test](../phase17g-rf-heldout-results.md) remain separate outcomes. RGB benchmark F1 is not Indian Sentinel accuracy; weak-label agreement is not independent validation. No claims of statistically significant model superiority.

## Reference preparation

One private consolidated blinded package: `outputs/phase25/experiments/final-investigation-v1/completion/blinded-review/`.73neutral locations:23previous candidate windows+20external sites+30existingreview locations. These are review rows, not73independent mines. All existing identifiers preserved; exact-geometry aliases recorded; no predictions, scores, sampling classes or prior reviewer responses included. Original30supplemental300msearch windows are explicitly not original-chip extents or reference labels. Blank A/B CSVs, KML, GeoJSON and instructions allow mining/agriculture/construction/stable/other/uncertain interpretation, exact dates/source IDs/rights/position/quality/confidence and adjudication. No polygons or decisions auto-admitted.

Existing30Sentinel-only chips and original ZIP integrity verified; their scene metadata and source hashes are referenced privately in completion/existing-sentinel-review-evidence.json. They share model-input sources and are not automatically independent ground truth. External source IDs/date inventories are retained in completion/external-observation-inventory.json. Raw Planet/NRSC evidence remains excluded from external sharing pending exact rights; no new independent imagery was acquired.

Completed original reviews:30matched,29complete,10YES/YES,4NO/NO,1UNCERTAIN/UNCERTAIN,14disagreements,1missing; Cohen kappa0.2564. Five consensus-disturbance items remain inspection leads. Reviewer identities/independence, dated independent polygons, positional suitability and adjudication remain unresolved. **Admitted mining positives0; admitted negatives0; precision/recall/F1/IoU undefined.** Dashboard Evidence status corrected to these aggregates rather than stale return-directory counts.

## Historical lease investigation

394archived fragments:196development237.69ha and198external233.46ha. Exact source-grid masks/areas preserved; touching fragments across patch boundaries are not merged into unique mining events. Three development fragments intersect historical NGDR lease boundaries.391fragments have UNKNOWN lease coverage. No fully inside or confirmed outside cases in this sample. Source geometries cover mapped East Jaintia major leases, not a complete current national register; dates, positional uncertainty and legal validity remain unverified. Thus absence from a polygon cannot imply unlicensed mining. Four classification states implemented, with OUTSIDE permitted only if explicit complete coverage is supplied. [Summary](lease-screening-summary.csv). All outputs are investigation candidates, not legality decisions.

## Meghalaya mining-like disturbance and river exposure

Reused the completed90m HydroSHEDS D8 and FFR topology; no new hydrography acquisition. Current weighted candidates routed from an interior representative point to a reach within90m, rejecting ambiguous snaps, sinks, missing topology and protected-geometry intersections. Follow NDOID chains; infer polyline orientation from endpoint connectivity; require defensible direction before reporting a station. Distances sum actual geographic D8-step lengths, snap gap, oriented reach segments and small endpoint gaps, not straight-line proximity or steps*90m. Cached57microwatersheds intersect193/394candidate fragments; these clipped polygons provide catchment context, not complete basin delineation or proof of outlet connectivity.

|Reach|Modelled upstream fragments|Assigned area ha|Hydrological distance range km|
|---|---:|---:|---:|
|Khaddum|9|23.22|2.99-8.74|
|Sunapur|89|103.50|7.29-33.62|
|Mihmyntdu|23|17.55|7.84-10.87|
|Leshka|26|20.07|17.28-44.40|

115unique development fragments/123.57ha reach at least one monitored station;1ambiguous snap and80other unproven station paths remain UNKNOWN. Counts/areas are cumulative along each river; do not sum rows. Whole-fragment area assignment from one representative point is a modelled exposure approximation, not pixelwise runoff. 90m terrain/network precision cannot resolve culverts, artificial drains, karst or present outfalls. This new weighted-candidate cohort is different from historical174clusters; older routes/results are preserved, not replaced. [Current table](current-reach-exposure.csv).

All four Meghalaya stations still lack qualifying paired interior-water support. Leshka12common cells<25 remains insufficient and potentially regulated. No reliable station NDTI series, disturbance-to-NDTI association, mining causality or degradation statistic can be produced by relaxing masks. Existing modelled routing is exposure geometry, not independently surveyed connectivity.

## Separate Brahmani optical result

Existing frozen SW3/2416comparison:16matched pairs/five months,93/75connected common10m cells, beforecontrast+0.064432,after-0.016191,change-0.080623dimensionless NDTI. Reused cloud/shadow/water/interior gates and exact receipt/mask hashes. Prior7-day station-cell rainfall contextualizes each shared date. An additive descriptive OLS contrast~season+standardized mean7-day station-cell rainfall uses32observations; common rainfall range includes15before/16after, full-rank design. Season coefficient-0.072956. This is a transparent covariate-conditioned descriptive contrast, **not causal rainfall adjustment**: discharge,catchment rainfall,dam operations,serial dependence and other sources unresolved. No p-value, independent CI, causal effect or mining association claimed. Per-date ranges remain in the frozen comparison.

Brahmani observations are not attached to Meghalaya candidates. Meghalaya temporal disturbance-water association is undefined because water gates fail; Brahmani mine-to-outfall identity remains unverified. NDTI is not NTU,pH,acidity,metals or proof of pollution.

## Integrated portal and reproduction

Existing Studio retains original/external selectors,before/after maps,all evidence layers,adjustable weights/thresholds,SSL/historical links and candidate exports. Added archived candidate-to-lease-to-drainage panel:geographic polygons,D8traces,mappedreachchains,stationmarkers,clippedmicrowatershed/historicallease/Mausoverlays,station-specific river links and CSV/GeoJSON. Routing is explicitly fixed to pair-adaptive60/min4 and does not silently follow exploratory slider changes. Missing/corrupt source caches fail closed. Unknown links stay UNKNOWN. Original river charts and separate Brahmani matched-date/rainfall view preserved. Local service binds127.0.0.1; raw archives/checkpoints/reviewer forms are not served by the new route.

```powershell
npm --prefix frontend run build
python -B -m scripts.phase8_planet_portal --without-planet --port 5188
# http://127.0.0.1:5188/#explorer-studio
# Archived candidate selector -> station-specific River Intelligence
# http://127.0.0.1:5188/#rivers-brahmani
```

Existing private caches are required. No reinstall or liveGEE needed. `python -B -m scripts.final_investigation` builds a NEW immutable integration directory and refuses existing targets; `python -B -m scripts.final_research_deliverables` prepares its completion bundle. Completed runs should be verified/read rather than rerun. Integrity inventories and source hashes live in private integration/provenance.json and completion/receipt.json. Source code contains no downloads. No external dataset publication approved.

[Dataset card](dataset-card.md) and [release manifest](release-manifest.json) separate eligible Copernicus-only subsets from restricted NGDR/NRSC/Planet/uncertain IndiaSAT/Pande/private review materials. Legacy original scene identities,source-specific redistribution and author code license remain release gates. No Zenodo/HuggingFace upload.

## Evidence and citations

- [HydroSHEDS FFR official catalogue](https://developers.google.com/earth-engine/datasets/catalog/WWF_HydroSHEDS_v1_FreeFlowingRivers):NDOID downstream topology and coarse DEM-derived network. [Native D8 catalogue](https://developers.google.com/earth-engine/datasets/catalog/WWF_HydroSHEDS_03DIR). These do not supply surveyed mine outfalls.
- [Existing audited routing provenance](../phase23m-routing-provenance-audit.md), [river comparison](../downstream-river-consolidation.md), [independent admission protocol](../../reference/REAL_REFERENCE_PROTOCOL.md), [review evidence](../human-review-integration.md), [source/rights inventory](../core-stack-nrsc-reference-preparation.md), [Planet restrictions](../planet-licensing-audit.md).
- [Completed external context evaluation](../external-context-evaluation/README.md). Source classes and predictions are not independent labels.

## Completion boundary

No further model optimization or student annotation is required. Current accuracy claims remain unsupported by matched independent published labels; outfall/hydrological controls,adequate river support,discharge and product redistribution permissions also remain unavailable. These are explicit scientific blockers, not unfinished code that can be filled with invented values. Final test/browser/publication receipts and screenshots are recorded in the handoff.


## Frozen research-strengthening publication integration

Saved experiment 9d10c29 is included in the IEEE manuscript and [publication material](../research-strengthening/publication/README.md). Pair agricultural area 145.53 to 84.24 ha and mining-context area 72.63 to 67.05 ha use identical support. Retrospective results, Maharashtra recovery, reliability coverage loss and failed benchmark/water eligibility remain explicit. Attenuation is exploratory, not promoted; mining accuracy remains undefined. Four vector figures, editable tables, equations and captions were prepared without scoring, training, network or TEST access. Local build: `outputs/phase25/qa/research-strengthening-publication-v2/`.


## Final historical-reference investigation

[Final literature-driven validation](../historical-reference-validation/README.md) permits independent historical locations/windows rather than requiring overlap with the82Indian patches. Fourteen source components were screened using previous audits, eight bounded metadata responses (88,841body bytes), existing public reference layers and cited literature. No compatible change/control cohort currently clears geometry, dates, quality, independence and rights gates; weighted mining accuracy remains undefined. Tropical annual point transitions, static copper/Maus/Indian quarry sources and reconstructed UAV baseline terrain were not promoted to change masks. EuroMineNet original visibility/complex gates persist. Exact existing-file requests are drafted but unsent; no student annotation required. Saved statistical evidence and figures were consolidated without rescoring, new p-values, GEE or TEST access. Ten focused tests passed; original agricultural-confusion and reliability limitations remain unchanged.
