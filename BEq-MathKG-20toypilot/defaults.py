from adapter import *
out=Path(sys.argv[1]).resolve()/'default'
b=Bridge()
for p in read('manifest.json')['pairs']:
    key=p['id']
    if key not in ('V0011','V0012','V0044'):continue
    f=out/'evidence'/key/'signature.lean'
    f.parent.mkdir(exist_ok=True,parents=True)
    f.write_text(p['header']+'\n'+p['C']+' := by sorry\n#check @dummy\n')
    msgs=b.ask(f)
    print(key,[m['data'] for m in msgs],flush=True)
    import adapter
    adapter.header=lambda p:p['header']
    res=runpair(out,p,b)
    write(out/(key+'.json'),dict(signature=msgs,**res))
    print(key,res['status'],flush=True)
b.stop()
