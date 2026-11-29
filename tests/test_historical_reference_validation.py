import ast
import csv
import json
from pathlib import Path
import pytest
from scripts import historical_reference_validation as h


def test_historical_point_counts_are_not_area_labels():
    rows=h.read_reference_counts()
    global_row=next(r for r in rows if r["scope"]=="global" and r["before_year"]==2016)
    india=next(r for r in rows if r["scope"]=="IND" and r["before_year"]==2023)
    assert global_row["points"]==200 and global_row["absent_to_present"]==13
    assert india["points"]==14 and india["absent_to_present"]==0
    assert all(sum(r[k] for k in ["stable_absent","stable_present","absent_to_present","present_to_absent"])==r["points"] for r in rows)


@pytest.mark.parametrize("decision",["STATIC_ONLY","POINT_TRANSITIONS_PENDING","AUTHOR_FILES_REQUIRED","QA_AND_GROUP_BLOCKED","RGB_BENCHMARK_ONLY"])
def test_ineligible_source_cannot_be_promoted(decision):
    assert not h.eligible({"historical_decision":decision})


def test_no_scoring_training_or_acquisition_imports():
    t=ast.parse(Path(h.__file__).read_text(encoding="utf-8"))
    imports=[n.module or "" for n in ast.walk(t) if isinstance(n,ast.ImportFrom)]
    imports += [a.name for n in ast.walk(t) if isinstance(n,ast.Import) for a in n.names]
    assert not any(x.startswith(("torch","sklearn","rasterio","ee","requests","urllib")) for x in imports)


def test_published_result_preserves_undefined_accuracy():
    d=json.loads((h.DOC/"results.json").read_bytes())
    assert all(d[k] is None for k in ["precision","recall","f1","iou","confusion_matrix","coverage","spatial_group_uncertainty"])
    assert d["qualified_sites"]==0 and not d["test_access"] and not d["scoring_rerun"]
    assert not d["training"] and d["new_gee_requests"]==0


def test_saved_statistics_and_source_integrity():
    rows=h.saved_statistics()
    assert rows[0]["value"]==pytest.approx(1/18)
    assert rows[1]["value"]==pytest.approx(69/174)
    assert rows[2]["support"]=="20 AOI bootstrap units"
    h.verify()


def test_all_eligibility_rows_keep_exact_blocker():
    rows=list(csv.DictReader((h.DOC/"reference-eligibility.csv").open(encoding="utf-8")))
    assert len(rows)==14
    assert all(r["exact_blocker"] and r["url"].startswith("https://") and not h.eligible(r) for r in rows)
