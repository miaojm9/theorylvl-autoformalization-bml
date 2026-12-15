from pilot import *
import importlib.metadata as meta
import types
P=HERE.parent/'mathlib4'
# Exclude only the two dataset/demo imports. No edits to the checker.
beq=types.ModuleType('released')
src=HERE/'beq_plus.py'
assert digest(src)==read(INPUT/'sources.json')['beq_plus']['consulted_web_transcription_sha256']
exec(compile(''.join('\n' if s.startswith(('from datasets ','from sklearn.')) else s for s in src.read_text().splitlines(True)),str(src),'exec'),beq.__dict__)
def alarm(*a):raise TimeoutError()
signal.signal(signal.SIGALRM,alarm)
class Bridge:
    child=None
    def stop(self):
        if self.child is not None:
            if self.child.poll() is None:
                os.killpg(self.child.pid,signal.SIGKILL)
            self.child.wait()
            self.child=None
    def receive(self):
        msgs=[]
        while True:
            line=self.child.stdout.readline()
            if not line: raise RuntimeError('Bridge terminated '+str(msgs))
            if line.strip()=='READY':return msgs
            m=json.loads(line)
            if m['severity']=='information':m['severity']='info'
            msgs.append(m)
    def ask(self,path,timeout=60):
        signal.alarm(timeout)
        try:
            if self.child is None:
                self.child=subprocess.Popen(['lake','env','lean','--run',str(HERE/'Bridge.lean')],cwd=P,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,start_new_session=True)
                assert not self.receive()
            self.child.stdin.write(str(path.resolve())+'\n')
            self.child.stdin.flush()
            return self.receive()
        except TimeoutError:
            self.stop()
            raise
        finally:signal.alarm(0)
def timed(msgs):return any(m['severity']=='error' and re.search('heartbeats|deterministic timeout|timed out',m['data'],re.I) for m in msgs)
class Server:
    def __init__(self,out,p,b):
        self.out=out
        self.dir=out/'evidence'/p['id']/'A'
        self.dir.mkdir(parents=True,exist_ok=True)
        self.b=b
        self.log=[]
        self.direction=0
        self.r=beq.clean_last_theorem_string(p['R'],'base_theorem',True)
    def run(self,command,timeout):
        code=command.cmd
        if 'theorem base_theorem' in code:
            self.direction=0 if self.r in code else 1
        f=self.dir/f'{len(self.log):03}.lean'
        f.write_text(code)
        rec=dict(file=str(f.relative_to(self.out)),sha256=digest(f),direction=list(DIRECTIONS)[self.direction],tag='sanity',messages=[])
        self.log.append(rec)
        start=time.monotonic()
        try:
            rec['messages']=self.b.ask(f,timeout)
            rec['timeout']=timed(rec['messages'])
            return beq.CommandResponse(env=0,messages=rec['messages'])
        except TimeoutError:
            rec['timeout']=True
            raise
        finally:rec['seconds']=round(time.monotonic()-start,3)
orig=beq.check_proof_sub
def logged(server,formal,line,proof,timeout,*a,**kw):
    result=orig(server,formal,line,proof,timeout,*a,**kw)
    rec=server.log[-1]
    rec.update(tag=proof.splitlines()[0],proof=proof,result=result,target_line=line)
    rec['source_errors']=[m for m in rec['messages'] if m['pos']['line']<line and m['severity']=='error']
    return result
beq.check_proof_sub=logged
def runpair(out,p,b):
    server=Server(out,p,b)
    actual=beq.beq_plus(p['R'],p['C'],header(p),server,60)
    end=len(server.log)
    # Collect only the missing direction after the checker short circuits.
    if end and all(t['direction']=='R→C' for t in server.log) and server.log[0].get('result'):
        class Done(Exception):pass
        submit=server.run
        def once(cmd,timeout):
            if server.r in cmd.cmd:raise Done()
            return submit(cmd,timeout)
        server.run=once
        try:beq.beq_plus(p['C'],p['R'],header(p),server,60)
        except Done:pass
    dirs={}
    for d in DIRECTIONS:
        attempts=[t for t in server.log if t['direction']==d]
        wins=[t for t in attempts if t.get('result') and t['tag'] not in ('sorry','assumption') and (t['tag']!='exact?' or 'base_theorem' in t['result'])]
        if not attempts or any(t.get('source_errors') for t in attempts) or (not attempts[0].get('result') and not attempts[0]['timeout']):s='input_error'
        elif wins:s='proved'
        elif any(t['timeout'] for t in attempts):s='timeout'
        else:s='unresolved'
        dirs[d]=dict(status=s,winner=wins[-1] if wins else None)
    states=[i['status'] for i in dirs.values()]
    s='input_error' if 'input_error' in states else 'accepted' if actual else 'timeout' if 'timeout' in states else 'unresolved'
    if s=='accepted':assert states==['proved','proved']
    return dict(status=s,released_boolean=actual,primary_calls=end,calls=server.log,directions=dirs)
if __name__=='__main__':
    out=Path(sys.argv[1]).resolve()
    env=read(out/'raw/environment.json')
    assert env['smoke']['status']=='elaborated'
    env.update(lean_interact=meta.version('lean-interact'),python=sys.version,beq_sha256=digest(src),beq_git_blob=process(['git','hash-object',str(src)],HERE)['stdout'].strip(),beq_url='https://raw.githubusercontent.com/augustepoiroux/LeanInteract/main/examples/beq_plus.py',adapter=digest(__file__),bridge=digest(HERE/'Bridge.lean'))
    write(out/'raw/versions.json',env)
    b=Bridge()
    for p in sorted(read(HERE/'manifest.json')['pairs'],key=lambda p:p['id']!='V0013'):
        key=p['id']
        dest=out/'raw/A'/(key+'.json')
        if dest.exists():continue
        files=[out/f'raw/checks/{key}-{k}.json' for k in 'RC']
        while not all(f.exists() for f in files):time.sleep(1)
        checks=[read(f)['status'] for f in files]
        print(stamp(),key,checks,flush=True)
        if checks!=['elaborated']*2:
            result=dict(status='input_error' if 'elaboration_error' in checks else 'preflight_timeout',calls=[],directions={})
        else:result=runpair(out,p,b)
        write(dest,result)
        print(key,result['status'],len(result['calls']),[x['status'] for x in result['directions'].values()],flush=True)
        if key=='V0013':assert len(result['calls'])>=2 and result['status']!='input_error'
    b.stop()
