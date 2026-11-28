// Author an empty independent-review workbook with the bundled artifact runtime.
import fs from 'node:fs/promises';import path from 'node:path';import {createRequire} from 'node:module';
const root=process.argv[2];if(!root||!process.env.CODEX_BUNDLED_NODE_MODULES)throw Error('Private review directory and bundled runtime required');
const require=createRequire(path.join(process.env.CODEX_BUNDLED_NODE_MODULES,'../package.json'));const {Workbook,SpreadsheetFile}=require('@oai/artifact-tool');
const input=JSON.parse(await fs.readFile(path.join(root,'workbook_input.json'),'utf8'));const wb=Workbook.create();
for(const name of ['Review A','Review B']){
 const s=wb.worksheets.add(name);s.showGridLines=false;
 s.getRange('A1:H2').merge();s.getRange('A1').values=[['INDEPENDENT HISTORICAL INTERPRETATION — UNKNOWN / NOT ADMITTED. Give each reviewer a separate EMPTY copy; no scores or labels supplied.']];
 s.getRange('A1:H2').format={fill:'#142C43',font:{color:'#FFFFFF',bold:true,size:13},wrapText:true};
 s.getRange('A3:H3').merge();s.getRange('A3').values=[['Use actual capture dates in Nov2023–Mar2024 / Nov2024–Mar2025. No decisions/identities prefilled. Excavation does not establish mining attribution.']];s.getRange('A3:H3').format.wrapText=true;
 const matrix=[input.fields,...input.rows.map(r=>input.fields.map(k=>r[k]??''))];s.getRange(`A5:X${matrix.length+4}`).values=matrix;s.getRange('A5:X5').format={fill:'#196C70',font:{bold:true,color:'#FFFFFF'},wrapText:true,rowHeight:60};
 s.getRange(`A6:X${matrix.length+4}`).format={font:{size:11},rowHeight:42,wrapText:true};s.getRange('A:X').format.columnWidth=22;s.getRange('F:F').format.columnWidth=45;s.getRange('B6:C100').setNumberFormat('0.000000');
 s.getRange(`J6:X${matrix.length+4}`).format.fill='#FFF4D4';s.getRange(`S6:S${matrix.length+4}`).dataValidation={rule:{type:'list',values:['excavation','other','uncertain']}};s.getRange(`U6:U${matrix.length+4}`).dataValidation={rule:{type:'list',values:['GOOD','LIMITED','UNUSABLE']}};s.getRange(`V6:V${matrix.length+4}`).dataValidation={rule:{type:'list',values:['HIGH','MEDIUM','LOW']}};s.freezePanes.freezeRows(5);
}
await wb.recalculate();console.log((await wb.inspect({kind:'region',sheetId:'Review A',range:'J5:X8',maxChars:1800,tableMaxRows:4,tableMaxCols:5})).ndjson);
const file=await SpreadsheetFile.exportXlsx(wb);await file.save(path.join(root,'reference_review_template.xlsx'));
const preview=await wb.render({sheetName:'Review A',range:'A1:H9',scale:1.2,format:'png'});await fs.writeFile(path.join(root,'workbook_preview.png'),new Uint8Array(await preview.arrayBuffer()));
console.log('Empty two-reviewer workbook exported');
