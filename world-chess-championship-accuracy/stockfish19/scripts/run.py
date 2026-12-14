from common import *
import ctypes,subprocess as sp,threading,concurrent.futures as cf,msvcrt,re
from contextlib import contextmanager
def ram():
 b=(ctypes.c_ulonglong*8)();b[0]=64;ctypes.windll.kernel32.GlobalMemoryStatusEx(b);return [int(v/1048576) for v in b[1:3]]
P={14:Path('../sf14/Stockfish-sf_14/src/stockfish.exe').resolve(),19:next(Path('sf19/stockfish').glob('*.exe')).resolve()}
H={14:'de7a4940482f655b18e038297304df585122a21032698ef458390039dc47268f',19:'45bc8e4969147db9c2eb533810637994619bff0eacc81ccfd9854394901bcbd0'}
lock=open('process.lock','a+b');msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
D=db()
D.execute('create table if not exists ev(ver int,id int,raw int,mate int,cp int,depth int,nodes int,best text,primary key(ver,id))')
D.execute('create table if not exists pilot(ver int,id int,primary key(ver,id))')
def send(e,s):
 e.stdin.write(s+'\n');e.stdin.flush()
def until(e,prefix):
 lines=[]
 for l in e.stdout:
  lines.append(l.strip())
  if l.startswith(prefix):return lines
 raise RuntimeError(('UCI EOF',e.poll(),lines[-4:]))
def start(v):
 e=sp.Popen([str(P[v])],stdin=sp.PIPE,stdout=sp.PIPE,stderr=sp.STDOUT,text=True,encoding='utf8',errors='replace',creationflags=sp.CREATE_NO_WINDOW|sp.BELOW_NORMAL_PRIORITY_CLASS)
 send(e,'uci');a=until(e,'uciok');assert 'id name Stockfish '+str(v) in a
 opts=['setoption name Threads value 1','setoption name Hash value 8']
 if v==14:opts.append('setoption name Use NNUE value true')
 send(e,'\n'.join(opts+['isready']));until(e,'readyok')
 return e,a
def stop(e):
 if e.poll()==None:
  send(e,'quit')
  try:e.wait(10)
  except sp.TimeoutExpired:e.kill();e.wait()
def search(e,v,r):
 idx,k,ref,term=r
 if term:return (v,idx,0,None,0,0,0,None)
 send(e,'ucinewgame\nisready');until(e,'readyok')
 send(e,'position startpos moves '+k+'\ngo nodes 100000')
 lines=until(e,'bestmove');b=lines[-1].split()[1]
 a=next(l.split() for l in reversed(lines) if ' score ' in l and ' pv ' in l)
 assert b==a[a.index('pv')+1] and re.fullmatch('[a-h][1-8][a-h][1-8][qrbn]?',b)
 side=1 if len(k.split())%2==0 else -1
 j=a.index('score');s=side*int(a[j+2]);raw,mate=(s,None) if a[j+1]=='cp' else (None,s)
 cp=clip(raw,mate)
 if v==14:assert cp==ref,(idx,k,cp,ref)
 return v,idx,raw,mate,cp,int(a[a.index('depth')+1]),int(a[a.index('nodes')+1]),b
def unfinished(v,pilot=False):
 return " from pos p where "+("p.needed=1 and " if v==14 else "")+("exists(select 1 from pilot t where t.ver=%d and t.id=p.id) and "%v if pilot else "")+"not exists(select 1 from ev e where e.ver=%d and e.id=p.id)"%v
