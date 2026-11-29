# Final automated external-reference validation

## Decision and scope

**Mining-change accuracy of the frozen Indian weighted methodology is UNDEFINED.** Zero eligible matched independent reference sets, positive/negative labels and independent evaluation sites were found in the bounded investigation. Precision,recall,F1,IoU and confusion matrix are null, not zero. This is not evidence of zero mining. Authentic published benchmarks exist, but none qualifies for this frozen multisensor Indian seasonal evaluation with current data/contracts.

**Student-led annotation is not a required validation step.** Published independently annotated references may qualify through automated provenance,date,geometry,quality,rights,sensor and quarantine checks without student interpretation. Prior30human reviews and73blank rows are preserved as optional historical documentation; no new annotation or reviewer tasks are issued. Existing training admission rules are not weakened and no training is authorized. Where eligible references are unavailable, restrict claims rather than substitute pseudo-labels or historical footprints.

Readiness sources were reused:Phase15A/15E,22A,19B,21A,human-review integration and final7750baf records. Original82patches,20frozen external contexts/19eligible sites,models,weights,thresholds,TEST and negative findings remain unchanged. No GEE,imagery/mask downloads,model fitting,TEST scoring,river integration rerun or5,472-setting replay.

## One targeted literature/data search

On29November2026,bounded queries covered India mining-change annotations, Sentinel-compatible change benchmarks, EuroMineNet and mining-area-change datasets. Follow-ups verified publisher pages/code and two small Pan-ASGM metadata files; no ongoing broad discovery. New metadata transfer:105,326decoded response-body bytes (not wire/header accounting) across3HTTPtransactions (2logicaldownloads,one redirect); no imagery/masks. Revisionf69bf44b5c5dbf34ab8314af04734e98deb62b7d,metadata.csv SHA256a8bae13b614c70343208147bb7bf4785ee7f5471f1cf726f5c11e7e17c0ae62b. Local source-metadata/receipt.json retains exact URLs/hashes.

