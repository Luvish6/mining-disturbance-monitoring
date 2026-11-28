# Cached external-context evaluation

## Scope and safeguards

All19 eligible sites,10 mining/4 agriculture/3 built/2 potentially stable sampling contexts. These are hypotheses, not ground-truth classes. Replayed5,472 site-settings:2 timing modes,3 frozen weight presets, baseline plus7 individual zero-weight ablations, thresholds40-90(step10), minimum4 connected cells. Vegetation/soil prerequisites and original validity/competing margin remain enforced even when their weight is zero. Zero weights renormalize remaining evidence; they do not remove sensor validity requirements. Pair persistence is unavailable, so its zero-weight ablation has no effect. No weights, thresholds or operational policy selected from these results.

Cached-only primary sweep11.685s; no GEE/network, fitting or TEST payload access. Original82, source inventory, models and baselines unchanged. Source inventory SHA256:3f9c9105f3d8c43978a1517b07ad1f343c8359186579212b2ed852d578d2dc9e. Existing backup gate passed. Spatial sites are edge-separated20km, but context sample sizes are small, selected and unequal; they are not population estimates.

## Actual default adaptive results (threshold60)

|Sampling context|Sites|Pair ha / valid% / clusters|Retrospective ha / valid% / clusters|
|---|---:|---|---|
|Mining context|10|72.63 /2.006 /49|60.21 /1.663 /33|
|Agriculture context|4|145.53 /9.942 /126|115.11 /7.864 /116|
|Built context|3|14.58 /1.318 /22|12.69 /1.148 /21|
|Potentially stable|2|0.72 /0.098 /1|0.63 /0.086 /1|

Agricultural context has substantially more candidate area, including a greater fraction of valid area, than historical mining context. This diagnoses non-specific disturbance evidence, not measured false positives. Historical mine interiors may be stable and context AOIs may contain mixed uses. Agriculture pair site areas range7.20-53.46ha (sample SD20.48ha); mining0.54-43.29ha (SD13.02ha). Per-site quantiles and all thresholds are in site-thresholds.csv. Aggregate valid% is pooled area-weighted; min/median/max/SD describe site variability, not uncertainty intervals.

## Maharashtra kmc_2f44e62637f5

Reproduced53.46ha at60,30.87ha at70,14.40ha at80; SAR zero gives49.05ha at60. Baseline594cells/50clusters/14.502%valid area. SAR-zero545cells/45clusters:497shared cells, Jaccard0.774. It is primarily not an SAR-only effect. Across all agricultural sites, SAR-zero actually increases area145.53 to149.22ha: renormalization and competing margins can create candidates elsewhere. Neither ablation nor a higher threshold establishes specificity.

On the fixed594candidate pixels, median paired NDVI change-0.2369 and BSI+0.1385. Per-season NDVI medians0.6014(before),0.3438(after),0.5086(follow-up).88.22% have positive follow-up NDVI recovery; median recovery+0.1365. However85.52% still have follow-up BSI above before (median+0.0775): partial vegetation recovery and residual soil exposure coexist. Retrospective area42.66ha/42clusters;457cells intersect pair candidates, Jaccard0.748. Persistence is additive support rather than a hard recovery veto and does not eliminate the confusion. Follow-up observations are retrospective evidence, unavailable to prospective pair scoring.

Median paired VV+0.116dB, VH-1.406dB; absolute SAR versus absolute NDVI-change Spearman0.094 on candidates. Coarse seasonal rainfall difference median-60.39mm. Moisture, crop structure and management are plausible explanations; no soil-moisture measurements, within-season phenology, independent excavation polygons or causal test exist. Same calendar seasons reduce but do not remove agricultural timing/rotation/weather effects. No specific crop activity is confirmed.

## Agriculture penalty and source-context audit

The current agriculture competitor is max(seasonal median Dynamic World crop probability) times scaled absolute NDVI change. WorldCover crop fallback0.6 is used only when DW is missing, not when finite DW crop probability is low. On Maharashtra candidates, DW crop-max median0.2786 and agriculture evidence20.15/100; the score-minus-alternative10 margin consequently permits these pixels. This is a mechanism for insufficient suppression of agricultural-context changes, not proof that a stronger penalty would improve independent accuracy.

WorldCover2021 maps85.35%of those candidates to cropland (80.25%of all eligible cells). Existing documented IndiaSATv4 legend identifies crop codes5/8/9/10/11:82.997%,84.680%,87.037%of candidate pixels across annual before/after/follow-up; code0 excluded as ignore. These independent-looking thematic products are algorithmic context, not independent reference truth. Annual July-June windows mismatch the frozen Nov-March windows; temporal-correction lineage may involve later years. Do not insert them into prospective scoring without lineage certification. Categorical codes are not ordinal measurements; raw-code quantiles in private diagnostics have no numerical land-use interpretation. Published thematic_context_audit uses categorical fractions instead.

Dynamic World probabilities are not calibrated agriculture certainty; seasonal medians suppress phenology and mixed-pixel uncertainty. Construction competitor depends on positive built-probability change; roads or low-confidence construction can remain unrecognized. Environmental/terrain/geology support is contextual, not excavation evidence. All missingness and competitors remain unchanged.

## Frozen SSL comparison on identical supported cells

|Context|SSL ha|Adaptive ha|Median site score Spearman|Median candidate Jaccard|
|---|---:|---:|---:|---:|
|Agriculture|45.09|145.53|0.524|0.082|
|Built|4.50|14.58|0.668|0.099|
|Mining|80.28|69.12|0.718|0.000|
|Potentially stable|0.00|0.72|0.707|0.000|

Reuses frozen predictions without refitting/replaying the encoder. SSL's original slope support<=25degrees is shared by the paired comparison only, so mining/stable adaptive areas differ from full-support totals above. Thresholds are not matched-area quotas. Smaller agricultural area cannot establish greater specificity or mining recall. Rankings and overlap are cross-method agreement, not accuracy, calibration or scene-replica repeatability. Existing frozen SSL receipt encodes empty-union Jaccard as0; that convention is preserved, not interpreted as disagreement. New overlap tables use blank/undefined for empty union.

## Outputs, reproducibility and next action

Safe numeric tables accompany this report: site thresholds, context thresholds/ablations, site overlaps, layer contributions, temporal diagnostics, thematic fractions and SSL summaries. Layer statistics are over eligible score support; temporal diagnostics separately identify fixed candidate support. Overlap tables quantify zero-weight, weighting-preset and pair/retrospective masks at60. Complete private tables cover all thresholds.

Private outputs and two inspected comparison plots: `outputs/phase25/experiments/external-context-evaluation-v1/` (`threshold_contexts.png`, `ablation_contexts.png`), with input/output hash receipts. No pixels, geodata or restricted imagery published. Source code: `python -B -m scripts.external_context_evaluation` (fails if the versioned output directory exists; preserve the completed run). No UI changes.

No eligible independently reviewed current change polygons exist for these sites: precision/recall/F1/IoU remain undefined, all candidates UNKNOWN/REVIEW_REQUIRED, zero operational alerts. Historical2019 context cannot verify2023-25change.

Recommended next action: blinded independent review of a preregistered, geographically separate agricultural/mining sample, including recoverable vegetation and persistent bare soil. Propose TRAIN-only development of phenology/recovery evidence, quality-aware crop-context abstention and moisture-aware SAR consistency; freeze and validate any revision on a new untouched cohort. Do not tune on this exposed cohort or automatically exclude all cropland (mining can replace agriculture). No improvements are implemented or claimed here.
