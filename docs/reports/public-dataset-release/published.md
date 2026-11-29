# MineChange-India v1.0 — published Zenodo record

Published 2026-11-29. Creators: **Sanchit Vashisth and Luvish Ramchandani**.

- Version DOI: https://doi.org/10.5281/zenodo.24655531
- All-versions DOI: https://doi.org/10.5281/zenodo.24655530
- Download: https://zenodo.org/records/24655531/files/MineChange-India-v1.0.zip?download=1
- Size: 20,406,381 bytes (19.46 MiB).
- SHA-256: `a36e3128fb356d76b4d5131e8d2546cab953dac0349991a4396722d2ae79e3b8`.
- Zenodo MD5: `d58f119c08c6b777a8b95fe482e80608`.
- Exact statistics: **82 patches, 70 TRAIN, 12 VAL, 33 predictor channels, 8 QA fields, 30 m grid**.
- License: CC BY 4.0 for project contributions; upstream source grants and attribution remain applicable.

Anonymous API/landing-page/DOI and download requests returned HTTP 200. The downloaded ZIP matches the frozen local SHA-256, Zenodo MD5 and declared size. CRC and all 515 internal SHA-256 file checksums passed; the manifest contains 82 development patches. No published archive, private dataset or experiment was altered. See `published-verification.json`.

## Citation

Vashisth, S., & Ramchandani, L. (2026). *MineChange-India: A Multi-Sensor Weakly Annotated Dataset for Mining-Related Land Disturbance Research* (Version 1.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.24655531

`CITATION.cff` and `zenodo-metadata.json` contain the current two-creator citation. The original preparation record and package remain historical artifacts.

## Limitations and metadata caveat

Annotations are algorithmic weak hypotheses, not verified mining ground truth. Independent mining accuracy remains undefined. Original scene identities remain incomplete for 80 legacy patches; later follow-up supports retrospective labels only. Coarse context is not independent 30 m evidence. Class 2 has one cell and class 3 is unsupported. Restricted imagery, private records and sealed TEST data are excluded.

The public record correctly lists both creators and both DOIs, but its description still ends with the obsolete draft sentence “No DOI or platform upload has been performed.” The immutable ZIP also retains its original draft citation with one creator and no DOI. Cite the two-creator Zenodo record or the corrected external CFF above. The owner can remove the obsolete sentence through a **metadata-only** Zenodo edit; no archive replacement or new scientific result is needed. No Zenodo edit was performed by this task.

## Integration checks

The updated public build and TypeScript checks passed; 20 frontend tests (18 main plus two public-demo tests) and 17 focused Python release/publication tests passed. Local browser checks covered Overview/Evidence at 1440 px and 390 px, exact links/citation/statistics, no horizontal overflow and no console exceptions. The IEEE LaTeX manuscript compiled twice with package installation disabled (eight-page PDF kept in private QA). Scientific computations and the pinned public data allowlist are unchanged. Live redeployment is verified separately in the public-demo guide.
