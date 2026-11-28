import json,zipfile,xml.etree.ElementTree as E
from pathlib import Path
import numpy as np
import pytest
from shapely.geometry import box,mapping
from src.phase25.core_reference import validated_points,guarded_geometry,save,catalogue
from src.phase25.acquisition import MeteredHttp,BudgetStop

def test_point_identity_and_duplicates():
 f={'id':'a','type':'Feature','geometry':{'type':'Point','coordinates':[92,25]},'properties':{'state':'meghalaya'}}
 rows,n=validated_points([f,f]);assert n==1 and len(rows)==2 and rows[0]['properties']==f['properties']
 with pytest.raises(ValueError):validated_points([{**f,'geometry':{'type':'Point','coordinates':[200,25]}}])

def test_no_protected_reference_window():
 from pyproj import Transformer
 from src.phase25.core_reference import transform
 g=mapping(box(92,25,92.01,25.01));project=Transformer.from_crs(4326,32646,always_xy=True).transform;protected=transform(project,box(92,25,92.01,25.01))
 assert not guarded_geometry(g,[('test',protected)])
 assert guarded_geometry(mapping(box(93,26,93.01,26.01)),[('test',protected)])

def test_immutable_receipt(tmp_path):
 p=tmp_path/'x.json';save(p,{'v':1});save(p,{'v':1})
 with pytest.raises(ValueError):save(p,{'v':2})

def test_cap_includes_failed_and_pending(tmp_path):
 p=tmp_path/'ledger.jsonl';p.write_text(json.dumps(dict(state='PENDING',reserved_bytes=10,response_bytes=0))+'\n')
 meter=MeteredHttp(p,max_requests=1,max_bytes=10,response_cap=10)
 with pytest.raises(BudgetStop):meter.request('https://earthengine.googleapis.com/v1/test')
 assert meter.summary()['requests']==1 and meter.charged_bytes()==10

def test_no_label_promotion_or_spectral_invention():
 from src.phase25.liss3_evidence import indices,reflectance
 a=np.ones((4,3,3),dtype='uint16')*2000;x,v=reflectance(a,np.ones_like(a,bool),{'ScaleFactor':'.0001','ValidRange':'0-10000'})
 ix=indices(x);assert 'BSI' not in ix and 'B2' not in ix and np.allclose(ix['NDVI'],0)

@pytest.mark.parametrize('target',['worksheets/sheet1.xml','/xl/worksheets/sheet1.xml'])
def test_catalogue_hyperlink_vs_example_preserved(tmp_path,target):
 p=tmp_path/'c.xlsx';ns='http://schemas.openxmlformats.org/spreadsheetml/2006/main';rels='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
 with zipfile.ZipFile(p,'w') as z:
  z.writestr('xl/workbook.xml',f'<workbook xmlns="{ns}" xmlns:r="{rels}"><sheets><sheet name="Datasets" r:id="r1"/></sheets></workbook>');z.writestr('xl/_rels/workbook.xml.rels',f'<Relationships><Relationship Id="r1" Target="{target}"/></Relationships>')
  z.writestr('xl/worksheets/sheet1.xml',f'<worksheet xmlns="{ns}" xmlns:r="{rels}"><sheetData><row><c r="A1" t="inlineStr"><is><t>code-path</t></is></c></row></sheetData><hyperlinks><hyperlink ref="A1" r:id="link"/></hyperlinks></worksheet>');z.writestr('xl/worksheets/_rels/sheet1.xml.rels','<Relationships><Relationship Id="link" Target="different-hyperlink"/></Relationships>')
 row=catalogue(p)['Datasets'][0]['A1'];assert row['value']=='code-path' and row['hyperlink']=='different-hyperlink'
