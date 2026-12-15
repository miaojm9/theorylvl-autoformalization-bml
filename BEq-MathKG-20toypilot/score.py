"""Recheck frozen correspondence, scripts, routing, ranking, budgets and audit logs before scoring."""
from choose import *
import csv
out=Path(sys.argv[1]).resolve()
raw=out/'raw'
manifest=read(HERE/'manifest.json')
assert digest(HERE/'manifest.json')==read(raw/'freeze.json')['manifest_sha256']
assert read(raw/'locked.json')['rules']==(HERE/'rules.sha256').read_text()
assert all(all(v[k] for k in ['header_matches','R_matches','C_matches','label_matches']) for v in read(raw/'viewer-audit.json').values())
names=set((raw/'names.txt').read_text().splitlines())
nodes={n['id']:n for n in read(INPUT/'catalog.json')}
env=read(raw/'provenance.json')
assert env['mathkg_sha256']==digest(env['mathkg_file']) and env['inventory_sha256']==digest(raw/'names.txt')
edges=load_graph(env['mathkg_file'],nodes)
counts=Counter()
rows=[]
order=['A','B','C']
def checkfile(rec,folder=out):
    f=folder/rec['file']
    assert digest(f)==rec['sha256'],f
    counts['files_verified']+=1
    return f.read_text()
def local(t):
    src=checkfile(t)
    assert t['status']=='proved' and t['exit']==0 and 'offered :' in src
    assert not re.search(r'\b(sorry|admit|axiom|base_theorem|reformulated_theorem)\b',src)
    assert audited_axioms(t['stdout']+t['stderr'])==t['axioms']
    counts['local_replays']+=1
def diagnosis(k,a,r):
    notes=[]
    if a['status']=='input_error':notes.append('Malformed candidate. Lean cannot apply X as a family, including with implicit inference. No lookup.')
    if k=='V0011':notes.append('Default Lean inferred {c : ℝ}.')
    if k=='V0044':notes.append('Default Lean inferred {a : ℝ}.')
    for t in a['calls']:
        if t['timeout']:notes.append('A '+t['direction']+' '+t['tag'].split(' :')[0]+' hit 200k heartbeats.')
    if a['status']=='accepted':notes.append('Carried from A. Both local replays passed.')
    for arm in 'BC':
        path=raw/arm/(k+'.json')
        if path.exists() and not read(path)['shortlist']:notes.append(arm+' '+read(path)['reason']+'.')
        for d,x in r[arm].get('directions',{}).items():
            for t in x['attempts']:
                if t['status']=='timeout':notes.append(arm+' '+d+' '+t['lemma']+' hit 200k heartbeats.')
    return ' '.join(notes)
def label(s):
    return dict(accepted='accept',unresolved='abstain',timeout='timeout',input_error='input error').get(s,s)
