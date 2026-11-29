"""Publication material from commit-pinned aggregate tables only. No research replay."""
import argparse,csv,hashlib,io,json,shutil,subprocess
from pathlib import Path

COMMIT='9d10c29d237a23e0399ec8589f0e27951c0f2e40'
DOC=Path('docs/reports/research-strengthening')
OUT=Path('outputs/phase25/qa/research-strengthening-publication-v2')
PRIVATE=Path('outputs/phase25/experiments/research-strengthening-v1/presentation')
SOURCES=[(DOC/name).as_posix() for name in ['support-and-area.csv','site-comparison.csv','frozen-protocol.json','results.json','benchmark-eligibility.csv','water-source-eligibility.csv','water-qualification.json']]+['docs/reports/external-context-evaluation/temporal-diagnostics.csv']


def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def pinned(path):
    path=Path(path).as_posix()
    raw=subprocess.check_output(['git','show',COMMIT+':'+path])
    if Path(path).read_bytes().replace(b'\r\n',b'\n')!=raw.replace(b'\r\n',b'\n'):raise ValueError('Saved source differs from pinned experiment: '+path)
    return raw


def records(path):return list(csv.DictReader(io.StringIO(pinned(path).decode('utf-8-sig'))))


def one(rows,**keys):
    found=[r for r in rows if all(str(r[k])==str(v) for k,v in keys.items())]
    if len(found)!=1:raise ValueError('Ambiguous saved row: '+str(keys))
    return found[0]


def compare(b,a):
    for key in ['baseline_valid_cells','method_valid_cells']:
        if int(b[key])!=int(a[key]) or int(a[key])!=int(a['baseline_valid_cells']):raise ValueError('Identical full support required')
    baseline=float(b['native_candidate_ha']);area=float(a['native_candidate_ha'])
    return dict(valid_cells=int(b['method_valid_cells']),adaptive_ha=baseline,attenuation_ha=area,adaptive_valid_pct=float(b['native_candidate_valid_pct']),attenuation_valid_pct=float(a['native_candidate_valid_pct']),candidate_area_reduction_pct=100*(1-area/baseline) if baseline else None,candidate_area_retention_pct=100*area/baseline if baseline else None)


def tables():
    rows=records(str(DOC/'support-and-area.csv'));sites=records(str(DOC/'site-comparison.csv'));contexts=[];reliability=[];case=[]
    for context in ['agriculture_context','mining_context','built_context','stable_hypothesis']:
        for mode in ['pair','retrospective']:
            key=dict(cohort='external',context=context,mode=mode,threshold=60)
            b=one(rows,method='adaptive',**key);a=one(rows,method='agriculture',**key);q=one(rows,method='reliability',**key)
            contexts.append(dict(context=context,mode=mode,**compare(b,a)))
            if context in ['agriculture_context','mining_context']:
                if b['all_method_common_cells']!=q['all_method_common_cells']:raise ValueError('Reliability common support differs')
                reliability.append(dict(context=context,mode=mode,baseline_valid_cells=int(b['method_valid_cells']),retained_valid_cells=int(q['method_valid_cells']),coverage_retained_pct=float(q['coverage_retained_pct']),coverage_lost_pct=100-float(q['coverage_retained_pct']),common_valid_cells=int(q['all_method_common_cells']),common_adaptive_candidate_pct=float(b['common_candidate_valid_pct']),common_reliability_candidate_pct=float(q['common_candidate_valid_pct'])))
    for mode in ['pair','retrospective']:
        b=one(sites,id='kmc_2f44e62637f5',mode=mode,method='adaptive',threshold=60);a=one(sites,id='kmc_2f44e62637f5',mode=mode,method='agriculture',threshold=60)
        if b['baseline_valid_cells']!=a['method_valid_cells'] or a['baseline_valid_cells']!=a['method_valid_cells']:raise ValueError('Case support differs')
        x,y=float(b['full_candidate_ha']),float(a['full_candidate_ha']);case.append(dict(site_id=b['id'],mode=mode,valid_cells=int(a['method_valid_cells']),adaptive_ha=x,attenuation_ha=y,candidate_area_reduction_pct=100*(1-y/x)))
    diagnostic=one(records(SOURCES[-1]),id='kmc_2f44e62637f5',support='pair_adaptive60_candidates')
    diag={k:float(diagnostic[k]) for k in ['cells','follow_ndvi_recovery_fraction','follow_bsi_above_before_fraction','worldcover2021_crop_fraction']}
    return contexts,reliability,case,diag


