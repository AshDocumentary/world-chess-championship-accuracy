from pathlib import Path
import csv,os,json,sys,sqlite3,time,hashlib
os.chdir(Path(__file__).resolve().parent)
U=Path('../unified');E=Path('../research/evidence')
def read(p):
 with open(p,encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
def dump(p,d):Path(p).write_text(json.dumps(d,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf8')
def write(p,rows):
 it=iter(rows);a=next(it)
 with open(p,'w',encoding='utf8',newline='') as f:
  w=csv.DictWriter(f,a.keys());w.writeheader();w.writerow(a);w.writerows(it)
def sha(p):return hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
def log(*a):
 s=time.strftime('%Y-%m-%d %H:%M:%S')+' '+' '.join(map(str,a))
 print(s,flush=True)
 with open('analysis_progress.log','a',encoding='utf8') as f:print(s,file=f)
orig=list(read(U/'champion_rankings_unified.csv'))
def short(n):return n.split()[0] if n.startswith(('Gukesh','Ding')) else n.split()[-1]
names={short(a['champion']):a['champion'] for a in orig}
G={a['id']:a for a in read(E/'games.csv')}
def db():
 d=sqlite3.connect('state.db',timeout=60)
 d.execute('pragma journal_mode=WAL');d.execute('pragma synchronous=NORMAL')
 return d
def loss(i,a,b):return max(0,(a-b)*(1 if i%2 else -1))
def clip(c,m):return max(-1000,min(1000,c)) if c is not None else (1000 if m>0 else -1000)
def jsonread(p):return json.loads(Path(p).read_text(encoding='utf8'))