- [EuroMineNet publisher dataset](https://rodare.hzdr.de/record/4656),[official code](https://github.com/AI4RS/EuroMineNet),[paper DOI](https://doi.org/10.1016/j.isprsjprs.2026.04.046):expert annual EU footprints can support a separate change benchmark. Existing cached development gates remain uncertified (visibility/snow and Czechia complex independence). Annual June-September selection differs from frozen Nov-March seasons; exact matched SAR/source-date support is absent. Latest public repository does not certify those cached cases. This rejects their current use here, not the dataset as a whole. No imagery reacquired or samples replaced.
- [Pan-ASGM publisher card](https://huggingface.co/datasets/oryota/pan-asgm):810metadata rows,9sites,Colombia/DRCongo/Indonesia/Mali/Peru,India0. The card explicitly lacks geographic patch coordinates; inputs are L1C TOA,not the BOA contract. Pond/landcover classes and annual labels do not automatically mean newly excavated mining. Labels use CC BY-NC4.0. Its2027archival citation is forthcoming as of this audit,not established published evidence. No label/image pixels downloaded.
- [MACD publisher repository](https://github.com/chh11/MCAT):expert mining-area-change annotations reported; public description2553pairs differs from an earlier2133-pair paper version. Exact Sentinel bands,georeferencing,date-linked releases,geographic separation and reuse license were not established. No GoogleDrive payload acquired. Do not fabricate spectral channels or coordinates.

These were the most relevant verified leads from this single search. No compatible independently annotated Indian seasonal mining-change masks were authenticated; this bounded negative result does not prove none exist anywhere.

## Reference eligibility

The [14-entry eligibility table](reference-eligibility.csv) states provenance,label meaning,rights,each PASS/FAIL/UNKNOWN gate and exact blocker. UNKNOWN fails closed. Key distinctions:

|Source|Why not current mining-change truth|
|---|---|
|MineNetCD256|Real change masks,but RGB-only crops with unverified patch geography; cannot supply named S1/S2 features or match Indian windows. Cached RGB benchmark remains separate.|
|Tropical validation|18India-coded2019static polygons;14India-coded annual points.2023-to2024states are8zero-zero and6one-one,not dated excavation-change polygons. No selected external-site intersection.|
|MausV2|1204India-coded historical2019footprints; pits,waste,ponds and infrastructure. No matching temporal masks; outside is unlabeled. Historical selection/shared-source bias.|
|Tang-Werner|Historical static mine features,variable dates,no matched independent seasonal controls.|
|CoRE/Pande/IITD|1431cached records/1392unique coordinates are historical mine/clearance locators; not observed changed pixels.|
|NGDR|Historical leases/lithology are regulatory/geological context; coverage and current validity incomplete.|
|IndiaSAT/CoREv4/DynamicWorld|Historical landcover references or algorithm predictions,not mining-change labels; annual/future-correction lineage can leak time.|
|NRSC|Independent sensor observations are not mining annotations; clear-ground/registration and exact sharing rights remain unresolved.|
|SmallMinesDS|Static2016/2022segmentation; temporal labels absent,radar encoding and spatial grouping unresolved.|
|SandMiningWatch|Prior documented static Indian sand-mining method; date-linked downloadable change masks/license not authenticated.|
|EuroMineNet,Pan-ASGM,MACD|Genuine/relevant external resources with the specific compatibility blocks above.|

No new GEE request can repair a missing reference geometry/date/license/quality gate. No acquisition was justified. [Previous Indian source evidence](../phase15a-indian-training-data-recovery.md),[source audit](../phase22a-indian-label-feasibility.md),[prior development gate](../phase19b-development-gate-decision.md) remain authoritative where reused.

## Quantitative historical spatial agreement — not accuracy

Read cached score/candidate GeoTIFFs at the unchanged60/min4settings; no scoring rerun. Rasterized only the nine preselected Maus TRAIN-complex geometries already frozen in the cohort,using the existing30m grid/pixel-centre rule and common valid support. Mawmluh has no historical footprint and is excluded from this calculation; no TEST geometries/labels opened.

|Timing|Weights|Candidate ha|Inside2019footprint ha|Candidate area inside historical footprint|
|---|---|---:|---:|---:|
|Pair|Equal|53.91|46.98|87.15%|
|Pair|Physical|63.09|53.64|85.02%|
|Pair|Adaptive|63.18|54.09|85.61%|
|Retrospective|Equal|47.43|42.66|89.94%|
|Retrospective|Physical|55.35|48.87|88.29%|
|Retrospective|Adaptive|55.53|49.14|88.49%|

Historical footprint area on valid support1292.40ha out of3252.60ha (39.73%). Mine-centred selection makes co-location expected and non-representative; this is not precision. Pair-adaptive candidates occupy4.185%of historical footprint area,which is not recall: an existing mine need not change. No exterior pixels become negative labels. New static confusion matrices or mining-change IoU were not calculated. [Per-site values](historical-footprint-sites.csv),[pooled areas](historical-footprint-summary.csv),[base rates](historical-base-rates.csv).

## Independent NRSC evidence qualification

Four AOI windows:three prior TRAIN bundles (17Jan2024/11Jan2025) and Mawmluh (17Jan2024/30Dec2024),24m native output. Common valid-signal counts1640,1600,1600and6400;100%signal support each. **Qualified independent change corroboration:0windows.** Cloud/haze/shadow-free support unknown; accepted independent absolute controls0; relative texture is not accuracy; single-date and seasonal comparisons estimate different quantities. Existing diagnostic correlations remain private/unqualified and were not recomputed. No positive/negative mining label follows. Exact-product reviewer-sharing/redistribution remains blocked. [Qualification table](nrsc-qualification.csv). Completed NRSC readiness at9437442 was reused,not investigated again.

## Existing accuracy kept separate

The frozen [MineNetCD RF benchmark](../phase17g-rf-heldout-results.md) remains valid only in its external RGB benchmark scope:60patches/15held-out mines,3,932,160pixels,421,918changed pixels;cutoff0.65. Saved precision0.237432,recall0.255438,F1 0.246106,IoU0.140320,FPR0.098609;confusion[[3164101,346141],[314144,107774]]. Values copied from the existing metrics receipt,not rescored. No additional TEST payload accessed. These are not weighted-method or Indian Sentinel accuracy. [Typed machine-readable results](validation-results.json) segregate this block from all-null Indian weighted accuracy.

## Consistency, robustness and environment — separate outcomes

- [Saved32cohort/site/method consistency rows](saved-consistency.csv) were copied after source-hash verification. Phase15C replica Spearman(Gevra/Bhubaneswari)0.523/0.287;frozenSSL0.473/0.615;no consistent fusion advantage. Scores measure repeatability,not mining accuracy. Geographic development holdouts and missing-modality comparisons retain their original support/cutoffs and limits; no pooling across incompatible cohorts.
- Original82sensitivity125,952settings and external5,472settings remain frozen. [Completed external findings](../external-context-evaluation/README.md):agriculture145.53ha/9.94%valid versus mining-context72.63ha/2.01%;Maharashtra88.22%candidate NDVI recovery;SAR-zero49.05ha remains. No weights or thresholds selected from this exposed cohort. Non-specific disturbance remains the central negative result.
- [Hydrology](../final-investigation/current-reach-exposure.csv):115unique modelled links/123.57ha;Sunapur89fragments/103.50ha.90m representative-point exposure,not verified mining runoff. No qualifying Meghalaya paired-water support,so disturbance-NDTI association undefined. Separate Brahmani16pairs retain-0.080623dimensionless contrast change;rain-context OLS-0.072956is descriptive,not a causal correction. Neither proves degradation or mining causality. All values reused;no routing/river recomputation.

## Artifacts, verification and closure

Private root:`outputs/phase25/experiments/automated-reference-validation-v1/`. `analysis/` contains eligibility,spatial co-location,NRSC qualification,typed results and three research figures:historical_colocation.png plus byte-identical copies of completed threshold_contexts.png and ablation_contexts.png. `consolidated/` contains frozen sensitivity/ablation/SSL/hydrology copies with provenance and the preferred historical_colocation_context.png figure on a full0-100%axis with the39.73%historical-area base rate. No restricted imagery or source geodata published. Metadata-only receipts preserve new source revision/transfer hashes. Safe aggregate tables accompany this report.

Reproduce verification only (no experiments):`python -B -m scripts.automated_reference_validation --verify`. The builder refuses existing analysis directories. Focused tests enforce unknown/incompatible-reference rejection,ignore masks and undefined metrics. Existing training admission,weights,models,TEST,review originals and73blank rows remain unchanged. No student annotation or further development phase is required. **Close the scientific evaluation with descriptive consistency/spatial agreement/environmental findings and explicit unvalidated mining attribution.** Additional eligible published evidence could change that claim boundary,but is not a student task or a prerequisite for reporting the present negative result.
