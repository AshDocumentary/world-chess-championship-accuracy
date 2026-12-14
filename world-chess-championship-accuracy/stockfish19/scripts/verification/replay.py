"""Independent UCI replay. Run with python-chess installed and both pinned engines present."""
import csv,json,hashlib,sqlite3,os,sys,subprocess,random,zipfile
from pathlib import Path
import chess,chess.engine
os.chdir(Path(__file__).resolve().parents[1])
if not __debug__:raise RuntimeError('Enable assertions')
def sha(path):
 with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def connect(p):
 assert not Path(p+'-wal').exists()
 return sqlite3.connect('file:'+p+'?immutable=1',uri=True)
def load_config():
 if Path('engine_configuration.json').exists():
  conf=json.loads(Path('engine_configuration.json').read_text(encoding='utf8'))
  rel=json.loads(Path('latest.json').read_text(encoding='utf8'))
  engines={14:conf['engines']['14'],19:conf['engines']['19']}
  return conf,rel,engines,conf['archive'],conf['asset']
 c19=Path('engine.json') if Path('engine.json').exists() else Path('../config/engine.json')
 c14=Path('../unified/engine.json') if Path('../unified/engine.json').exists() else Path('../../stockfish14/config/engine.json')
 l19=Path('latest.json') if Path('latest.json').exists() else Path('../config/latest.json')
 conf=json.loads(c19.read_text(encoding='utf8'))
 conf14=json.loads(c14.read_text(encoding='utf8'))
 rel=json.loads(l19.read_text(encoding='utf8'))
 asset=next(r for r in rel['assets'] if 'windows-x86' in r['name'])
 engines={14:conf14['engine'],19:conf['engine']}
 return conf,rel,engines,asset['digest'],asset['browser_download_url']
def main():
 conf,rel,engines,archive,asset_url=load_config()
 for k,v in dict(threads_per_worker=1,hash_MiB=8,nodes=100000,multipv=1,ponder=False,tablebases=False,reset='ucinewgame, isready before each prefix',position='startpos moves').items():assert conf[k]==v
 assert 'sha256:'+sha('sf19.zip')==archive
 assert rel['tag_name']=='sf_19' and not rel['prerelease'] and not rel['draft']
 assert [r['digest'] for r in rel['assets'] if r['browser_download_url']==asset_url]==[archive]
 new=connect('state.db')
 old=connect('../unified/checkpoint.db')
 rows=[]
 for ver in (14,19):
  meta=engines[ver]
  path=Path('../sf14/Stockfish-sf_14/src/stockfish.exe' if ver==14 else 'sf19/stockfish/stockfish-windows-x86-64-universal.exe').resolve()
  assert sha(path)==meta['sha256']
  if ver==19:
   with zipfile.ZipFile('sf19.zip') as z:
    with z.open(next(k for k in z.namelist() if k.endswith(path.name))) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha(path)
  ids=[a for a, in new.execute('select id from pos where terminal=0 order by id')]
  early={a for a, in new.execute('select id from ev where ver=? and nodes between 1 and 99999',(ver,))}
  if ver==14:
   for k, in old.execute("select key from scores where n=100000 and json_extract(value,'$.nodes') between 1 and 99999"):
    early.add(new.execute('select id from pos where prefix=?',(k,)).fetchone()[0])
  rng=random.Random(271828+ver)
  regular=[i for i in ids if i not in early]
  picks={rng.choice(regular[i*len(regular)//64:(i+1)*len(regular)//64]) for i in range(64)}
  print('Replaying',ver,len(early),len(picks),flush=True)
  e=chess.engine.SimpleEngine.popen_uci(str(path),creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
  try:
   assert e.id['name']=='Stockfish '+str(ver)
   assert e.options['EvalFile'].default in ('nn-3475407dc199.nnue' if ver==14 else 'nn-1a298aa575a0.nnue',)
   assert e.options['MultiPV'].default==1 and not e.options['Ponder'].default
   e.configure({'Hash':8,'Threads':1,**({'Use NNUE':True} if ver==14 else {})})
   for i in sorted(early|picks):
    k=new.execute('select prefix from pos where id=?',(i,)).fetchone()[0]
    expected=new.execute('select raw,mate,depth,nodes,best from ev where id=? and ver=?',(i,ver)).fetchone()
    if ver==14:
     val=json.loads(old.execute('select value from scores where n=100000 and key=?',(k,)).fetchone()[0])
     base=tuple(val[t] for t in ['raw_cp','mate','depth','nodes'])
     if expected:assert base==expected[:4]
     else:expected=(*base,None)
    b=chess.Board()
    for u in k.split():b.push_uci(u)
    out=e.analyse(b,chess.engine.Limit(nodes=100000),game=object())
    s=out['score'].white()
    result=(s.score(),s.mate(),out['depth'],out['nodes'],out['pv'][0].uci())
    same=expected[:4]==result[:4] and expected[4] in (None,result[4])
    rows.append([ver,i,'below target' if i in early else 'stratified',*expected,*result,same])
    if not same:print('MISMATCH',rows[-1],flush=True)
  finally:e.quit()
 with open('verification/uci_replay.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(['version','position_id','selection']+[p+'_'+k for p in ['saved','replayed'] for k in ['white_cp','white_mate','depth','nodes','best']]+['matches_available_fields']);w.writerows(rows)
 print('Replays',len(rows),'differences',sum(not r[-1] for r in rows))
 assert all(r[-1] for r in rows)
if __name__=='__main__':
 main()
