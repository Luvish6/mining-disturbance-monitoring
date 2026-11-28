import numpy as np
from scripts.external_context_evaluation import overlap,evaluate,stats

def test_undefined_empty_overlap_and_quantiles():
 a=np.zeros((3,3),bool);assert overlap(a,a)['jaccard'] is None
 assert stats(np.full((3,3),np.nan),~a)['median'] is None
 a[0,0]=True;assert overlap(a,a)['jaccard']==1

def test_zero_weight_preserves_spectral_prerequisites_and_four_cells():
 v=np.ones((7,3,3));p=dict(values=v,valid=np.ones((3,3),bool),competitors=np.zeros((3,3,3)))
 w=[0,1,1,1,1,1,1];z,m,r=evaluate(p,w,60);assert r['candidate_cells']==9
 v[0]=0;z,m,r=evaluate(p,w,60);assert r['candidate_cells']==0
 v[0]=1;p['valid'][:]=False;p['valid'][0,:]=True
 assert evaluate(p,w,60)[2]['candidate_cells']==0


def test_threshold_sweep_and_nonmutation():
 v=np.ones((7,4,4))*.8;p=dict(values=v,valid=np.ones((4,4),bool),competitors=np.zeros((3,4,4)));w=[1.]*7
 counts=[evaluate(p,w,t)[2]['candidate_cells'] for t in range(40,91,10)]
 assert counts==sorted(counts,reverse=True) and w==[1.]*7
 p['valid'][:]=False
 assert evaluate(p,w,40)[2]['valid_cells']==0
 assert evaluate(p,w,40)[2]['candidate_valid_pct'] is None