for p in manifest['pairs']:
    k=p['id']
    a=baseline(out,k)
    r=read(raw/'results'/(k+'.json'))
    assert r['id']==k and a['status']==r['A']
    assert a['released_boolean']==(a['status']=='accepted')
    checks=[read(raw/'checks'/f'{k}-{s}.json') for s in 'RC']
    for s,c in zip('RC',checks):
        assert checkfile(c)==header(p)+'example (_input : (('+parse_signature(p[s])+') : Prop)) : True := True.intro\n'
    if (out/'default'/(k+'.json')).exists():
        assert checks[1]['status']=='elaboration_error'
        if a['status']!='input_error':
            imp=read(raw/'implicit'/(k+'.json'))
            assert imp['status']=='elaborated' and parse_signature(localpair(p)['C']) in checkfile(imp)
    else:assert all(c['status']=='elaborated' for c in checks)
    for t in a['calls']:checkfile(t,out/'default' if 'signature' in a else out)
    counts['primary_requests']+=a['primary_calls']
    counts['supplement_requests']+=len(a['calls'])-a['primary_calls']
    counts['A_timeouts']+=sum(int(t['timeout']) for t in a['calls'])
    counts['sanity_calls']+=sum(t['tag']=='sanity' for t in a['calls'])
    counts['sanity_errors']+=sum(t['tag']=='sanity' and any(m['severity']=='error' for m in t['messages']) for t in a['calls'])
    if r['A']=='accepted':
        for tag in ('forward','reverse'):local(read(raw/'local'/f'{k}-{tag}.json'))
    row=dict(ID=k,gold=p['gold'],A=label(r['A']),reason=diagnosis(k,a,r))
    for arm in 'BC':
        v=r[arm]
        row[arm]=label(v['status'])
        if r['A']=='accepted':assert v['status']=='accepted'
        if 'directions' not in v:
            assert r['A'] in ('accepted','input_error')
            continue
        pack=read(raw/'packets'/(k+'.json'))
        assert set(pack)=={'R','C','diagnostics'} and all(pack[s]==p[s] for s in 'RC')
        trace=read(raw/arm/(k+'.json'))
        assert trace==(ordinary(pack,names) if arm=='B' else graph(pack,names,nodes,edges))
        assert len(trace['shortlist'])<=3 and len(trace.get('neighborhood',[]))<=8
        counts[arm+'_lookups']+=1
        counts[arm+'_neighbors']+=len(trace.get('neighborhood',[]))
        counts[arm+'_selected']+=len(trace['shortlist'])
        if not trace['shortlist']:row[arm]='no usable edge' if arm=='C' else 'no match'
        for d,x in v['directions'].items():
            if a['directions'][d]['status']=='proved':
                assert x.get('carried_from')=='A' and not x['attempts']
                continue
            specs=list(augmentation_specs(trace['shortlist']))
            assert len(x['attempts'])<=len(specs)
            if x['status']!='proved':assert len(x['attempts'])==len(specs)
            for t,(title,lemma,body) in zip(x['attempts'],specs):
                assert checkfile(t)==theorem(localpair(p),d,body) and t['lemma']==lemma
                assert t['status'] in ('proved','unresolved','timeout')
                counts[arm+'_trials']+=1
                counts[arm+'_'+t['status']]+=1
                if r['A']=='unresolved':counts[arm+'_main_trials']+=1
                if t['status']=='proved':
                    local(v['replay'][d])
                    if arm=='C':
                        assert v['withheld'][d]['removed']==lemma
                        assert checkfile(v['withheld'][d])==theorem(localpair(p),d,body.replace('['+lemma+']','[]',1))
        if v['status']=='accepted':
            assert set(v['replay'])==set(DIRECTIONS)
            for d,x in v['directions'].items():
                if x.get('carried_from'):local(v['replay'][d])
    rows.append(row)
assert len(rows)==len({r['ID'] for r in rows})==20
complete={'accept','abstain','no match','no usable edge'}
common=[r for r in rows if all(r[a] in complete for a in order)]
def stats(arm):
    tp=sum(r['gold']=='faithful' and r[arm]=='accept' for r in common)
    fp=sum(r['gold']=='incorrect' and r[arm]=='accept' for r in common)
    n=sum(r['gold']=='faithful' for r in common)
    return dict(completed_outcomes=sum(r[arm] in complete for r in rows),common=len(common),faithful=n,TP=tp,FP=fp,precision=tp/(tp+fp) if tp+fp else 'N/A',recall=tp/n if n else 'N/A')
misses=[r for r in common if r['gold']=='faithful' and r['A']=='abstain']
summary=dict(counts=counts,metrics={arm:stats(arm) for arm in order},common_ids=[r['ID'] for r in common],recovery={name:[r['ID'] for r in misses if (r['B']=='accept',r['C']=='accept')==flags] for name,flags in [('ordinary_only',(True,False)),('graph_only',(False,True)),('both',(True,True)),('neither',(False,False))]},new_incorrect={arm:[r['ID'] for r in rows if r['gold']=='incorrect' and r['A']!='accept' and r[arm]=='accept'] for arm in 'BC'})
write(out/'summary.json',summary)
with (out/'results.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=['ID','gold','A','B','C','reason'])
 w.writeheader()
 w.writerows(rows)
print(json.dumps(summary,indent=2))