def process(v,pilot,n):
 q=unfinished(v,pilot);count=D.execute('select count(*)'+q).fetchone()[0]
 if not count:return 0
 engines=[];local=threading.local();todo=iter([])
 def init():local.e=next(todo)
 def work(r):return search(local.e,v,r)
 try:
  for j in range(n):
   if j>=2 and ram()[1]<300:break
   engines.append(start(v)[0])
  todo=iter(engines)
  log('Pilot' if pilot else 'Full run','SF',v,'remaining',count,'workers',len(engines),'memory MiB',ram())
  t=time.monotonic();done=0;lo=0;last=t
  with cf.ThreadPoolExecutor(len(engines),initializer=init) as pool:
   while True:
    rows=D.execute('select id,prefix,cp,terminal'+q+' and p.id>? order by p.id limit 256',(lo,)).fetchall()
    if not rows:break
    lo=rows[-1][0]
    for f in cf.as_completed([pool.submit(work,r) for r in rows]):
     result=f.result()
     with D:D.execute('insert into ev values(?,?,?,?,?,?,?,?)',result)
     done+=1
     if time.monotonic()-last>120:
      last=time.monotonic();log('SF',v,done,'of',count,'rate',round(done/(last-t),2),'ETA seconds',round((count-done)*(last-t)/done,1))
  assert done==count
  speed=done/(time.monotonic()-t)
  log('SF',v,'finished',count,'positions/s',round(speed,3))
  return speed
 finally:
  for e in engines:stop(e)
def main():
 audit=jsonread('audit.json')
 for f,h in audit['input_sha256'].items():assert sha(f)==h
 rel=jsonread('latest.json')
 assert rel['tag_name']=='sf_19' and not rel['prerelease'] and not rel['draft']
 asset=next(a for a in rel['assets'] if 'windows-x86' in a['name'])
 assert 'sha256:'+sha('sf19.zip')==asset['digest']
 mem=ram();workers=min(6,max(2,(mem[1]-300)//108),int(.75*os.cpu_count()))
 conf=dict(cpu='Intel Core i5-1155G7',logical=os.cpu_count(),memory_MiB_total_available=mem,worker_cap=workers,threads_per_worker=1,hash_MiB=8,nodes=100000,reset='ucinewgame, isready before each prefix',position='startpos moves',multipv=1,ponder=False,tablebases=False,official_release=rel['html_url'],published=rel['published_at'],asset=asset['browser_download_url'],archive=asset['digest'],engines={})
 for v in [19,14]:
  assert sha(P[v])==H[v]
  e,a=start(v)
  try:
   send(e,'compiler\nisready');compiler=until(e,'readyok')
   send(e,'position startpos\ngo nodes 1000');net=until(e,'bestmove')
   conf['engines'][v]=dict(path=str(P[v]),sha256=H[v],name=a[0:2],compiler=compiler,network=[s for s in a+net if 'nnue' in s.lower()],uci=a)
  finally:stop(e)
 if not Path('engine_configuration.json').exists():dump('engine_configuration.json',conf)
 pilotgames=['1886-01','1957-21','1972-06','2007-10','2021-06','2026-05']
 with D:
  for g in pilotgames:
   for a,b,m in D.execute('select prior,post,player from moves where g=?',(g,)):
    D.executemany('insert or ignore into pilot values(19,?)',[(a,),(b,)])
    if m in names:D.execute('insert or ignore into pilot values(14,?)',(a,))
 if not Path('pilot.json').exists():
  out=dict(games=pilotgames,workers=workers,engines={})
  for v in [19,14]:
   rate=process(v,True,workers)
   if not rate:rate=float(Path(f'speed{v}').read_text())
   Path(f'speed{v}').write_text(str(rate))
   rem=D.execute('select count(*)'+unfinished(v)).fetchone()[0]
   out['engines'][v]=dict(positions_per_sec=rate,remaining=rem,minutes=rem/rate/60)
  assert not D.execute('select count(*) from ev where nodes<100000 and nodes>0').fetchone()[0]
  out['eta_minutes']=sum(x['minutes'] for x in out['engines'].values())
  dump('pilot.json',out);log('Pilot passed',out)
 if '--full' in sys.argv:
  for v in [19,14]:process(v,False,workers)
  log('Searches complete')
if __name__=='__main__':
 try:main()
 except BaseException as e:log('STOP',repr(e));raise
