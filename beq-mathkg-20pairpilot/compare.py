from adapter import Bridge,timed,P
from choose import *
class Fast(Kernel):
    def __init__(self,out):
        self.directory=out
        self.project=P
        self.prefix=['lake','env','lean']
        self.b=Bridge()
    def check(self,relative,source,purpose):
        assert not re.search(r'\b(sorry|admit|axiom|base_theorem|reformulated_theorem)\b',source)
        if any(x in relative for x in ('replay-','withheld-','local-')):
            return super().check(relative,source,purpose)
        f=self.directory/'evidence'/relative
        f.parent.mkdir(exist_ok=True,parents=True)
        if f.exists():assert f.read_text()==source
        else:f.write_text(source)
        t=time.monotonic()
        rec=dict(file=str(f.relative_to(self.directory)),sha256=digest(f),stdout='',stderr='')
        try:
            msgs=self.b.ask(f)
            log='\n'.join(m['data'] for m in msgs)
            rec.update(messages=msgs,stdout=log)
            if timed(msgs):status='timeout'
            elif any(m['severity']=='error' for m in msgs):
                status='evidence_error' if re.search('unknown tactic|unknown identifier|unexpected token|unknown constant',log,re.I) else 'unresolved'
            elif audited_axioms(log) is None:status='evidence_error'
            else:
                status='proved'
                rec['axioms']=audited_axioms(log)
        except TimeoutError:status='timeout'
        return dict(rec,status=status,seconds=round(time.monotonic()-t,3))
def local_source(p,d,win):
    # Preserve target binder names as in the original declaration. Instantiate matching universes.
    s,t=DIRECTIONS[d]
    p=dict(p)
    if p['id']=='V0013':p['R']=p['R'].replace('Type*','Type u')
    if p['id']=='V0028':
        for k in 'RC':p[k]=p[k].replace('Type*','Type u',1).replace('Type*','Type v',1)
    dst=re.sub(r'^theorem\s+[^\s({\[:]+\s*','',p[t])
    proof=win['result'].replace('base_theorem','offered')
    if 'i✝' in proof:proof='rename_i idx\n'+proof.replace('i✝','idx')
    body='intros\nsymm_saturate\n'+proof
    return header(p)+'theorem transport (offered : ('+parse_signature(p[s])+')) '+dst+' := by\n'+'\n'.join('  '+l for l in body.splitlines())+'\n#print axioms transport\n'
def verify(k,p,d,winner,filename):
    source=local_source(p,d,winner)
    return k.check(p['id']+'/'+filename+'.lean',source,'proof')
def arm_run(k,p,a,arm,trace):
    dirs={}
    for d,prior in a['directions'].items():
        if prior['status']=='proved':dirs[d]=dict(status='proved',carried_from='A',attempts=[])
        elif trace['shortlist']:dirs[d]=run_trials(k,p,arm,d,augmentation_specs(trace['shortlist']))
        else:dirs[d]=blocked(prior['status'],trace['reason'])
    result=dict(status=aggregate(dirs),directions=dirs)
    for d,item in dirs.items():
        tag='forward' if d=='R→C' else 'reverse'
        if item.get('carried_from'):
            if all(x['status']=='proved' for x in dirs.values()):
                replay=verify(k,p,d,a['directions'][d]['winner'],'replay-'+arm+'-'+tag)
            else:continue
        elif item['status']=='proved':
            proof=item['attempts'][item['winner']]
            original=k.directory/proof['file']
            assert digest(original)==proof['sha256']
            replay=k.check(f"{p['id']}/replay-{arm}-{tag}.lean",original.read_text(),'proof')
            if arm=='C':
                target='['+proof['lemma']+']'
                assert proof['body'].count(target)==1
                source=theorem(p,d,proof['body'].replace(target,'[]',1))
                without=k.check(f"{p['id']}/withheld-C-{tag}.lean",source,'proof')
                result.setdefault('withheld',{})[d]=dict(without,removed=proof['lemma'])
        else:continue
        result.setdefault('replay',{})[d]=replay
        if replay['status']!='proved':result['status']='evidence_error'
    return result
if __name__=='__main__':
    out=Path(sys.argv[1]).resolve()
    k=Fast(out)
    for raw in read(HERE/'manifest.json')['pairs']:
        key=raw['id']
        a=baseline(out,key)
        p=localpair(raw)
        dest=out/'raw/results'/(key+'.json')
        if dest.exists():continue
        r=dict(id=key,A=a['status'],primary_calls=a['primary_calls'],returned=a['released_boolean'],time=stamp())
        for arm in 'BC':
            f=out/'raw'/arm/(key+'.json')
            if f.exists():r[arm]=arm_run(k,p,a,arm,read(f))
            else:r[arm]=dict(status=r['A'],source='A' if r['A']=='accepted' else 'gated')
        write(dest,r)
        print(stamp(),key,r['A'],r['B']['status'],r['C']['status'],flush=True)
    k.b.stop()
