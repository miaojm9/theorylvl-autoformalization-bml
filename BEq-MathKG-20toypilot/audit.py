from compare import *
out=Path(sys.argv[1]).resolve()
k=Fast(out)
for raw in read(HERE/'manifest.json')['pairs']:
    key=raw['id']
    a=baseline(out,key)
    p=localpair(raw)
    if p!=raw:
        f=f"{key}/implicit-C.lean"
        code=header(p)+'example (_input : (('+parse_signature(p['C'])+') : Prop)) : True := True.intro\n'
        t=Kernel.check(k,f,code,'input')
        write(out/f'raw/implicit/{key}.json',t)
        print(key,t['status'],flush=True)
    if a['status']=='accepted':
        for d,item in a['directions'].items():
            tag='forward' if d=='R→C' else 'reverse'
            result=verify(k,p,d,item['winner'],'local-'+tag)
            print(key,d,result['status'],result['stdout'][:350],flush=True)
            write(out/f'raw/local/{key}-{tag}.json',result)
