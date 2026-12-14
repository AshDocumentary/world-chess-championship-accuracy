from engine import *
import collections
assert sha=='de7a4940482f655b18e038297304df585122a21032698ef458390039dc47268f'
P='Steinitz Euwe Tal Lasker Alekhine Botvinnik Smyslov Spassky Petrosian Capablanca Fischer Karpov Kasparov Anand Kramnik Carlsen Ding Gukesh Sindarov'.split()
names=dict(zip(P,[r['Champion'] for r in csv.DictReader(open('../research/champion_rankings.csv',encoding='utf8'))]))
assert all(p in names[p] for p in P)
G={g['id']:g for g in games}
assert len(G)==len(games)==1055
by={p:[g for g,r in G.items() if p in (r['white'],r['black'])] for p in P}
sample=sorted({a[(2*j+1)*len(a)//8] for a in by.values() for j in range(4)})
M={};seen=set()
for g,r in G.items():
 b=chess.Board();seq=[];M[g]=[]
 for i,s in enumerate(r['san'].split(),1):
  seq.append(b.push_san(s).uci())
  if 2<=i<=int(r['used'])+2:
   M[g].append(' '.join(seq))
 assert len(seq)==int(r['plies']) and len(M[g])<=199 and tuple(seq) not in seen
 seen.add(tuple(seq))
assert sum(len(a)-1 for a in M.values())==88656
def player(g,i):return G[g]['white' if i%2 else 'black']
def positions(gs):return list(dict.fromkeys(k for g in gs for k in M[g]))
def scores(n,g):return [cache[n,k]['cp'] for k in M[g]]
def totals(n,gs):
 d={p:{} for p in P}
 for g in gs:
  v=scores(n,g)
  for i,(a,b) in enumerate(zip(v,v[1:]),3):
   p=player(g,i)
   if p in P:
    pair=d[p].setdefault(g,[0,0]);pair[0]+=loss(i,a,b);pair[1]+=1
 return d
def avg(a):return sum(x for x,y in a.values())/sum(y for x,y in a.values())
def rates(n,gs):return {p:avg(a) for p,a in totals(n,gs).items()}
def ranks(d):
 a=sorted(d,key=d.get)
 return {p:a.index(p)+1 for p in a}
def run(n,ks):
 todo=[k for k in ks if (n,k) not in cache]
 start=time.monotonic()
 log(n,len(todo),'new')
 for idx in range(0,len(todo),256):
  jobs={pool.submit(worker,n,k):k for k in todo[idx:idx+256]}
  for f in as_completed(jobs):
   k=jobs[f];v=f.result()
   with db:db.execute('insert into scores values(?,?,?,?)',(sha,n,k,json.dumps(v)))
   cache[n,k]=v
  if idx%5120==0 and idx:log(idx,round(time.monotonic()-start))
 return len(todo)/(time.monotonic()-start)
def main():
 ks=positions(sample);allkeys=positions(G)
 log('pilot games',len(sample),'pilot keys',len(ks),'full keys',len(allkeys))
 if Path('../sf14/checkpoint.db').is_file():
  old=sqlite3.connect('file:../sf14/checkpoint.db?mode=ro',uri=True)
  with db:
   for k,v in old.execute('select key,value from scores where engine=? and n=350000',(sha,)):
    if (350000,k) not in cache:
     cache[350000,k]=json.loads(v)
     db.execute('insert into scores values(?,?,?,?)',(sha,350000,k,v))
  old.close()
 budgets=[100000,200000,350000]
 ratesec={}
 for n in budgets:
  speed=run(n,ks);fn=Path(str(n)+'.speed')
  if speed and not fn.exists():fn.write_text(str(speed))
  ratesec[n]=float(fn.read_text()) if fn.exists() else 0
 ref=rates(350000,sample);rr=ranks(ref)
 tests=[]
 for n in budgets:
  a=rates(n,sample);r=ranks(a)
  rho=1-sum((r[p]-rr[p])**2 for p in P)/1140
  med=st.median(abs(cache[n,k]['cp']-cache[350000,k]['cp']) for k in ks)
  diff=st.mean(abs(a[p]-ref[p]) for p in P)
  tests.append(dict(nodes=n,rho=rho,median_cp=med,mean_acpl_difference=diff,positions_per_second=ratesec[n],passed=rho>=.90 and med<=15 and diff<=2.5))
 save('pilot.csv',tests)
 n=next(t['nodes'] for t in tests if t['passed'])
 h=350000 if n<350000 else 700000
 eta=((len(allkeys)-len(ks))+(len(ks)*2 if h==700000 else 0))/ratesec[n]/60
 Path('plan.json').write_text(json.dumps(dict(pilot=sample,n=n,h=h,tests=tests,eta_min=eta)))
 log('Selected',n,'minutes',round(eta,1),tests)
 run(n,allkeys)
 if h==700000:run(h,ks)
 log('FINISHED')
if __name__=='__main__':
 pool=ThreadPoolExecutor(6)
 try:main()
 finally:
  pool.shutdown(cancel_futures=True)
  for e in engines:e.quit()
