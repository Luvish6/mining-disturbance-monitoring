import numpy as np
import pytest
from shapely.geometry import box,Point,LineString
from src.phase25.investigation_linkage import lease_screen,path_to,Router
from scripts.final_investigation import files

def test_lease_absence_is_unknown_without_complete_coverage():
 g=box(0,0,1,1);lease=box(2,2,3,3)
 assert lease_screen(g,lease)['lease_screen']=='UNKNOWN_LEASE_COVERAGE'
 assert lease_screen(g,lease,box(-1,-1,4,4))['lease_screen']=='OUTSIDE_MAPPED_LEASE'
 assert lease_screen(g,box(-1,-1,2,2))['lease_screen']=='INSIDE_MAPPED_LEASE'
 assert lease_screen(g,box(.5,.5,2,2))['lease_screen']=='BOUNDARY_INTERSECTION'
 assert 'NOT_LEGALITY' in lease_screen(g,lease)['regulatory_status']

def test_network_cycles_missing_links_and_no_proximity_substitution():
 assert path_to(1,3,{1:2,2:3,3:0})==[1,2,3]
 assert path_to(1,3,{1:2,2:1})==[]
 assert path_to(1,3,{1:2})==[]

def test_router_fails_closed_for_encoding_and_outside_cache():
 with pytest.raises(ValueError):Router(np.array([[3]]),dict(rows=1,cols=1),[],{})
 r=Router(np.array([[0]]),dict(rows=1,cols=1,west=91,north=26),[],{})
 assert r.route(Point(400000,2700000))['connectivity']=='UNKNOWN'

def test_missing_final_package_is_unavailable(tmp_path):
 assert files(tmp_path)=={}

def test_cached_current_review_summary_not_unverified_accuracy():
 from scripts.phase23_dashboard_data import build
 p=build()['review'];assert p['reviews_returned']==2 and p['complete_pairs']==29
 assert p['admitted_labels']==0 and abs(p['kappa']-.25641025641025644)<1e-12


def test_downstream_line_orientation_and_missing_direction():
 r=object.__new__(Router);r.lines={1:LineString([(10,0),(0,0)]),2:LineString([(10,0),(20,0)])};r.nexts={1:2,2:0}
 assert list(r.oriented(1).coords)==[(0.,0.),(10.,0.)]
 assert r.oriented(2) is None

def test_changed_final_artifact_withdrawn(tmp_path):
 import json
 from scripts.final_investigation import OUT
 p=tmp_path/OUT;p.mkdir(parents=True);(p/'snapshot.json').write_text('{}');(p/'integrity.json').write_text(json.dumps({'snapshot.json':'bad'}))
 with pytest.raises(ValueError,match='cache changed'):files(tmp_path)
