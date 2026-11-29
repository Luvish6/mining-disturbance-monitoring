# Targeted research strengthening — bounded result

## Decision

**Keep the working baseline at `fdeec2f02b4c27ea12c0442a48e0b378238edfb1`. No revised method is promoted.** Continuous crop-context/phenology attenuation has a useful exploratory suppression pattern, but no untouched compatible geographic cohort or independent current mining-change labels establish specificity. Count-based reliability weighting loses substantial geographic support and is not an improvement suitable for deployment. Mining accuracy remains **undefined**, attribution UNKNOWN and operational alerts zero. No student annotation or new reviewer task is required.

All original82patches,20frozen external contexts/19eligible sites,labels,models,thresholds,5472completed experiments,river results,dashboard and sealed TEST are unchanged. This is a separate cached comparison, not a replacement for any frozen experiment.

## Independent benchmark gate

[Eligibility table](benchmark-eligibility.csv). Reused the [automated reference audit](../automated-external-validation/README.md) and [EuroMineNet development gate](../phase19b-development-gate-decision.md), then checked the [current official repository](https://github.com/AI4RS/EuroMineNet) and [annual-change loader](https://github.com/AI4RS/EuroMineNet/blob/main/datasets/cd_dataset.py). EuroMineNet has expert annual footprints and10optical bands; annual mask differences support expansion/contraction as a distinct benchmark target. Its dates must remain annual2023/2024, never relabelled as Indian seasons. [Dataset/CC BY4.0](https://rodare.hzdr.de/record/4656).

The existing12TRAIN/4VAL sites remain uncertified: Czechia_2 visibility/snow QA, exact contributing scene IDs/dates and Czechia_2/3 mine-complex independence are unresolved. Matching image grids do not settle those issues; mask georeferencing cannot be invented. Pan-ASGM lacks patch geography/matching BOA/SAR and its semantic changes are not automatically excavation. MACD source-date,geometry,split and reuse-license gates remain unverified. No benchmark variant was scored, no TEST payload opened and all benchmark-compatible weighted-method accuracy fields remain null.

**Exact missing benchmark evidence:** contributing2023/2024 product IDs/compositing and cloud/snow/validity rules for the fixed Czech sites; authoritative operation/complex crosswalk for Czechia_2/3. These provider metadata items, not another bulk imagery download, are the smallest next requirement. Substantial acquisition would require approval. No acquisition was initiated for a benchmark.

## Frozen methods and equations

Private experiment: `outputs/phase25/experiments/research-strengthening-v1/`. [Protocol](frozen-protocol.json) SHA256 `c8e716361ecabbc75cd6ea3829391ecc06c55f8d3ffc1e999dbe49aaffe0c587` was written **before** new VAL/external scoring and binds the method-module hash, source inventories and baseline commit. Only70TRAIN patches/17groups fit unlabelled quality summaries; no labels, VAL, external outcomes or TEST enter parameter estimation. Sorted equal-cap2048samples/group yield q90: optical paired-count60,SAR11,DW46,follow-up95,subseasonal NDVI amplitude0.16729265. Counts measure sampling support, not independent acquisition days, calibrated uncertainty or scene accuracy.

For baseline score S and vegetation/soil supports V,B, define crop context C from paired DW crop probability p: p normally, sqrt(p) where historical WorldCover2021also indicates crop, multiplied by min(paired DW count/46,1). Missing DW/count support leaves context unknown and applies no numerical penalty; it is not negative evidence. Historical cropland alone never vetoes a pixel. This monotone context-consensus transform is an experimental physical hypothesis, not a calibrated probability. [Dynamic World documentation](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_DYNAMICWORLD_V1) specifically cautions that crops can have low single-image probabilities.

G is max absolute early-to-late seasonal NDVI fluctuation divided by its TRAIN q90, clipped0–1, requiring>=2observations in both subwindows. Where subwindows are absent, G=min(V,B); this fallback is **context attenuation, not measured phenology**. Two subwindows do not establish crop periodicity. External caches lack these subwindows. IndiaSAT/CoRE annual context remains outside prospective scoring because future-correction lineage is unverified.

For NDVI loss L=NDVI_before−NDVI_after and exposure E=BSI_after−BSI_before:

- Pair attenuation A=C×G; adjusted score S'=S×(1−A).
- Retrospective R=clip((NDVI_follow−NDVI_after)/L,0,1), P=clip((BSI_follow−BSI_before)/E,0,1), and A=C×(G+R+1−P)/3. Require L>0.05,E>0.02,valid follow-up values and>=2follow-up observations; otherwise retain the pair formula. R is vegetation recovery; P is residual bare-soil persistence. Follow-up2025/26is never read into pair predictions.

Reliability variant uses per-cell w'_k=w_adaptive,k×Q_k and S_Q=100Σ(w'_k e_k)/Σw'_k. Optical Q=min(paired optical count/60,1); SAR Q=min(paired SAR count/11,1); persistence Q=min(follow count/95,1). Existing>=60%nominal availability and spectral prerequisites remain, with an additional>=0.6effective-weight-mass gate; failures abstain as NaN, never negative labels. Other families retain baseline availability only. Without look direction/incidence/aspect QA, slope alone cannot quantify layover/shadow; none is fabricated. [GEE SAR preprocessing](https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S1_GRD) documents dB conversion and terrain correction but does not supply the missing local distortion qualification. Rainfall/coarse context cannot calibrate soil moisture here.

