from pilot import *
from retrieval import ordinary,graph
def baseline(out,key):
    f=out/'default'/(key+'.json')
    return read(f if f.exists() else out/'raw/A'/(key+'.json'))
def localpair(p):
    extra={'V0044':'a','V0011':'c'}.get(p['id'])
    return dict(p,C=p['C'].replace('theorem dummy ',f'theorem dummy {{{extra} : ℝ}} ',1)) if extra else p
def choose(out):
    names=set((out/'raw/names.txt').read_text().splitlines())
    nodes={n['id']:n for n in read(INPUT/'catalog.json')}
    filename=Path(read(out/'raw/provenance.json')['mathkg_file'])
    edges=load_graph(filename,nodes)
    raw=read(filename)
    assert all(nodes[n['id']][k]==n[k] for n in raw['nodes'] for k in ('name','type','keywords'))
    assert len(names)>100000
    write(out/'raw/locked.json',dict(time=stamp(),rules=(HERE/'rules.sha256').read_text(),planner=digest(__file__),node_count=len(nodes),edge_count=len(edges),inventory=len(names)))
    packets={}
    for p in read(HERE/'manifest.json')['pairs']:
        key=p['id']
        a=baseline(out,key)
        if a['status'] not in OPEN:continue
        errors=[m['data'] for t in a['calls'] if a['directions'][t['direction']]['status'] in OPEN and t['tag']!='sanity' for m in t['messages'] if m['severity']=='error']
        if a['status']=='timeout' and not any('⊢' in e for e in errors):continue
        packet=dict(R=p['R'],C=p['C'],diagnostics=errors)
        write(out/'raw/packets'/(key+'.json'),packet)
        packets[key]=packet
    for arm in 'BC':
        for key,packet in packets.items():
            assert set(packet)=={'R','C','diagnostics'}
            trace=ordinary(packet,names) if arm=='B' else graph(packet,names,nodes,edges)
            assert len(trace['shortlist'])<=3
            write(out/'raw'/arm/(key+'.json'),trace)
            print(arm,key,trace.get('query',trace.get('seed')),trace['shortlist'])
if __name__=='__main__':choose(Path(sys.argv[1]).resolve())
