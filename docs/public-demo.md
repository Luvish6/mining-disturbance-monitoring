# MineMind public research demo

**Verified live:** https://minemind-research-demo.vercel.app (anonymous access, 2026-11-29).

Initial deployment `dpl_DSURbWDZQipB3fmX8ujgvKYYwzvW` builds exact commit `07950b95f5d5e3e2c1349a6d5e483b2e5c5e8842` on `phase25-minechange-india`; production alias and all22asset hashes verified. Node22/Vite public build, default account resources, no paid add-ons or application Functions. Public release SHA256: `5c17df890b22e9550c8e450a5e30b293d281902c3f7762562b266c72b55a7e43`.

A separate static Vite mode preserves the local Python portal and frozen results. Public surfaces are archived research, never live operational alerts. Independent mining accuracy remains undefined; experimental attenuation is not promoted.

## Build / run

From the repository root: `npm --prefix frontend ci`, `npm --prefix frontend run build:public`, then `npm --prefix frontend run preview:public` (http://127.0.0.1:5202). Existing local mode remains `npm --prefix frontend run build` with the README Python launch workflow. No Python service, checkpoint or GEE credential is needed by Vercel.

Vercel: project `minemind-research-demo`, repository Luvish6/mining-disturbance-monitoring, root `frontend`, framework Vite, install `npm ci`, build `npm run build:public`, output `dist-public`. Node22, basic static builds, no Functions, database, analytics, paid integrations or custom domain. Deploy the verified Phase25 branch/commit explicitly; never merge it into main automatically. Vercel account Hobby eligibility/usage limits still apply. No extra billable resource is authorized.

## Public allowlist and rights

The reviewed JSON/CSV source package is `frontend/demo-data/`; `release.json` binds every file by SHA256. A build gate rejects extra files, changed hashes, oversize files, private paths, non-TRAIN Studio windows, model fields or restricted evidence families. The public Vite config uses only this directory, never `frontend/public/`. The deployment output is `frontend/dist-public/`, separate from local `dist/`. Do not deploy the local build or upload a private source directory.

Included: saved aggregate research/river observations and charts; official site/station facts; permitted Copernicus S1/S2 visualizations and signed-change maps; three explicitly selected TRAIN windows containing only vegetation, exposed-soil and SAR evidence; common-valid masks; source hashes; true geographic cell corners; the FFR river network. No reference labels are supplied. Scene identity gaps remain marked as uncertified.

Contains modified Copernicus Sentinel data2023–2025. The [Sentinel legal notice](https://sentinels.copernicus.eu/documents/247904/690755/Sentinel_Data_Legal_Notice) permits modified-data distribution with attribution and no warranty. The clipped network/station topology uses [Grill et al.2019 Free-Flowing Rivers](https://doi.org/10.6084/m9.figshare.7688801), CC BY4.0; [paper](https://doi.org/10.1038/s41586-019-1111-9). CHIRPS rainfall appears as aggregate station context (Funk et al.2015, doi:10.1038/sdata.2015.66); NDTI is dimensionless, not NTU/acidity/contamination. River connectivity is modelled, not proof of mining impacts.

Excluded: all Planet/NRSC imagery and panels, NGDR leases/lithology, CoRE private geography, GAUL administrative boundaries, raw TIFF/NPZ arrays, checkpoints, credentials, frozen TEST, reviewer identity/forms and the mixed-license full82-patch bundle. Historical source descriptions in aggregate methodology text are not releases of those datasets. Private lease/catchment and candidate-specific links remain local; aggregate river exposure remains viewable.

## Supported interaction and limitations

The existing navigation/maps/graphs and Brahmani comparison remain. Public Studio executes the same browser calculation/component filter on the **permitted subset**, with weights/threshold controls, missingness, uncertainty and client CSV/GeoJSON export (one GeometryCollection of nonoverlapping, counterclockwise cell polygons per connected candidate; not a fabricated bounding rectangle). Missing families remain null. These interactive subset results are not identical to the complete archived baseline, not validated mining probabilities and never operational alerts. No settings are written into research configurations.

JPG/PNG single/pair previews stay in browser memory and issue no upload POSTs. TIFF, georeferenced uploads, RGB checkpoint inference, private review and unrestricted geographic processing require the local environment. No single-image mining model or fabricated spectral/SAR bands are supplied. Clear previews or close the tab to release files.

Archived adaptive/attenuation and SSL/model comparisons remain separate from independent accuracy. Full model outputs and private imagery are not served. Original82patches/20external contexts/19eligible sites and all experiments remain unchanged locally. The public package is an application subset, not a public dataset release or license grant for the entire repository.

## Verification

`npm --prefix frontend test`; `npm --prefix frontend run test:public`; production/local builds; `python -B scripts/audit_publication.py` on the explicitly staged snapshot. Real browser QA is recorded privately in `outputs/phase25/qa/public-demo-v1/` and covers17routes, map/controls, browser-only previews and narrow layout. Live anonymous verification passed:17routes ondesktop/390px,668FFRpaths/fourstations,Studio controls,two season previews,browser-only JPG/PNG preview,zeroPOSTs/consoleerrors/HTTPerrors;all22asset hashes match and protected-path probes reveal no private payload.18frontend tests plus3publication tests passed; production dependency audit reports0vulnerabilities. The normal local build also passed. No raw/restricted assets or QA browser profiles are committed.


## Published Open Dataset section

Overview and Evidence include an Open Dataset section linking directly to Zenodo v1.0 (10.5281/zenodo.24655531), its20,406,381byte ZIP and all-versions DOI10.5281/zenodo.24655530. It exposes only bibliographic metadata/statistics, not additional raster assets. Creators: Sanchit Vashisth and Luvish Ramchandani.82patches/70TRAIN/12VAL/33predictors/8QA/30m; weak annotations, incomplete original scene IDs, retrospective label limitations and unknown mining accuracy remain prominent. Existing pinned public-demo data/algorithms are unchanged.


### Open Dataset production verification — 2026-11-29

Current production: https://minemind-research-demo.vercel.app . Deployment `dpl_8FYsijnAY2MX1EtWU9yEcV79NZMt` is READY, production alias assigned without error, and builds exact pushed source commit `9ef792fa1a74475f87fdd38f8485daa2b2410791`. Existing default free-tier build settings/root/public allowlist were reused; no paid resources added. This documentation-only follow-up does not change deployed application source.

Anonymous live JS/CSS SHA-256 values match the tested local production build. Overview and Evidence passed at1440px/390px: correct82/70/12/33/8/30m statistics, both creators/citation, version/concept DOIs and ZIP URL, no horizontal overflow or console exceptions. Version/concept DOI landing pages,20,406,381byte ZIP and DOI badge returned HTTP200; ZIP SHA-256/MD5/515internalchecksums match the unchanged original.20frontendtests/17Python tests pass; public build/TypeScript and staged publication audits pass. IEEE manuscript compiled twice; its availability/bibliography page was rendered and visually checked. Private evidence/screenshots/PDF: `outputs/phase25/qa/zenodo-publication-v1/`. The Zenodo draft-description/embedded-citation caveat is documented in [published dataset verification](reports/public-dataset-release/published.md).