Six fixed comparisons: equal,physical,adaptive,attenuation,reliability,and combined. Thresholds40/60/80 and four-connected-cell minimum4 are inherited sensitivity settings, not newly selected cutoffs. All baselines reproduced archived external areas exactly. No model training or tuning occurred.

## Actual context results at threshold60

Attenuation and adaptive have **identical full valid support**, making this the primary suppression comparison. Contexts are sampling hypotheses, not verified classes.

|Context|Pair adaptive → attenuation, ha|Pair valid-area %, before → after|Retrospective adaptive → attenuation, ha|
|---|---:|---:|---:|
|Agriculture|145.53 → 84.24|9.9416 → 5.7547|115.11 → 52.02|
|Mining|72.63 → 67.05|2.0057 → 1.8516|60.21 → 55.26|
|Built|14.58 → 6.48|1.3185 → 0.5860|12.69 → 4.14|
|Stable hypothesis|0.72 → 0.72|0.0983 → 0.0983|0.63 → 0.54|

Pair agriculture-context area falls42.11%;92.32%of mining-context candidate area is retained. Retrospective agriculture-context area falls54.81%,retaining91.78%of mining-context area. These are candidate-area ratios, **not specificity, recall or accuracy**. Agriculture contexts still yield more normalized candidates than mining contexts. Maharashtra53.46→18.54ha pair and42.66→16.56ha retrospective; its previously reported88.22%vegetation recovery and simultaneous residual bare soil remain valid negative findings. The combined recovery/persistence formula is not evidence that removed candidates were agricultural or retained candidates were mines.

[Support accounting](support-and-area.csv) separates native support from the intersection valid for **all six methods**. Reliability retains only16.38%of agriculture-context and58.76%of mining-context pair support (retrospective15.68%/32.22%). Smaller full-area totals therefore mix suppression with abstention. On identical common agriculture support, adaptive/reliability are11.7073%/11.3696%pair and9.1765%/9.5686%retrospective: no consistent discrimination advantage. Combined attenuation retains the same severe reliability coverage loss. Do not promote it based on small candidate totals.

[Site results](site-comparison.csv),[spatial-group results](group-comparison.csv) and[context/threshold results](context-comparison.csv) retain3636rows,score quantiles,Jaccard/rank comparisons,cluster counts,coverage,missingness and across-site variation. Common-support intersections are recomputed consistently before component filtering; zero support/variance remains undefined,not zero. No confidence interval or significance claim is justified by this selected exposed cohort. Existing SSL,geographic robustness,125952original and5472external settings were not rerun; their [saved findings](../external-context-evaluation/README.md) remain separate.

## Water-quality and discharge eligibility