def csvfile(path,rows):
    with path.open('x',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def styles():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8.5,'axes.titlesize':10,'axes.labelsize':9,'xtick.labelsize':8,'ytick.labelsize':8,'legend.fontsize':8,'pdf.fonttype':42,'ps.fonttype':42,'svg.fonttype':'none','axes.spines.top':False,'axes.spines.right':False})
    return plt


def finish(fig,name,out,pages):
    for ext in ['pdf','svg','png']:fig.savefig(out/(name+'.'+ext),dpi=400,facecolor='white')
    pages.savefig(fig);styles().close(fig)


def render(contexts,reliability,case,diag,out):
    import numpy as np
    from matplotlib.backends.backend_pdf import PdfPages
    from matplotlib.patches import FancyBboxPatch,FancyArrowPatch
    plt=styles();blue='#28656c';orange='#b6673e';gray='#d8dedd';ink='#20363c'
    with PdfPages(out.parent/'publication-figures.pdf') as pages:
        fig,axs=plt.subplots(1,2,figsize=(7,3.7));fig.subplots_adjust(left=.09,right=.98,bottom=.23,top=.82,wspace=.34)
        for ax,context,title in zip(axs,['agriculture_context','mining_context'],['(a) Agricultural sampling context','(b) Mining sampling context']):
            rr=[one(contexts,context=context,mode=m) for m in ['pair','retrospective']];xx=np.arange(2)
            for key,offset,color,label in [('adaptive_ha',-.18,blue,'Original adaptive'),('attenuation_ha',.18,orange,'Experimental attenuation')]:
                bars=ax.bar(xx+offset,[r[key] for r in rr],width=.34,color=color,label=label)
                ax.bar_label(bars,labels=[f'{r[key]:.2f}' for r in rr],padding=3,fontsize=8)
            ax.set(title=title,xticks=xx,xticklabels=['Pair-only','Retrospective'],ylabel='Candidate area (ha)',ylim=(0,175 if 'agriculture' in context else 90));ax.grid(axis='y',alpha=.16);ax.set_axisbelow(True)
        fig.legend(*axs[0].get_legend_handles_labels(),loc='upper center',bbox_to_anchor=(.5,.985),ncol=2,frameon=False)
        fig.text(.5,.105,'Identical full valid support within each context and timing; threshold 60, minimum 4 cells.',ha='center',fontsize=8)
        fig.text(.5,.045,'Exposed contexts, not reference classes. Exploratory; not promoted. Mining accuracy undefined.',ha='center',fontsize=7.6,color=ink)
        finish(fig,'fig1_adaptive_vs_attenuation',out,pages)
        fig,axs=plt.subplots(1,2,figsize=(7,4));fig.subplots_adjust(left=.18,right=.98,bottom=.30,top=.88,wspace=.5)
        labels=['Agriculture / pair','Agriculture / retro.','Mining / pair','Mining / retro.'];ret=[r['coverage_retained_pct'] for r in reliability];yy=np.arange(4)
        axs[0].barh(yy,ret,color=blue,label='Retained');axs[0].barh(yy,[100-v for v in ret],left=ret,color=gray,hatch='///',edgecolor='white',label='Abstained')
        for i,v in enumerate(ret):axs[0].text(min(v+2,78),i,f'{v:.2f}%',va='center',fontsize=8)
        axs[0].set(yticks=yy,yticklabels=labels,xlim=(0,100),xlabel='Original valid support (%)',title='(a) Count-reliability coverage');axs[0].invert_yaxis();axs[0].legend(loc='lower center',bbox_to_anchor=(.5,-.40),ncol=2,frameon=False)
        rr=[r for r in reliability if r['context']=='agriculture_context'];xx=np.arange(2)
        for key,offset,col,label in [('common_adaptive_candidate_pct',-.18,blue,'Original adaptive'),('common_reliability_candidate_pct',.18,orange,'Reliability variant')]:
            bars=axs[1].bar(xx+offset,[r[key] for r in rr],width=.34,color=col,label=label);axs[1].bar_label(bars,labels=[f'{r[key]:.2f}' for r in rr],padding=3,fontsize=8)
        axs[1].set(xticks=xx,xticklabels=['Pair-only','Retrospective'],ylabel='Candidate / common valid area (%)',ylim=(0,14),title='(b) Agriculture: matched support');axs[1].legend(loc='lower center',bbox_to_anchor=(.5,-.40),frameon=False,fontsize=7)
        fig.text(.5,.035,'Smaller total area is confounded by abstention; no consistent matched-support advantage.',ha='center',fontsize=7.6)
        finish(fig,'fig2_reliability_coverage',out,pages)
        fig,ax=plt.subplots(figsize=(7,3.5));fig.subplots_adjust(left=.1,right=.98,bottom=.26,top=.87);xx=np.arange(2)
        for key,offset,col,label in [('adaptive_ha',-.18,blue,'Original adaptive'),('attenuation_ha',.18,orange,'Experimental attenuation')]:
            bars=ax.bar(xx+offset,[r[key] for r in case],width=.34,color=col,label=label);ax.bar_label(bars,labels=[f'{r[key]:.2f} ha' for r in case],padding=4,fontsize=9)
        ax.set(xticks=xx,xticklabels=['Pair-only','Retrospective'],ylabel='Candidate area (ha)',ylim=(0,65),title='Maharashtra agricultural context: kmc_2f44e62637f5');ax.legend(frameon=False,loc='upper right');ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
        fig.text(.5,.13,f"On the fixed 594 baseline candidate pixels: {100*diag['follow_ndvi_recovery_fraction']:.2f}% show NDVI recovery;",ha='center',fontsize=8)
        fig.text(.5,.075,f"{100*diag['follow_bsi_above_before_fraction']:.2f}% retain BSI above the before season. Recovery and exposure can coexist.",ha='center',fontsize=8)
        fig.text(.5,.025,'4,096 identical valid cells per method; context is not verified agriculture or a mining-free label.',ha='center',fontsize=7.5)
        finish(fig,'fig3_maharashtra',out,pages)
        fig,ax=plt.subplots(figsize=(7,4.8));fig.subplots_adjust(left=.015,right=.985,bottom=.06,top=.94);ax.set(xlim=(0,10),ylim=(0,7));ax.axis('off')
        def box(x,y,w,h,text,color='#eef4f1',edge=blue):
            ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.10,rounding_size=0.05',facecolor=color,edgecolor=edge,linewidth=.9));ax.text(x+w/2,y+h/2,text,ha='center',va='center',fontsize=8,color=ink)
        def arrow(a,b,dashed=False):ax.add_patch(FancyArrowPatch(a,b,arrowstyle='-|>',mutation_scale=9,color='#536a6c',linewidth=.9,linestyle='--' if dashed else '-'))
        box(.2,5.9,3,.8,'TRAIN only: 70 patches / 17 groups\nFixed q90 support summaries\nNo evaluation fitting')
        box(.2,4.1,3,1,'Saved original adaptive score S\nSpectral prerequisites / masks\nFrozen baseline unchanged')
        box(3.9,4.8,2.8,1,'Pair-only attenuation\nA = C G;  S′ = S(1 − A)\nNo follow-up influence')
        box(3.9,2.9,2.8,1,'Retrospective attenuation\nA = C(G + R + 1 − P) / 3\nExplicit later observations')
        box(.2,1.3,3,1,'Optional count reliability\nTRAIN-normalized counts\nMass < 0.6 → abstain')
        box(7.4,4,2.3,1.4,'Saved-table comparison\nFull matched support\nReduced common support\nNo threshold selection')
        box(7.4,.4,2.3,1.15,'Evidence gates unresolved\nMining accuracy and river\nassociation undefined\nNO PROMOTION',color='#faf0e8',edge=orange)
        box(3.9,1.55,2.8,.65,'2025/26 follow-up\nRetrospective only',color='#faf0e8',edge=orange)
        arrow((3.2,6.3),(5,5.8));arrow((1.7,5.9),(1.7,5.1));arrow((3.2,4.9),(3.9,5.3));arrow((3.2,4.3),(3.9,3.4));arrow((6.7,5.3),(7.4,5));arrow((6.7,3.4),(7.4,4.2));arrow((8.55,4),(8.55,1.55));arrow((5.3,2.2),(5.3,2.9),True)
        ax.plot([1.7,1.7,7.05,7.05],[1.3,.65,.65,4.2],color='#536a6c',linewidth=.9,linestyle='--');arrow((7.05,4.2),(7.4,4.2),True)
        fig.text(.5,.025,'C: crop context; G: fluctuation/context fallback; R: NDVI recovery; P: bare-soil persistence.',ha='center',fontsize=7.3)
        finish(fig,'fig4_method_and_evidence_gates',out,pages)


