import ast
from pathlib import Path
import pytest
from scripts import research_strengthening_publication as p


def test_pinned_areas_and_support():
    contexts, reliability, case, diagnostics = p.tables()
    pair = p.one(contexts, context="agriculture_context", mode="pair")
    assert pair["adaptive_ha"] == 145.53
    assert pair["attenuation_ha"] == 84.24
    assert p.one(contexts, context="mining_context", mode="pair")["attenuation_ha"] == 67.05
    assert len(contexts) == 8 and len(reliability) == 4
    assert all(r["common_valid_cells"] <= r["baseline_valid_cells"] for r in reliability)
    assert all(r["valid_cells"] == 4096 for r in case)
    assert diagnostics["cells"] == 594


def test_mismatched_support_rejected():
    with pytest.raises(ValueError, match="support"):
        p.compare(dict(baseline_valid_cells=10, method_valid_cells=10),
                  dict(baseline_valid_cells=10, method_valid_cells=9))


def test_presentation_only_imports():
    tree = ast.parse(Path(p.__file__).read_text(encoding="utf-8"))
    imports = [n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)]
    imports += [a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names]
    assert not any(x.startswith(("rasterio", "torch", "requests", "ee", "sklearn")) for x in imports)


def test_saved_publication_integrity():
    p.verify()
