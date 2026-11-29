"""Conservative historical-lease screening and cached DEM/network exposure routing."""
import numpy as np
from shapely.geometry import Point,LineString
from shapely import STRtree
from pyproj import Transformer,Geod
from scripts.phase23a_linkage import trace,RES,SNAP_M,STATIONS

def lease_screen(geometry,leases,coverage=None):
 overlap=geometry.intersection(leases).area
 category='INSIDE_MAPPED_LEASE' if leases.covers(geometry) else 'BOUNDARY_INTERSECTION' if overlap>0 else 'OUTSIDE_MAPPED_LEASE' if coverage is not None and coverage.covers(geometry) else 'UNKNOWN_LEASE_COVERAGE'
 return dict(lease_screen=category,lease_overlap_m2=float(overlap),lease_validity='HISTORICAL_2022_CURRENT_VALIDITY_UNVERIFIED',regulatory_status='INVESTIGATION_ONLY_NOT_LEGALITY',positional_quality='UNKNOWN; geometric intersection not independently surveyed')

def path_to(start,end,nexts):
 path=[];node=start
 while node not in path and node in nexts and len(path)<1000:
  path.append(node)
  if node==end:return path
  node=nexts[node]
 return []

class Router:
 def __init__(self,dirs,grid,features,stations,protected=()):
  if dirs.shape!=(grid['rows'],grid['cols']) or not np.isin(dirs,[0,1,2,4,8,16,32,64,128,255]).all():raise ValueError('Native D8 grid/encoding mismatch')
  from shapely.geometry import shape
  from src.phase25.external_cohort import project
  self.dirs,self.grid=dirs,grid;self.to_utm=Transformer.from_crs(4326,32646,always_xy=True);self.to_geo=Transformer.from_crs(32646,4326,always_xy=True);self.geod=Geod(ellps='WGS84');self.protected=protected
  self.lines={int(f['properties']['GOID']):project(shape(f['geometry']),'EPSG:4326','EPSG:32646') for f in features};self.nexts={int(f['properties']['GOID']):int(f['properties']['NDOID']) for f in features};self.ids=list(self.lines);self.tree=STRtree(list(self.lines.values()));self.station_points={k:Point(*self.to_utm.transform(*s['coordinates'])) for k,s in stations.items()}
 def xy(self,r,c):return self.to_utm.transform(self.grid['west']+(c+.5)*RES,self.grid['north']-(r+.5)*RES)
 def oriented(self,node):
  line=self.lines[node];target=self.lines.get(self.nexts.get(node))
  if line.geom_type!='LineString' or target is None:return None
  a,b=Point(line.coords[0]).distance(target),Point(line.coords[-1]).distance(target)
  if abs(a-b)<1 or min(a,b)>180:return None
  return line if b<a else LineString(list(line.coords)[::-1])
 def route(self,geometry):
  pt=geometry.representative_point();lon,lat=self.to_geo.transform(pt.x,pt.y);r=int(np.floor((self.grid['north']-lat)/RES));c=int(np.floor((lon-self.grid['west'])/RES));empty=dict(connectivity='UNKNOWN',stations=[],hydrological_distances_m={},path_geometry=None,network_geometry=None)
  if not(0<=r<self.dirs.shape[0] and 0<=c<self.dirs.shape[1]):return dict(**empty,reason='OUTSIDE_CACHED_D8')
  def stop(r,c):
   p=Point(*self.xy(r,c));near=sorted([int(i) for i in self.tree.query(p.buffer(SNAP_M)) if self.lines[self.ids[int(i)]].distance(p)<=SNAP_M],key=lambda i:(self.lines[self.ids[i]].distance(p),self.ids[i]));return ('SNAPPED',near) if near else None
  status,path=trace(self.dirs,r,c,stop);coords=[self.xy(*rc) for rc in path]
  if any(g.intersects(Point(*xy)) for xy in coords for g in self.protected):return dict(**empty,reason='PATH_INTERSECTS_TEST_EXCLUSION')
  geo=[self.to_geo.transform(*xy) for xy in coords];distance=sum(self.geod.inv(*a,*b)[2] for a,b in zip(geo,geo[1:]))
  if not isinstance(status,tuple):return dict(**empty,reason=status,d8_path_m=distance)
  near=status[1];reach=self.ids[near[0]]
  if len(near)>1:return dict(**empty,reason='AMBIGUOUS_REACH_SNAP',d8_path_m=distance)
  hits=[];distances={};network=set();snap=Point(*coords[-1]);snapgap=self.lines[reach].distance(snap)
  for station,target in STATIONS.items():
   chain=path_to(reach,target,self.nexts)
   if not chain:continue
   network.update(chain);segments=[self.oriented(n) for n in chain]
   if any(line is None for line in segments):continue
   first=segments[0];last=segments[-1];start=first.project(snap);end=last.project(self.station_points[station]);along=end-start if len(chain)==1 else first.length-start+sum(x.length for x in segments[1:-1])+end
   if along<0:continue
   # Include actual inter-reach endpoint gaps; model uncertainty persists.
   gaps=sum(Point(a.coords[-1]).distance(Point(b.coords[0])) for a,b in zip(segments,segments[1:]))
   hits.append(station);distances[station]=round(distance+snapgap+along+gaps,2)
  return dict(connectivity='MODELLED_DOWNSTREAM' if hits else 'UNKNOWN',reason='DEM_NETWORK_EXPOSURE_NOT_VERIFIED_OUTFALL' if hits else 'NO_PROVABLE_STATION_PATH_OR_DIRECTION',stations=hits,hydrological_distances_m=distances,reach=reach,d8_path_m=round(distance,2),snap_gap_m=round(snapgap,2),path_geometry=dict(type='LineString',coordinates=geo) if len(geo)>1 else None,network_geometry=dict(type='MultiLineString',coordinates=[list(self.to_geo.itransform(self.lines[n].coords)) for n in sorted(network) if self.lines[n].geom_type=='LineString']))
