import {ArrowUpRight, Download} from 'lucide-react';
import {DATASET_RELEASE as d} from './dataset-release';
import './open-dataset.css';

export function OpenDataset() {
  return <section className="open-dataset" aria-labelledby="open-dataset-heading">
    <div className="dataset-intro"><p className="dataset-eyebrow">OPEN DATASET / ZENODO / v{d.version}</p>
      <h2 id="open-dataset-heading">MineChange-India</h2>
      <p>Explore the data behind the research. Paired Sentinel observations, environmental context and transparent weak annotations from Meghalaya.</p>
      <div className="dataset-actions"><a className="dataset-download" href={d.download}><Download size={17} aria-hidden="true"/> Download dataset <span>19.46 MiB</span></a><a href={d.record} target="_blank" rel="noopener noreferrer">View Zenodo record <ArrowUpRight size={16} aria-hidden="true"/></a></div>
    </div>
    <div className="dataset-detail"><dl className="dataset-stats"><div><dt>Patches</dt><dd>{d.patches}<small>{d.train} TRAIN / {d.validation} VAL</small></dd></div><div><dt>Predictor channels</dt><dd>{d.predictors}<small>+ {d.qualityFields} QA fields</small></dd></div><div><dt>Grid</dt><dd>{d.gridM} m<small>Georeferenced</small></dd></div></dl>
      <p className="dataset-caution">Weak annotations, not verified mining ground truth. Mining attribution and independent mining accuracy remain unvalidated. TEST data and restricted imagery are excluded.</p>
      <details><summary>Citation, license &amp; provenance</summary><p className="dataset-citation">{d.citation}</p><p>{d.license}. Original scene IDs remain incomplete for 80 legacy patches. Later follow-up observations inform retrospective labels, not prospective early-warning accuracy. Coarse context does not become independent 30 m evidence.</p><p>Version DOI: <a href={d.record}>{d.doi}</a><br/>All versions: <a href={'https://doi.org/'+d.conceptDoi}>{d.conceptDoi}</a></p><p>ZIP SHA-256: <code>{d.sha256}</code></p></details>
    </div>
  </section>;
}
