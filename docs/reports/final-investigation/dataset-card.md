# MineChange-India: private dataset candidate

**Status: prepared, NOT released.** Zero admitted mining-reference labels; no independently validated Indian mining accuracy. Code and aggregate metadata are separate from licensed source data.

## Original development contribution

Frozen investigationV3.1 contains82 non-overlapping32x32 patches at30m:70TRAIN from17 groups and12VAL from3 groups, inheriting the existing5km spatial design. Original manifest SHA256:ce8279c4cab99b9295b2cafa31eff298fea24abeee648eaa64982606403a3106. Original datasets, annotations, checkpoint history and TEST remain unchanged. Root: `outputs/phase25/datasets/minechange-india-investigation-v3_1/`.

45 named feature slots include paired SAR/optical/context, derived differences and two NGDR fields. A slot is not proof of availability: roads, unsupported geology/mining context and other missing observations remain masked/NaN. Actual per-band validity lives beside model-ready arrays. VV/VH are dB; optical bands/indices preserve their source units, slope degrees, elevation metres and rainfall mm. BSI may be derived using genuine source SWIR even though raw SWIR/NIR bands are not included as model inputs; do not fabricate raw bands from indices. WorldCover2021, CHIRPS0.05degree, JRC and MODIS500m contexts retain native dates/resolution; aligned30m grids add no independent spatial detail. Lithology is categorical, leases administrative.

Array keys:features, validity, weak_labels, label_valid. Inherited weak taxonomy:0stable23834cells;1persistent unattributed exposure168;2one weak competing-class cell;3zero;4other transient683;255ignore59282. No class establishes mining. TRAIN counts0:20777,1:84,2:1,4:588,255:50230; VAL0:3057,1:84,4:95,255:9052. The single class2cell cannot support agriculture evaluation. Follow-up-based weak labels are retrospective; do not use follow-up or label-generation outputs as prospective model features.

## Separate external investigation contribution

`outputs/phase25/datasets/known-mine-external-v1/`:20 frozen contexts,19 eligible64x64/30m windows,10 mining/4agriculture/3built/3stable selected; one stable coverage failure preserved. Source classes are hypotheses, not labels. Raw20rasters and19processed windows, scene IDs/dates/orbits, masks and hashes remain private. Reused historical Maus TRAIN polygons mean this is not an untouched evaluation of historical static models. Its completed discrimination results expose limited mining specificity; no tuning on this cohort.

## Release gates

See release-manifest.json. Copernicus-only feature subsets may be eligible with attribution and complete original source identities, but legacy scene provenance is incomplete. Bundled NGDR fields, IndiaSATv4 temporal-lineage/license ambiguities and Pande inventory rights require provider-specific review. Planet/NRSC pixels, derivatives and private reviewer materials are excluded. Code-license selection is an author action, not an automatic dataset permission. Independent labels require dated evidence, rights, positional suitability<=30m, reviewer independence, conservative polygons and adjudication. No Zenodo/HuggingFace upload, DOI or publication is authorized by this card.
