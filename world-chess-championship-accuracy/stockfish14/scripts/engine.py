import os,sys,time,sqlite3,csv,json,hashlib,statistics as st,threading,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import chess,chess.engine
os.chdir(Path(__file__).resolve().parent)
E=Path('../research/evidence')
exe=Path('../sf14/Stockfish-sf_14/src/stockfish.exe').resolve()
sha=hashlib.sha256(exe.read_bytes()).hexdigest()
db=sqlite3.connect('checkpoint.db')
db.execute('pragma journal_mode=WAL')
db.execute('create table if not exists scores(engine,n,key,value,primary key(engine,n,key))')
cache={(n,k):json.loads(v) for n,k,v in db.execute('select n,key,value from scores where engine=?',(sha,))}
games=list(csv.DictReader(open(E/'games.csv')))
local=threading.local()
engines=[]
def worker(n,k):
 if not hasattr(local,'e'):
  e=local.e=chess.engine.SimpleEngine.popen_uci(str(exe),creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
  engines.append(e)
  assert e.id['name']=='Stockfish 14',e.id
  e.configure({'Threads':1,'Hash':8,'Use NNUE':True})
 b=chess.Board()
 for u in k.split(): b.push_uci(u)
 a=local.e.analyse(b,chess.engine.Limit(nodes=n),game=object())
 s=a['score'].white()
 cp=s.score()
 if b.is_stalemate():
  assert cp==0
  return dict(raw_cp=0,mate=None,cp=0,depth=a.get('depth',0),nodes=a.get('nodes'),seconds=a.get('time'))
 return dict(raw_cp=cp,mate=s.mate(),cp=max(-1000,min(1000,cp if cp!=None else 1000 if s.mate()>0 else -1000)),depth=a['depth'],nodes=a['nodes'],seconds=a['time'])
def log(*a):
 print(*a,flush=True)
 with open('progress.log','a') as f:print(time.ctime(),*a,file=f)
def loss(i,a,b):return max(0,b-a if i%2==0 else a-b)
def save(name,rows):
 with open(name,'w',newline='',encoding='utf8') as f:
  w=csv.DictWriter(f,rows[0]);w.writeheader();w.writerows(rows)
