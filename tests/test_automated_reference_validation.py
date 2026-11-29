"""Synthetic contract fixtures and cached-receipt checks, never research ground truth."""
import numpy as np
import pytest
from scripts.automated_reference_validation import GATES,eligible,accuracy,references

def test_static_model_generated_or_unknown_evidence_cannot_be_accuracy():
 good={k:'PASS' for k in GATES};assert eligible(good)
 for key in GATES:
  r={**good,key:'UNKNOWN'};assert not eligible(r)
  with pytest.raises(ValueError,match='accuracy undefined'):accuracy(np.array([0]),np.array([0]),np.array([True]),r)
 assert not any(eligible(r) for r in references())

def test_synthetic_eligible_reference_metrics_with_ignore_mask_and_undefined_support():
 reference={k:'PASS' for k in GATES};p=np.array([1,1,0,0,1]);y=np.array([1,0,1,0,255]);valid=y!=255
 r=accuracy(p,y,valid,reference);assert r['confusion_matrix']==[[1,1],[1,1]] and r['f1']==.5 and r['iou']==pytest.approx(1/3)
 z=accuracy(np.array([0]),np.array([0]),np.array([True]),reference);assert z['recall'] is None and z['iou'] is None
 with pytest.raises(ValueError,match='Binary'):accuracy(p,y,np.ones(5,bool),reference)


def test_new_colocation_matches_frozen_cached_overlap_receipts():
 import csv
 from pathlib import Path
 from scripts.automated_reference_validation import OUT,COHORT
 path=OUT/'analysis/historical-footprint-sites.csv'
 if not path.exists():pytest.skip('Authorized private cache unavailable')
 with (COHORT/'method_comparison.csv').open(newline='') as f:old={(r['id'],r['mode'],r['weighting']):r for r in csv.DictReader(f)}
 with path.open(newline='') as f:rows=list(csv.DictReader(f))
 assert len(rows)==54
 for r in rows:
  frozen=old[(r['site_id'],r['mode'],r['weighting'])]
  assert float(r['candidate_inside_ha'])==pytest.approx(float(frozen['historical_context_candidate_ha']))
  assert float(r['candidate_ha'])==pytest.approx(float(frozen['candidate_ha']))
