from pilot import *
out=Path(sys.argv[1]).resolve()
facts=read(out/'raw/versions.json')
g=HERE.parent/'mathagent'/read(INPUT/'sources.json')['mathkg']['edge_file']
facts.update(beq_commit='768e18ebcb5c7ec34d308768a785389eeac37798',beq_release='v0.11.6',source='https://raw.githubusercontent.com/augustepoiroux/LeanInteract/768e18ebcb5c7ec34d308768a785389eeac37798/examples/beq_plus.py',comparison='421 numbered lines from pinned raw source matched main including whitespace as returned by web reader. SHA256 refers to LF reconstruction with final newline.',mathkg_file=str(g),mathkg_sha256=digest(g),mathkg_revision=process(['git','rev-parse','HEAD'],g.parent)['stdout'].strip(),mathkg_tag=process(['git','describe','--tags'],g.parent)['stdout'].strip(),graph_changes=process(['git','status','--porcelain','--',g.name],g.parent)['stdout'],inventory_sha256=digest(out/'raw/names.txt'))
assert not facts['graph_changes']
write(out/'raw/provenance.json',facts)
audit={}
for key,(h,r,c,label) in read(HERE/'viewer.json').items():
 p=next(p for p in read(HERE/'manifest.json')['pairs'] if p['id']==key)
 audit[key]=dict(url='https://huggingface.co/datasets/PAug/ProofNetVerif',viewer='valid, displayed row '+str(p['row'])+', flattened whitespace, declaration suffix and placeholder stripped. No Parquet-byte claim.',header_matches=h.strip()==' '.join(p['header'].split()),R_matches=r.removesuffix(' :=').strip()==p['R'],C_matches=c.removesuffix(' := sorry').strip()==p['C'],label_matches=(label=='true')==(p['gold']=='faithful'))
write(out/'raw/viewer-audit.json',audit)
print(audit)
