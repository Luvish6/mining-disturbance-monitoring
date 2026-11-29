"""Build an explicit public-only static allowlist; never copy the private public/ tree."""
import base64,csv,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/"frontend/demo-data"
LOCAL=ROOT/"frontend/public/local"
SOURCE=ROOT/"outputs/phase25/datasets/minechange-india-investigation-v3_1"

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def clean(x):
    if isinstance(x,dict):return {k:clean(v) for k,v in x.items() if k not in ("file","generated_from","dataset_path","reference_labels")}
    if isinstance(x,list):return [clean(v) for v in x]
    if isinstance(x,str) and (x.startswith("outputs/") or x.startswith("outputs\\")):return "Local source withheld; hash retained"
    return x

def build():
    if DEST.exists():raise ValueError("Existing public package: verify it; do not silently overwrite")
    DEST.mkdir();sources={}
    def put(name,data):
        p=DEST/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(clean(data),allow_nan=False,separators=(",",":")),encoding="utf-8")
    for name in ["overview","research","river","brahmani","india-candidates","india-screening"]:
        p=LOCAL/(name+".json");sources[p.relative_to(ROOT).as_posix()]=sha(p);d=json.loads(p.read_bytes())
        if name=="river":
            for st in d["river"]["stations"].values():
                for season in st["seasons"].values():season.pop("preview",None)
            d["pilot"].pop("preview",None)
        put("local/"+name+".json",d)
    p=LOCAL/"geo.json";g=json.loads(p.read_bytes());g["districts"]=[];g["aois"]=[];g["provenance"].pop("districts",None);g["provenance"].pop("aois",None);g["unavailable"].append("FAO district boundaries and private AOI footprints withheld from public demo")
    sources[p.relative_to(ROOT).as_posix()]=sha(p);put("local/geo.json",g)
    e=json.loads((LOCAL/"explorer.json").read_bytes());e["tiles"]=[t for t in e["tiles"] if t["split"] in ["train","validation"]];e["tile_files"]=[]
    for tile in e["tiles"]:
        name="explorer-tiles/"+tile["id"]+".json";put("local/"+name,tile);e["tile_files"].append(name)
    e["tiles"]=[];put("local/explorer.json",e)
    for site in ["gevra","bhubaneswari"]:
        p=LOCAL/"india-sites"/(site+".json");d=json.loads(p.read_bytes());sources[p.relative_to(ROOT).as_posix()]=sha(p)
        d["data"]["images"]={}
        for p in sorted((LOCAL/"india-sites"/site).glob("*.png")):
            # Explicit Phase15C Sentinel-only renders, not a recursive asset copy.
            if p.stem not in ["optical_before","optical_after","VV_before","VV_after","VH_before","VH_after","anomaly"]:continue
            d["data"]["images"][p.stem]="data:image/png;base64,"+base64.b64encode(p.read_bytes()).decode();sources[p.relative_to(ROOT).as_posix()]=sha(p)
        put("local/india-sites/"+site+".json",d)
    (DEST/"local/brahmani.csv").write_bytes((LOCAL/"brahmani.csv").read_bytes().replace(b"\r\n",b"\n"))
    (DEST/"local/india-candidates.csv").write_bytes((LOCAL/"india-candidates.csv").read_bytes().replace(b"\r\n",b"\n"))
    m=json.loads((SOURCE/"manifest.json").read_bytes());cfg=json.loads((SOURCE/"config.json").read_bytes());selected=[];groups=set()
    from rasterio.warp import transform
    for r in m["patches"]:
        if r["split"]!="train" or r["group_id"] in groups:continue
        groups.add(r["group_id"]);p=SOURCE/r["folder"]/"studio.json"
        expected=json.loads((SOURCE/"integrity.json").read_bytes())[p.relative_to(SOURCE).as_posix()]
        if sha(p)!=expected:raise ValueError("Private input integrity mismatch")
        d=json.loads(p.read_bytes())
        if d["source_sha256"]!=r["source_sha256"] or sha(ROOT/r["source_observations"])!=r["source_sha256"]:raise ValueError("TRAIN source identity changed")
        h,w=d["shape"];null=[[None]*w for _ in range(h)]
        # Only families whose values depend exclusively on Copernicus S1/S2.
        part=d["modes"]["pair"];part["contributions"]=part["contributions"][:3]+[null,null,null,null];part["competitors"]=[null,null,null]
        d={k:d[k] for k in ["id","split","group","crs","affine","bounds","shape","images","source_sha256","dates"]};d.update(modes={"pair":part},context={},status="UNKNOWN",operational_alerts=0,source_kind="PUBLIC_SENTINEL_ONLY_SUBSET",provenance={"notice":"Contains modified Copernicus Sentinel data 2023-2025; legacy original scene IDs incomplete, not certified. Geology, leases, context, follow-up, competitors, labels and model data withheld. Interactive subset scores are NOT the full archived methodology."})
        a,b,c,dd,ee,f=d["affine"];xs=[];ys=[]
        for row in range(h+1):
            for col in range(w+1):xs.append(a*col+b*row+c);ys.append(dd*col+ee*row+f)
        lon,lat=transform(d["crs"],"EPSG:4326",xs,ys);d["lonlat_grid"]=[[[lon[row*(w+1)+col],lat[row*(w+1)+col]] for col in range(w+1)] for row in range(h+1)]
        selected.append({k:d[k] for k in ["id","split","group"]});put("__experimental__/studio/"+d["id"]+".json",d);sources[p.relative_to(ROOT).as_posix()]=sha(p)
        if len(selected)==3:break
    config={k:cfg[k] for k in ["adaptive_weights","equal_weights","physical_weights","weight_interpretation"]}
    put("__experimental__/studio/snapshot.json",dict(patches=selected,config=config,datasets=[dict(id="development",label="Public Copernicus-only subset (3 TRAIN windows)",available=True)],excluded_sites=[],lithology_dictionary={},rgb_model_available=False,status="EXPLORATORY",operational_alerts=0,dataset_path="Public permitted subset; private dataset remains local"))
    put("__experimental__/studio-external/snapshot.json",dict(patches=[],config=config,datasets=[],lithology_dictionary={},rgb_model_available=False,status="EXPLORATORY",operational_alerts=0,dataset_path="External raw cohort withheld; aggregate comparison available"))
    contexts=list(csv.DictReader((ROOT/"docs/reports/research-strengthening/publication/context-comparison.csv").open(encoding="utf-8")))
    consistency=list(csv.DictReader((ROOT/"docs/reports/automated-external-validation/saved-consistency.csv").open(encoding="utf-8")))
    put("demo-results.json",dict(contexts=contexts,consistency=consistency,operational_alerts=0,accuracy=None,attenuation_promoted=False))
    assets={p.relative_to(DEST).as_posix():sha(p) for p in DEST.rglob("*") if p.is_file()}
    put("release.json",dict(kind="Public Research Demo",source_commit="262a56f3e7761b86c3a12833b4f79f0593fc0b47",assets=assets,sources=sources,excludes=["Planet","NRSC","NGDR","CoRE private geography","FAO GAUL boundaries","checkpoints","TEST","reviewer records","raw rasters"],attribution=["Contains modified Copernicus Sentinel data 2023-2025","Grill et al.2019, Mapping the world’s free-flowing rivers, CC BY4.0, doi:10.1038/s41586-019-1111-9","CHIRPS rainfall aggregates: Funk et al.2015, doi:10.1038/sdata.2015.66"],notice="Archived exploratory results; no operational alerts. Public interactive subset is not a new frozen research result. Data rights do not constitute independent scientific validation."))
    print("Public allowlist:",len(assets),"files;3 TRAIN windows; no private asset recursion")
if __name__=="__main__":build()