def build():
    contexts,reliability,case,diag=tables();OUT.mkdir(parents=True,exist_ok=False);figs=OUT/'figures';figs.mkdir();(OUT/'tables').mkdir()
    csvfile(OUT/'tables/context-comparison.csv',contexts);csvfile(OUT/'tables/reliability-comparison.csv',reliability);csvfile(OUT/'tables/maharashtra.csv',case)
    if abs(one(contexts,context='agriculture_context',mode='pair')['adaptive_ha']-145.53)>1e-9 or abs(one(contexts,context='mining_context',mode='pair')['attenuation_ha']-67.05)>1e-9:raise ValueError('Expected frozen result mismatch')
    render(contexts,reliability,case,diag,figs)
    receipt_path=PRIVATE/'receipt.json';reused={}
    if receipt_path.exists():
        receipt=json.loads(receipt_path.read_bytes());target=OUT/'reused-original-graphs';target.mkdir()
        for name,expected in receipt['outputs'].items():
            if Path(name).suffix not in ['.png','.svg']:continue
            source=PRIVATE/name
            if digest(source)!=expected:raise ValueError('Saved original graph mismatch: '+name)
            shutil.copyfile(source,target/name);reused[name]=expected
    record=dict(source_commit=COMMIT,protocol_sha256=json.loads(pinned(str(DOC/'results.json')))['protocol_sha256'],input_blobs_sha256={p:hashlib.sha256(pinned(p)).hexdigest() for p in SOURCES},reused_graphs=reused,no_scoring=True,no_training=True,no_test_access=True,no_network=True,accuracy=None,promoted=False,outputs={p.relative_to(OUT).as_posix():digest(p) for p in OUT.rglob('*') if p.is_file()})
    (OUT/'receipt.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(output=str(OUT),figures=4,formats=['PDF','SVG','PNG'],reused_graphs=len(reused),scoring=False)))


def verify():
    r=json.loads((OUT/'receipt.json').read_bytes())
    for p,h in r['input_blobs_sha256'].items():
        if hashlib.sha256(pinned(p)).hexdigest()!=h:raise ValueError('Input identity changed')
    for p,h in r['outputs'].items():
        if digest(OUT/p)!=h:raise ValueError('Output integrity changed')
    print('Publication source/output integrity PASS; no experiments executed')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--verify',action='store_true');a=p.parse_args();verify() if a.verify else build()
