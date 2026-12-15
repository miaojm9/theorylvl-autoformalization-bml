"""Selection interface: packet contains only R, C, failed diagnostics. No outcome data."""
import re
from collections import Counter
from pilot import parse_signature,one_hop
def words(s):
    return set(w for w in re.findall(r'[a-z]+',re.sub(r'([a-z])([A-Z])',r'\1 \2',s).lower()) if len(w)>=3 and w not in {'the','and','for','type','sort','set','prop','theorem','mathlib','function','space','all','iff','any','def','non','not','has','with'})
def features(packet):
    a,b=[parse_signature(packet[k]) for k in 'RC']
    keys=[re.findall('[a-zA-Z]{3,}',s) for s in (a,b)]
    ids=[{i for i in k if i not in {'Type','Sort','Prop','Set','Function'}} for k in keys]
    terms=words(a+' '+b)
    for op,term in [('∣','dvd'),('^','pow'),('ℝ','real'),('ℂ','complex'),('ℤ','int'),('ℕ','nat'),('∃','exists'),('⋂','iInter'),('∑','sum'),('≠','ne')]:
        if op in a+b:terms.add(term.lower())
    return a,b,ids,terms
def ordinary(packet,names):
    a,b,ids,terms=features(packet)
    if re.search('¬ *∃',a+b) and '≠' in a+b:q='not_exists'
    elif '∨' in a and '∨' in b and a.split('∨')[-1].strip()!=b.split('∨')[-1].strip():q='or_comm'
    elif any(re.search(r'\b'+y+' +([a-z]) *= *'+x+r' +\1\b',b) for x,_,y in re.findall(r'\b([a-z]) +([a-z]) *= *([a-z]) +\2\b',a)):q='eq_comm'
    else:
        pool=ids[0]^ids[1] or ids[0]|ids[1]
        q=sorted(pool,key=lambda x:(-len(x),x))[0] if pool else ('pow' if '^' in a+b else 'exists')
    hits=sorted((n for n in names if q.casefold() in n.casefold()),key=lambda x:(len(x),x))[:20]
    ranking=[dict(name=n,overlap=sorted(words(n)&terms),rewrite_hint=int(bool(re.search(r'(^|_)(iff|eq|comm)(_|$)',n))),valid_name=bool(re.fullmatch(r"[\w']+(\.[\w']+)*",n))) for n in hits]
    ranking.sort(key=lambda z:(-len(z['overlap']),-z['rewrite_hint']))
    chosen=[x['name'] for x in ranking if x['valid_name']][:3]
    return dict(query=q,ordered_hits=hits,ranked=ranking,shortlist=chosen,reason='First three printable declarations by shared term count, rewrite hint and original hit order' if chosen else 'No printable Mathlib theorem in the first 20 hits')
def graph(packet,names,nodes,edges):
    a,b,ids,terms=features(packet)
    seeds=[]
    for key,n in nodes.items():
        lean=n.get('lean4_mathlib_name') or ''
        overlap=terms & words(n['name']+' '+' '.join(n['keywords'])+' '+lean)
        exact=bool(lean and re.search(r'(?<![\w.])'+re.escape(lean)+r'(?!\w)',a+' '+b))
        if overlap or exact:seeds.append(dict(id=key,exact=exact,overlap=sorted(overlap)))
    seeds.sort(key=lambda x:(-int(x['exact']),-len(x['overlap']),x['id']))
    if not seeds:return dict(concept=sorted(terms),seed=None,neighborhood=[],ranked=[],shortlist=[],reason='No shared concept or exact declaration')
    seed=seeds[0]['id']
    neighbors=one_hop(seed,edges)
    rank=[]
    for e in neighbors:
        n=nodes[e['reached']]
        name=n.get('lean4_mathlib_name')
        e.update(name=name,available=n['type']=='theorem' and name in names)
        if e['available'] and name not in [z['name'] for z in rank]:
            rank.append(dict(name=name,via=e['reached'],overlap=sorted(terms&words(n['name']+' '+' '.join(n['keywords'])+' '+name))))
    rank.sort(key=lambda x:-len(x['overlap']))
    return dict(concept=seeds[0]['overlap'],terms=sorted(terms),seed=seed,seed_node=nodes[seed],seed_ranking=seeds,neighborhood=neighbors,ranked=rank,shortlist=[x['name'] for x in rank[:3]],reason='Top three available reached declarations by overlap then traversal order' if rank else 'No available theorem among inspected neighbors')
