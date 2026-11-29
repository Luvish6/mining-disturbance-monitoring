"""Read-only reference metadata audit and saved-statistic presentation. No scoring."""
import argparse
import csv
import hashlib
import json
import sqlite3
from collections import Counter
from pathlib import Path

DOC = Path("docs/reports/historical-reference-validation")
OUT = Path("outputs/phase25/qa/historical-reference-validation-v2")
META = Path("outputs/phase25/receipts/literature-validation-v1")
CACHE = Path("outputs/phase15a_tropical_validation")
EXPECTED = {"validation_points.gpkg": "bf2534a012a419d33e20eb42089fa682532ab001def8baa7c1d64cbef68f0a5f", "validation_polygons.gpkg": "9c34bcb9bc6780430bb54286c6ab2250ee3250a1d39d763f835ce4259778ecba"}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_reference_counts():
    for name, expected in EXPECTED.items():
        if sha(CACHE/name) != expected:
            raise ValueError("Released reference hash mismatch")
    with sqlite3.connect("file:"+(CACHE/"validation_points.gpkg").as_posix()+"?mode=ro", uri=True) as c:
        rows = c.execute('select iso_a3,"2016","2017","2018","2019","2020","2021","2022","2023","2024" from validation_points_for_publish').fetchall()
        assert c.execute("select srs_id from gpkg_contents").fetchone()[0] == 4326
    if any(v not in (0, 1) for r in rows for v in r[1:]):
        raise ValueError("Unsupported annual label")
    result = []
    for scope in ("global", "IND"):
        subset = [r for r in rows if scope == "global" or r[0] == scope]
        for before, after in ((2016, 2024), (2023, 2024)):
            counts = Counter((r[before-2015], r[after-2015]) for r in subset)
            result.append(dict(scope=scope, before_year=before, after_year=after, points=len(subset), countries=len({r[0] for r in subset}), stable_absent=counts[0, 0], stable_present=counts[1, 1], absent_to_present=counts[0, 1], present_to_absent=counts[1, 0], interpretation="annual point presence, NOT qualified change-area truth"))
    return result


def eligible(row):
    # No silent promotion from a static or author-pending row.
    return row["historical_decision"] == "QUALIFIED_CHANGE"


