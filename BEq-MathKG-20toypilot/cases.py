import html,csv
from choose import *
out=HERE/'run1'
rows=list(csv.DictReader((out/'results.csv').open(encoding='utf-8-sig')))
h=html.escape
def link(path,title):
    assert (out/path).exists(),path
    return '<a href="'+h(path)+'">'+h(title)+'</a>'
def verdict(v):
    return '<td class="'+('yes' if v=='accept' else 'other' if v!='abstain' else '')+'">'+h(v)+'</td>'
page="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>ProofNetVerif • BEq+ and MathKG</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;padding:4vw 4vw 100px;max-width:1160px;color:#172e39;background:#f9faf7;font:16px/1.55 -apple-system,BlinkMacSystemFont,sans-serif}
h1,h2{line-height:1.1;letter-spacing:-.03em}h1{font-size:clamp(31px,5vw,55px);max-width:900px;margin:.45em 0}h2{margin-top:2em}a{color:#006b69;text-underline-offset:3px}p{max-width:850px}small{font-size:12px;letter-spacing:.12em;font-weight:700;color:#43716b}table{border-collapse:collapse;width:100%;text-align:left;font-size:14px;min-width:760px}td,th{padding:9px 10px;border-bottom:1px solid #d3dcdb;vertical-align:top}th{background:#183948;color:white}td:last-child{width:42%}tr:hover,:target{background:#edf3f0}div{overflow:auto}.yes{color:#00624b;font-weight:700}.other{color:#964e0d;font-weight:600}article{margin:18px 0;padding:12px 20px 22px;background:white;border-top:2px solid #4d837e;overflow-wrap:anywhere}code,pre{font:14px/1.5 ui-monospace,monospace;white-space:pre-wrap;overflow-wrap:anywhere}pre{padding:14px;background:#edf2f1}nav{margin:20px 0}summary{cursor:pointer;color:#285650;font-weight:600}li{margin:6px 0}hr{border:none;border-top:1px solid #cbd8d6}
</style><body id="top"><small>PROOFNETVERIF &nbsp; / &nbsp; VALIDATION &nbsp; / &nbsp; 20 FROZEN PAIRS</small>
<h1>Neither lookup method recovered a faithful miss</h1>
<p>BEq+ accepted four faithful translations. Of the five faithful misses with complete searches, ordinary lookup recovered <strong>0/5</strong> and one-hop MathKG recovered <strong>0/5</strong>. No incorrect translation gained acceptance.</p>
<p>On the same 16 pairs all three systems had <strong>4 TP, 0 FP, 100% precision (4/4) and 44.4% recall (4/9)</strong>. Three baseline timeouts and one malformed input are outside those denominators.</p>
<nav><a href="../README.md">Method and limitations</a> · <a href="results.csv">CSV</a> · <a href="summary.json">Metrics</a> · <a href="raw/provenance.json">Versions</a> · <a href="../PLAN.md">Selection plan</a></nav>
<h2 id="table">Pair outcomes</h2><p>Choose an ID for statements, directions and Lean evidence. An abstention means the search did not establish equivalence. B and C include supplemental outcomes after an A timeout. No usable edge means traversal completed without an eligible theorem.</p>
<div><table><thead><tr><th>ID</th><th>Gold</th><th>A · BEq+<br>16/20</th><th>B · Names<br>19/20</th><th>C · Graph<br>18/20</th><th>Evidence notes</th></tr></thead><tbody>"""
for r in rows:
 k=r['ID']
 page+=f'<tr><td><a href="#{k}">{k}</a></td><td>{r["gold"]}</td>'+''.join(verdict(r[x]) for x in 'ABC')+'<td>'+h(r['reason'] or '—')+'</td></tr>'
page+='''</tbody></table></div><h2>Where the search stopped</h2>
<p>V0001 swaps the sides of an equality inside an existential witness. MathKG found continuous-function results through prerequisite edges. The first template could not reconcile binder order. The second failed while applying the premise, before it could simplify side goals. The name search also missed ordinary symmetry. See the first case below.</p>
<p>The released checker uses a temporary admitted source. Its separate guard before the <code>have</code> strategy emitted malformed code on 28/28 calls. We preserved the release behavior and checked all accepted implications separately with local hypotheses. All eight passed. These are bidirectional tactic proofs. No graph recovery triggered a lemma-withholding test.</p><h2>Case evidence</h2>'''
for p,r in zip(read(HERE/'manifest.json')['pairs'],rows):
 k=p['id']
 assert k==r['ID']
 a=baseline(out,k)
 res=read(out/f'raw/results/{k}.json')
 prefix='default/' if 'signature' in a else 'raw/A/'
 page+=f'<article id="{k}"><small>{k} &nbsp; / &nbsp; {r["gold"].upper()}</small><h3>{h(p["exercise"])}</h3>'
 page+='<pre>'+h(p['R'])+'\n\n'+h(p['C'])+'</pre>'
 page+=link(prefix+k+'.json','A diagnostics')+' · '+link(f'raw/results/{k}.json','Comparison log')+' · '+' · '.join(link(f'raw/checks/{k}-{s}.json','Strict input '+s) for s in 'RC')
 if r['reason']:page+='<p>'+h(r['reason'])+'</p>'
 page+='<p><b>BEq+ </b> '+h(a['status'])+'</p><ul>'
 for d,item in a['directions'].items():
    winner=item['winner']
    text=h(d+' '+item['status'])
    if winner:text+=' · '+link(('default/' if 'signature' in a else '')+winner['file'],'search command')
    if a['status']=='accepted':
        tag='forward' if d=='R→C' else 'reverse'
        text+=' · '+link(f'evidence/{k}/local-{tag}.lean','local proof')+' · '+link(f'raw/local/{k}-{tag}.json','axioms')
    page+='<li>'+text+'</li>'
 page+='</ul>'
 for arm in 'BC':
    f=f'raw/{arm}/{k}.json'
    if not (out/f).exists():continue
    t=read(out/f)
    query=t['query'] if arm=='B' else (t.get('seed_node',{}).get('name','No seed')+' · '+str(t.get('seed')))
    page+='<hr><p><b>'+arm+' &nbsp; '+h(query)+'</b> · '+link(f,'ranked names' if arm=='B' else 'edges and ranking')+'</p>'
    page+='<p>'+h(' · '.join(t['shortlist']) or t['reason'])+'</p>'
    for direction,item in res[arm]['directions'].items():
        tries=item['attempts']
        if not tries:continue
        page+='<details><summary>'+h(direction)+' · '+str(len(tries))+' trials</summary><ol>'
        for x in tries:
            page+='<li>'+link(x['file'],x['lemma']+' · '+x['template'])+' · '+h(x['status'])+'<pre>'+h(x['stdout'] or x['stderr'])+'</pre></li>'
        page+='</ol></details>'
 page+='<p><a href="#table">↑ Outcomes</a></p></article>'
(out/'index.html').write_text(page+'</body></html>')
