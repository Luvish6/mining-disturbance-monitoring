import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {DATASET_RELEASE as d} from '../frontend/src/dataset-release.ts';
test('published dataset statistics and DOI citation are frozen',()=>{
 assert.equal(d.patches,82);assert.equal(d.train,70);assert.equal(d.validation,12);
 assert.equal(d.predictors,33);assert.equal(d.qualityFields,8);assert.equal(d.gridM,30);
 assert.equal(d.record,'https://doi.org/10.5281/zenodo.24655531');
 assert.equal(d.conceptDoi,'10.5281/zenodo.24655530');
 assert.deepEqual(d.creators,['Sanchit Vashisth','Luvish Ramchandani']);
 assert.match(d.download,/^https:\/\/zenodo.org\/records\/24655531\/files\/MineChange-India-v1.0.zip/);
 assert.equal(d.sha256,'a36e3128fb356d76b4d5131e8d2546cab953dac0349991a4396722d2ae79e3b8');
});
test('dataset component preserves uncertainty and static external links',()=>{
 const s=fs.readFileSync(new URL('../frontend/src/open-dataset.tsx',import.meta.url),'utf8');
 assert.match(s,/not verified mining ground truth/);assert.match(s,/80 legacy patches/);
 assert.match(s,/retrospective labels/);assert.match(s,/href=\{d.download\}/);
 assert.match(s,/<details>/);assert.doesNotMatch(s,/fetch\(|localStorage|dangerouslySetInnerHTML/);
});