def write_csv(path, rows):
    with Path(path).open("x", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


def saved_statistics():
    x = json.loads(Path("docs/reports/phase22x-summary.json").read_bytes())
    r = json.loads(Path("docs/reports/phase22r-summary.json").read_bytes())
    h = x["products_H1"]; d = x["density"]["overall"]
    return [
        dict(test="22R forest-loss overlap", value=r["H1_recent_loss"]["fraction"], low=r["H1_recent_loss"]["wilson95"][0], high=r["H1_recent_loss"]["wilson95"][1], units="cluster fraction", support="1/18 clusters; four earlier coverage-selected AOIs", meaning="independent product agreement, not mining accuracy"),
        dict(test="22X forest-loss overlap", value=h["fraction"], low=h["wilson95"][0], high=h["wilson95"][1], units="cluster fraction", support="69/174 clusters; systematic20AOIs", meaning="independent product agreement, not mining accuracy"),
        dict(test="22X disturbance density", value=d["mean"], low=d["ci95"][0], high=d["ci95"][1], units="candidate ha/100 eligible ha", support="20 AOI bootstrap units", meaning="landscape disturbance density, not accuracy"),
        dict(test="22X SAR dVH", value=x["sar_dvh"]["mean_cluster_minus_background_db"], low=None, high=None, units="dB", support="174 clusters/18AOIs; all18 negative direction", meaning="cross-sensor corroboration; descriptive translation p=0.00009999"),
        dict(test="22X SAR dVV", value=x["sar_dvv"]["mean_cluster_minus_background_db"], low=None, high=None, units="dB", support="174 clusters/18AOIs", meaning="cross-sensor corroboration; not mining attribution")]


def figures(rows, stats):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size":9,"pdf.fonttype":42,"svg.fonttype":"none"})
    fig, ax = plt.subplots(figsize=(8,4.5)); ax.axis("off")
    lines = ["HISTORICAL REFERENCE GATES", "Dated independent change + verified non-mining controls", "Georeferenced geometry + lawful reuse + usable observations", "Unexposed spatial groups + frozen method and site manifest", "", "Current qualified historical cohort: 0 sites / 0 pixels", "Mining-change accuracy: UNDEFINED (not zero)", "Static footprints / point transitions / sensor agreement stay separate"]
    for i, line in enumerate(lines): ax.text(.5,.95-i*.115,line,ha="center",va="center",fontsize=12 if i in (0,5,6) else 10,color="#a04c2a" if i==6 else "#23474c",weight="bold" if i in (0,5,6) else "normal")
    fig.tight_layout();fig.savefig(OUT/"reference-gates.pdf");fig.savefig(OUT/"reference-gates.png",dpi=300);plt.close(fig)
    fig, axs = plt.subplots(1,2,figsize=(8,3.5));fig.subplots_adjust(left=.12,right=.98,bottom=.29,top=.88,wspace=.5)
    for i, row in enumerate(stats[:2]):
        axs[0].errorbar(row["value"]*100,i,xerr=[[100*(row["value"]-row["low"])],[100*(row["high"]-row["value"])]],fmt="o",capsize=4,color="#286268")
    axs[0].set(yticks=[0,1],yticklabels=["22R: 1/18","22X: 69/174"],xlim=(0,100),xlabel="Forest-loss overlap (%)",title="Distinct cohorts, Wilson intervals")
    z=stats[2];axs[1].errorbar(z["value"],0,xerr=[[z["value"]-z["low"]],[z["high"]-z["value"]]],fmt="o",capsize=4,color="#a04c2a");axs[1].set(xlim=(0,2.5),yticks=[],xlabel="Candidate ha / 100 eligible ha",title="22X: 20-AOI bootstrap interval")
    fig.text(.5,.12,"Saved results only. Cohorts differ: no improvement comparison is implied.",ha="center",fontsize=9)
    fig.text(.5,.05,"Disturbance/product consistency does not verify mining attribution or classification accuracy.",ha="center",fontsize=9)
    fig.savefig(OUT/"saved-statistical-evidence.pdf");fig.savefig(OUT/"saved-statistical-evidence.png",dpi=300);plt.close(fig)


def build():
    if OUT.exists():
        raise FileExistsError("Preserve existing audit")
    rows = list(csv.DictReader((DOC/"reference-eligibility.csv").open(encoding="utf-8")))
    if any(eligible(r) for r in rows):
        raise ValueError("Qualified references require a separately frozen scoring manifest")
    counts=read_reference_counts();stats=saved_statistics();OUT.mkdir(parents=True)
    write_csv(OUT/"annual-point-counts.csv",counts);write_csv(OUT/"saved-statistics.csv",stats)
    result=dict(status="NO_GO_HISTORICAL_CHANGE_SCORING",qualified_sites=0,qualified_positive_polygons=0,qualified_negative_polygons=0,precision=None,recall=None,f1=None,iou=None,confusion_matrix=None,coverage=None,spatial_group_uncertainty=None,test_access=False,new_gee_requests=0,scoring_rerun=False,new_statistical_test=False,training=False,operational_alerts=0,reference_point_counts=counts)
    (OUT/"results.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    figures(rows,stats)
    inputs=[CACHE/n for n in EXPECTED]+[DOC/"reference-eligibility.csv",Path("docs/reports/phase22x-summary.json"),Path("docs/reports/phase22r-summary.json")]+[p for p in META.iterdir() if p.is_file()]
    receipt=dict(inputs={p.as_posix():sha(p) for p in inputs},outputs={p.name:sha(p) for p in OUT.iterdir() if p.is_file()},network_payloads="metadata only, source receipt separate; builder offline")
    (OUT/"receipt.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
    print("Historical eligibility blocked; saved statistics presented without rerunning experiments")


def verify():
    r=json.loads((OUT/"receipt.json").read_bytes())
    for name, expected in r["inputs"].items():
        if sha(name)!=expected:raise ValueError("Input integrity mismatch")
    for name, expected in r["outputs"].items():
        if sha(OUT/name)!=expected:raise ValueError("Output integrity mismatch")
    print("Historical validation source/output integrity PASS")


if __name__ == "__main__":
    p=argparse.ArgumentParser();p.add_argument("--verify",action="store_true");a=p.parse_args();verify() if a.verify else build()
