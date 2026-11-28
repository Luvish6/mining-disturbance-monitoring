import json,struct
from pathlib import Path
import numpy as np
import pytest
from shapely.geometry import box,Point
from shapely import to_wkb
from src.phase25.external_cohort import aoi,separated,gpkg_geometry
from scripts.external_cohort_acquire import validate
from scripts.external_cohort_build import files,ROOT
from rasterio.io import MemoryFile
from affine import Affine

def test_projected30m_grid_and_full_footprint_guard():
 r,g=aoi(91.714558594,25.256268103);assert r['shape']==[64,64] and r['crs']=='EPSG:32646'
 assert r['bounds'][2]-r['bounds'][0]==1920 and r['affine'][0]==30
 assert not separated(g, g.buffer(1),[])
 assert not separated(g,box(0,0,1,1),[g.buffer(1)])
 assert separated(g,box(0,0,1,1),[])

def test_geopackage_header_no_test_dependency():
 geom=box(91,25,92,26);data=b'GP'+bytes([0,1])+struct.pack('<i',4326)+to_wkb(geom)
 assert gpkg_geometry(data).equals(geom)
 with pytest.raises(ValueError):gpkg_geometry(b'XX'+data[2:])
 with pytest.raises(ValueError):gpkg_geometry(data[:4]+struct.pack('<i',3857)+data[8:])

def raster_bytes(names,values):
 with MemoryFile() as m:
  with m.open(driver='GTiff',width=2,height=2,count=len(names),dtype='float32',crs='EPSG:32646',transform=Affine(30,0,400000,0,-30,2800000)) as ds:
   ds.write(np.asarray(values,dtype='float32'));ds.descriptions=tuple(names)
  return m.read()

def test_order_mask_units_and_grid_fail_closed():
 row=dict(shape=[2,2],crs='EPSG:32646',affine=[30,0,400000,0,-30,2800000]);names=['before_NDVI','before_sar_count'];a=np.stack([np.ones((2,2))*.5,np.ones((2,2))*2]);a[0,0,0]=-9999
 raw=raster_bytes(names,a);v=validate(raw,row,names);assert np.isnan(v['before_NDVI'][0,0])
 with pytest.raises(ValueError):validate(raw,row,list(reversed(names)))
 with pytest.raises(ValueError):validate(raw,{**row,'shape':[3,2]},names)
 a[0]=2
 with pytest.raises(ValueError):validate(raster_bytes(names,a),row,names)

def test_external_missing_or_corrupt_never_fallback(tmp_path):
 assert files(tmp_path)==({},False)
 p=tmp_path/ROOT;p.mkdir(parents=True);(p/'manifest.json').write_text('{}');(p/'integrity.json').write_text(json.dumps({'manifest.json':'bad'}))
 with pytest.raises(ValueError):files(tmp_path)