One targeted official-source search found [CPCB/NWIC chemical records](https://nwdp.nwic.gov.in/en/dataset/surface-water-quality-manual-chemical-parameters-cpcb),[CWC discharge](https://nwdp.nwic.gov.in/dataset/river-velocity-discharge-manual-daily-central-water-commission-cwc) and[MSPCB January2024report](https://megspcb.gov.in/nwmp/Jan_2024_compressed.pdf). Two public CSV requests received527596body bytes (not wire/header accounting); one exact MSPCB PDF request timed out with no body and no retry. No GEE or imagery acquisition.

- CPCB advertised2021–2025:741rows actually span5January–21December2021. Exact station names **and** coordinates match40records across Khaddum,Sunapur,Mihmyntdu,Leshka. Each has10pH and10DO values; sulphate/TDS are entirely missing in these rows; turbidity/TSS columns are absent. **Study-period rows0.** Catalog year labels cannot replace actual sampling dates. Station identity tolerance1e-5degrees is numeric matching tolerance,not absolute positional accuracy.
- CWC:1763daily records span2021–2025 but only **Balat/Umngi**, not Lukha/Myntdu. Never transfer its discharge to another river. Units come from actual CSV columns:discharge m3/s,velocity m/s,level m. Exact station/sample method QA and timezone remain unqualified.
- MSPCB monthly study-period tables are discoverable,but this bounded request did not authenticate a local report or exact sample dates. Search snippets/monthly periods are not substituted for measurements. Portal resource licensing is Other(Open),not a verified detailed redistribution grant; raw CSVs stay private with provider URLs/hashes. No assumption that GODL applies automatically to this portal.

[Source eligibility](water-source-eligibility.csv),[station/parameter missingness](water-station-eligibility.csv) and[qualification](water-qualification.json) record the failure gates. Association sample size0; all measured-water/satellite/exposure correlations remain null. Even usable pH would not calibrate NDTI as turbidity. Existing Meghalaya insufficient-water gates and separate Brahmani16pairs/−0.080623contrast are unchanged. No river causality or new degradation result is claimed.

## Verification, figures and recommendation

25focused tests passed, including immutable source/method/output-receipt verification. No dashboard or historical code changed. Backup gate72005records and source/split hashes passed; TEST remained sealed. An initial CSV-header export error is preserved under private `analysis/`; unchanged frozen-method execution completed in17.24s under `analysis-v2/`. An empty-subset sample-SD warning produced null (not zero); the exporter now guards the finite sample count. Final presentation fixes a context-name plotting lookup from saved tables only; no parameter changes or rescoring.

Private publication-quality raster/vector figures and editable numeric tables: `outputs/phase25/experiments/research-strengthening-v1/presentation/` (`attenuation-full-support.png/.svg`, `context-comparison.png/.svg`, `threshold-tradeoff.png`). Figures were visually checked. Raw government files,research pixels,NGDR derivatives and all original imagery stay private; only original code and aggregate numeric tables accompany this report.

Commands from project root with the existing environment:

```powershell
python -B -m pytest -q -p no:cacheprovider tests/test_research_strengthening.py tests/test_investigation.py tests/test_automated_reference_validation.py
```

Builder sequence is `python -B -m scripts.research_strengthening freeze`, then `run`, `water`, `present`. Every target refuses overwrite; do not rerun the completed experiment in its existing directory. The private source CSVs/transfer receipt and existing authorized caches are prerequisites. The receipt test verifies frozen source/method/output hashes without rerunning experiments.

**Recommendation:** retain the original operationally disabled prototype; archive attenuation as an exploratory ablation and reject count-only reliability for promotion. Independent provider-supplied dated/qualified benchmark metadata and correctly dated target-river measurements are the essential evidence gaps. No student-led annotation, additional training, dashboard development or new phase is required.

Source portability: protocol hashes retain actual executed Windows source bytes. The verifier accepts only LF/CRLF-equivalent source (Git checkout normalization), rejects substantive edits, and never normalizes raster/data hashes. The canonical LF source hash is recorded separately in results.json; original private receipts remain unchanged.


## Frozen research-strengthening publication integration

Saved experiment 9d10c29 is included in the IEEE manuscript and [publication material](publication/README.md). Pair agricultural area 145.53 to 84.24 ha and mining-context area 72.63 to 67.05 ha use identical support. Retrospective results, Maharashtra recovery, reliability coverage loss and failed benchmark/water eligibility remain explicit. Attenuation is exploratory, not promoted; mining accuracy remains undefined. Four vector figures, editable tables, equations and captions were prepared without scoring, training, network or TEST access. Local build: `outputs/phase25/qa/research-strengthening-publication-v2/`.
