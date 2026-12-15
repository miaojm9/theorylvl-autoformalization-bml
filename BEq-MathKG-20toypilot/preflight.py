from pilot import *
import concurrent.futures as cf
root=HERE
out=Path(sys.argv[1]).resolve()
out.mkdir(parents=True)
lock=digest(root/'manifest.json')
assert lock=='a5f1bc8531f624ace8958d28c759f23c2189d0d6ec1174b13558cde2590a5b51'
doc=read(root/'manifest.json')
assert digest(INPUT/'protocol.json')==doc['protocol_sha256']
write(out/'raw/freeze.json',dict(time=stamp(),manifest_sha256=lock))
k=Kernel(out,root.parent/'mathlib4')
write(out/'raw/environment.json',dict(lean=k.version,mathlib=k.project_revision,dirty=k.mathlib_dirty,smoke=k.smoke))
print(k.smoke,flush=True)
def one(pair):
    p,s=pair
    code=header(p)+'example (_input : (('+parse_signature(p[s])+') : Prop)) : True := True.intro\n'
    t=k.check(f"{p['id']}/input-{s}.lean",code,'input')
    write(out/f"raw/checks/{p['id']}-{s}.json",t)
    print(p['id'],s,t['status'],t['seconds'],t['stdout'][:180],flush=True)
with cf.ThreadPoolExecutor(3) as ex:
    list(ex.map(one,[(p,s) for p in sorted(doc['pairs'],key=lambda p:p['id']!='V0013') for s in 'RC']))
