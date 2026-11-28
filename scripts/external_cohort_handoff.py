"""Score-blind external handoff and original-dataset release-readiness decisions."""
import json,sqlite3,xml.etree.ElementTree as E
from pathlib import Path
from shapely.geometry import box,shape,mapping
from src.phase25.external_cohort import ROOT,ORIGINAL,save,table,project
from src.phase25.dataset import sha

def run():
 plan=json.loads((ROOT/'plan.json').read_bytes());review=ROOT/'review';review.mkdir(exist_ok=False);rows=[];features=[];coordinator=[]
 for r in plan['sites']:
  metadata=json.loads((ROOT/r['id']/'metadata.json').read_bytes());state=' / '.join(metadata['admin_state_2015']) or r['state']
  row=dict(site_id=r['id'],latitude=r['latitude'],longitude=r['longitude'],state=state,district='UNVERIFIED_SOURCE_NOT_SUPPLIED',source=r['source_ids'],source_date=r['source_date'],required_before='2023-11-01 through2024-03-31',required_after='2024-11-01 through2025-03-31',reference_evidence='Independentdatedimagery/geometry/rights/positionalverificationPENDING',review_status='UNKNOWN',geometry_role='NeutralstudyAOI;notmining/changeboundary')
  rows.append(row);features.append(dict(type='Feature',geometry=r['geometry'],properties=row));coordinator.append(dict(site_id=r['id'],sampling_context=r['role'],reference_label=None,source_id=r['source_ids']))
 table(review/'reference_candidates.csv',rows);save(review/'reference_candidates.geojson',dict(type='FeatureCollection',features=features));save(review/'coordinator_only_contexts.json',coordinator)
 kml=E.Element('kml',xmlns='http://www.opengis.net/kml/2.2');doc=E.SubElement(kml,'Document')
 for f in features:
  p=E.SubElement(doc,'Placemark');E.SubElement(p,'name').text=f['properties']['site_id'];E.SubElement(p,'description').text='Independenthistoricalreview;unknowncause;noalgorithmoutlines';ring=E.SubElement(E.SubElement(E.SubElement(p,'Polygon'),'outerBoundaryIs'),'LinearRing');E.SubElement(ring,'coordinates').text=' '.join(f'{x},{y},0' for x,y in f['geometry']['coordinates'][0])
 E.ElementTree(kml).write(review/'reference_candidates.kml',encoding='utf-8',xml_declaration=True)
 fields=['site_id','latitude','longitude','state','district','source','source_date','required_before','required_after','reviewer_id','review_time_utc','before_capture_date','after_capture_date','imagery_provider_and_url','rights_confirmation','positional_evidence_and_error_m','before_interpretation','after_interpretation','disturbance_verdict','cause_interpretation','quality','confidence','geometry_path','notes']
 save(review/'workbook_input.json',dict(fields=fields,rows=[{k:r.get(k,'') for k in fields} for r in rows]))
 # Reuse the approved beginner protocol, not model outputs or reference decisions.
 text=Path('outputs/phase25/datasets/core-nrsc-reference-v1/review-v3/manual_review_instructions.md').read_text(encoding='utf-8')
 text=text.replace('coordinator_contexts_PRIVATE.json','coordinator_only_contexts.json').replace('External locations are unassigned','This entire cohort is external; locations are unassigned to any new training split').replace('NRSC panels in ../nrsc','NRSC panels in ../owner_private_nrsc')
 text+='\nThis frozen20-sitecohort has19eligibleSentinelwindows;onefailedcoveragewindowremainsinthereviewroster.Neither historicminepolygons,norexteriors,land-coverclasses,candidatescoresorweakmasksaregroundtruth. Keep reviewer forms away from processed/ and frozen_ssl/. Onlyexistingadmissionrulescanacceptconservativeindependentpolygons;referencevalidationcurrentlyPENDING,accuracyundefined. State names come from GAUL2015 metadata and may differ from currentadministration.\n'
 (review/'manual_review_instructions.md').write_text(text,encoding='utf-8')
 # Associate cached historical reference sources by index metadata only; no TEST/reference labels are read.
 associations=[]
 for source,layer,geomcol in [('outputs/phase15a_tropical_validation/validation_polygons.gpkg','hand_validated_mining_polygons','geom'),('outputs/phase15a_tropical_validation/validation_points.gpkg','validation_points_for_publish','geom')]:
  p=Path(source)
  with sqlite3.connect('file:'+p.as_posix()+'?mode=ro',uri=True) as db:
   idx=db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'rtree_%' AND name NOT LIKE '%_node' AND name NOT LIKE '%_rowid' AND name NOT LIKE '%_parent'").fetchone()
   if not idx:continue
   for r in plan['sites']:
    x0,y0,x1,y1=shape(r['geometry']).bounds;ids=[int(x[0]) for x in db.execute('SELECT id FROM "'+idx[0]+'" WHERE maxx>=? AND minx<=? AND maxy>=? AND miny<=?',(x0,x1,y0,y1))]
    if ids:associations.append(dict(site_id=r['id'],source=source,source_feature_ids=ids,source_date='2019referenceorannualpointlabels;notreadfornewinference',association='bboxindexonly;NOTconfirmedintersectionorcurrentchange',admitted=False))
 save(ROOT/'historical_reference_associations.json',associations)
 release=dict(schema='mci-original-release-readiness/1',original_manifest_sha256=sha(ORIGINAL/'manifest.json'),patches=82,publish_now=False,external_upload_authorized=False,target_repositories=['Zenodo','HuggingFace'],items=[
 dict(product='Processingandscoringsourcecode',decision='CONDITIONAL_AUTHOR_LICENSE',blockers=['Noproject-wideLICENSEfound;authorsmustselectcompatiblecodelicense','Preserveattributionandthird-partydependencies']),
 dict(product='S1/S2featuresorRGB/indicesonlysubset',decision='CONDITIONAL',rights='Copernicuspermitsmodifieddatadistributionwithrequiredattribution',blockers=['Incompletelegacyoriginalsceneidentitycertification','Assemblemanifestandsource-specificnotices;doNOTbundleNGDR/NRSC/Planetassets']),
 dict(product='WorldCover2021,SRTM,CHIRPS,JRC,MODIS,DWcontexts',decision='SOURCE_SPECIFIC_REVIEW',blockers=['Citesourcesandversions;verifyallproviderterms','Coarseinformationnotindependent30mmeasurements','Noall-in-onemixed-licenseblanketgrant']),
 dict(product='V2weakmasksanduncertainty',decision='CONDITIONAL_NOT_GROUND_TRUTH',blockers=['Documentalgorithmicorigin,futurefollowupandunknownattribution','Traceeveryinputlicenseandcopyright;notverifiedmininglabels']),
 dict(product='V3.1model_readyNPZwithNGDRgeology/leasefields',decision='BLOCKED_AS_BUNDLED',blockers=['NGDRproduct-specificredistributionunresolved;isolateeligiblebandsintonewpackagefirst']),
 dict(product='CoREIndiaSATv4geologyandPandelocators',decision='BLOCKED_PENDING_PROVIDER',blockers=['V4licensing/temporal-correctionlineage','Pandeoriginallicenseand628crosswalk','Mappedgeologysourcepermissions']),
 dict(product='NRSC/Planetpixels,reviewpanels,privateannotationdata',decision='EXCLUDE',blockers=['Exact-productexternalsharingunresolved/restricted','Revieweridentities/privateformsnotforpublicrelease'])],source_links=['https://sentinels.copernicus.eu/documents/247904/690755/Sentinel_Data_Legal_Notice','https://developers.google.com/earth-engine/datasets/catalog/UCSB-CHG_CHIRPS_DAILY','https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MCD64A1','https://geodataindia.gov.in/terms_conditions'],release_gate='Manualrightsreview,completeprovenance,permittedsubsetlicense,PIIremoval,integrityandpublicationaudit;noDOIoruploadnow')
 save(ROOT/'original_release_readiness.json',release)
 # Existing NRSC source reuse at Mawmluh only, never an input to inference or automatic labels.
 try:
  from scripts.phase25_liss3_review import crop
  from src.phase25.liss3_evidence import metadata
  from scripts.phase25b_cached import tif
  import matplotlib
  matplotlib.use('Agg')
  import matplotlib.pyplot as plt
  import numpy as np
  maw=plan['sites'][0];dest=ROOT/'owner_private_nrsc';dest.mkdir();folders=[next(Path('outputs/phase25/datasets/nrsc-liss3-evidence-v1/raw/before').iterdir()),Path('outputs/phase25/datasets/core-nrsc-reference-v1/nrsc/raw/RA330DEC2024041844011100054PSANSTUCSRHTDF')];info=[];fig,axes=plt.subplots(1,2,figsize=(10,5),layout='constrained')
  for i,(folder,date) in enumerate(zip(folders,['2024-01-17','2024-12-30'])):
   meta=metadata(next(folder.glob('*.meta')));x,valid,inside,grid,cov=crop(folder,meta,maw['bounds']);tif(dest/(date+'.tif'),x,grid,['green','red','nir','swir']);info.append(dict(date=date,**cov,crs=grid.crs,affine=list(grid.affine),clear_ground=None,registration=None));axes[i].imshow(np.nan_to_num(np.moveaxis(np.clip(x[[2,1,0]]/.5,0,1),0,-1),nan=1),interpolation='nearest');axes[i].set_title(date+'; native24m FCC');axes[i].set(xlabel='Nativepixelcolumn',ylabel='Nativepixelrow')
  fig.suptitle('Mawmluh owner-private independent-sensor context\nCloud/registration/attributionUNKNOWN;fixed0-0.5stretch;externalsharingBLOCKED');fig.savefig(dest/'owner_only_pair.png',dpi=160);plt.close(fig);save(dest/'receipt.json',dict(site_id=maw['id'],dates=info,reference_labels=None,sharing='BLOCKED_PENDING_NRSC_EXACT_PRODUCT_CONFIRMATION'))
 except (OSError,ValueError,StopIteration) as exc:save(ROOT/'nrsc_reference_blocker.json',dict(reason=str(exc),reference_label=None))
 print(json.dumps(dict(blinded_sites=len(rows),historical_source_associations=len(associations),release='NOT_READY',labels=0)))
if __name__=='__main__':run()
