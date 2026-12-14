"""Independent statistical audit from reconstructed game rows. No project imports."""
from pathlib import Path
import os,csv,collections,random,statistics as stats,itertools,json,math
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
os.chdir(Path(__file__).resolve().parents[1])
if not __debug__:raise RuntimeError('Enable assertions')
def rows(p):
 with open(p,encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
def read(p):return json.loads(Path(p).read_text(encoding='utf8'))
def save(p,data):
 with open('verification/'+p,'w',newline='',encoding='utf8') as f:
  w=csv.DictWriter(f,data[0].keys());w.writeheader();w.writerows(data)
def check(a,b):
 assert set(a)==set(b),(set(a)^set(b))
 for k,v in b.items():
  if v is None:assert a[k] in (None,''),(a,k,v)
  elif isinstance(v,(str,bool)):assert str(a[k])==str(v),(a,k,v)
  else:assert abs(float(a[k])-v)<5.00001e-7,(k,a[k],v,a)
def bounds(v):
 # Empirical inverse ranks at floor(9999*q), counting from zero.
 z=np.sort(v)
 return float(z[249]),float(z[9749])
def rnd(v):return round(float(v),6)
def rate(x):return rnd(100*np.count_nonzero(x)/len(x))
def rank(x):return {p:1+sum(q<x[p] for q in x.values()) for p in x}
V=Path('verification')
ledger=[r['id'] for r in rows('../research/evidence/games.csv')]
ids={k:j for j,k in enumerate(ledger)}
players=sorted(r['champion'] for r in rows('../unified/champion_rankings_unified.csv'))
lookup={p.split()[0] if p.startswith(('Ding ','Gukesh ')) else p.split()[-1]:p for p in players}
tests={'A':(14,2),'B':(14,11),'C':(14,15),'D':(19,2),'E':(19,11),'F':(19,15)}
counts=collections.Counter();games=collections.defaultdict(set);valid=collections.defaultdict(list);first={}
for r in rows(V/'reconstructed.csv'):
 for c,(eng,start) in tests.items():
  if int(r['fullmove'])<start:continue
  gid=r['game'];games[c].add(gid);counts[c]+=1
  if (c,gid) not in first:
   assert int(r['fullmove'])==start and r['color']=='white'
   first[c,gid]=True
  if r['player'] in lookup:
   valid[c,lookup[r['player']]].append((ids[gid],int(r[f'sf{eng}_loss']),int(r[f'sf{eng}_equal'])))
assert (len(games['F']),counts['F'],sum(len(valid['F',p]) for p in players))==(1045,61270,46265)
# Each bootstrap replicate selects integer indices directly, with duplicates.
# Summing only the selected game contributions avoids the production weight matrix.
rng=random.Random(190026)
n=len(ledger)
draws=np.fromiter((int(n*rng.random()) for _ in range(n*10000)),dtype=np.int16,count=n*10000).reshape(10000,n)
summary={};boot={};bsrank={};actual={};output=[];expected_scope={}
for c,(eng,start) in tests.items():
 totals=np.zeros((n,19,2),dtype=np.int32)
 table={};score={};equal={}
 for j,p in enumerate(players):
  obs=valid[c,p];x=[r[1] for r in obs];hits=sum(r[2] for r in obs)
  bins=collections.defaultdict(list)
  for game,val,hit in obs:bins[game].append(val)
  for g,v in bins.items():totals[g,j]=[sum(v),len(v)]
  equal[p]=stats.mean([stats.mean(v) for v in bins.values()]);score[p]=stats.mean(x)
  table[p]=dict(experiment=c,champion=p,games=len(bins),moves=len(x),total_loss_cp=sum(x),acpl=rnd(score[p]),median_cp=stats.median(x),sd_population_cp=rnd(stats.pstdev(x)),exact_matches=hits,best_match_pct=rnd(100*hits/len(x)),game_weighted_acpl=rnd(equal[p]),game_minus_move=rnd(equal[p]-score[p]))
  for t in (50,100,200):table[p][f'pct_ge_{t}cp']=rnd(100*sum(l>=t for l in x)/len(x))
 ranks=rank(score);gamerank=rank(equal)
 assert len(set(ranks.values()))==19
 sampled=np.empty((10000,19))
 for lo in range(0,10000,100):
  block=totals[draws[lo:lo+100]].sum(axis=1)
  assert block[:,:,1].min()>0
  sampled[lo:lo+100]=block[:,:,0]/block[:,:,1]
 expected_scope[c]=dict(engine=eng,first_ply=2*start-1,games=len(games[c]),all_moves=counts[c],champion_moves=int(totals[:,:,1].sum()))
 for j,p in enumerate(players):
  s=sampled[:,j]
  bsrank[c,p]=b=1+np.sum(sampled<s[:,None],axis=1)
  boot[c,p]=s;actual[c,p]=score[p]
  low,high=bounds(s);bl,bh=bounds(b)
  a=table[p];summary[c,p]=a
  a.update(rank=ranks[p],rank_gain_vs_A=summary['A',p]['rank']-ranks[p] if c!='A' else 0,game_weighted_rank=gamerank[p],normalized_rank_pct=rnd(100*(19-ranks[p])/18),acpl_low95=rnd(low),acpl_high95=rnd(high),rank_low95=int(bl),rank_high95=int(bh),bootstrap_first_pct=rate(b==1),bootstrap_top3_pct=rate(b<=3),bootstrap_same_rank_pct=rate(b==ranks[p]))
 file='rankings_'+('stockfish14' if eng==14 else 'new_stockfish')+'_'+{2:'original',11:'exclude10',15:'exclude14'}[start]+'.csv'
 ordered=sorted(table.values(),key=lambda r:r['rank'])
 for saved,recalc in zip(rows(file),ordered,strict=True):check(saved,recalc)
 output.extend(ordered)
 print(c,'verified',expected_scope[c])
save('independent_player_summaries.csv',output)
for i,r in enumerate(rows('../unified/champion_rankings_unified.csv'),1):
 p=r['champion'];a=summary['A',p]
 assert i==int(r['rank'])==a['rank'] and int(r['nodes'])==100000
 assert all(int(r[k])==a[k] for k in ['moves','games','total_loss_cp'])
 assert float(r['acpl'])==round(actual['A',p],4)
 assert list(map(lambda x:round(x,4),bounds(boot['A',p])))==[float(r['bootstrap_low']),float(r['bootstrap_high'])]
assert i==19
comp=read('ranking_comparison.json');doc=read('documentary_data.json')
assert doc['primary']==comp['primary']=='F' and comp['scope']==expected_scope==doc['scope']
assert doc['ranking_tables']==comp['rankings'] and doc['primary_results']==comp['rankings']['F']
assert doc['paired_changes']==comp['effects'] and doc['rank_paths']==comp['comparisons'] and doc['correlations']==comp['correlations']
assert doc['archive_games']==1055 and doc['settings']['nodes']==100000 and doc['settings']['bootstrap_game_draws']==10000
for c in tests:
 assert len(comp['rankings'][c])==19
 for i,a in enumerate(comp['rankings'][c],1):
  assert i==a['rank']
  check(a,summary[c,a['champion']])
def crossfile(file,key,total):
 pairs=list(zip(rows(file),comp[key],strict=True));assert len(pairs)==total
 for x,y in pairs:check(x,y)
for f,k,nrows in [('rank_correlations','correlations',15),('effects','effects',285),('paired_gaps','pairs',1026),('ranking_comparison','comparisons',19)]:crossfile(f+'.csv',k,nrows)
def overlap(c,p,q):
 return all(summary[c,x]['acpl_low95']<=summary[c,y]['acpl_high95'] for x,y in [(p,q),(q,p)])
def order(c):return sorted(players,key=lambda p:actual[c,p])
def cirows():
 for c in tests:
  for p in order(c):
   a=summary[c,p]
   yield dict(**{k:a[k] for k in ['experiment','champion','rank','acpl','acpl_low95','acpl_high95','rank_low95','rank_high95']},overlap_with=' | '.join(q for q in order(c) if q!=p and overlap(c,p,q)))
for a,b in zip(rows('confidence_intervals.csv'),cirows(),strict=True):check(a,b)
remaining={(c,p,q) for c in tests for p,q in itertools.combinations(order(c),2)}
for r in comp['pairs']:
 c,p,q=r['experiment'],r['first'],r['second'];remaining.remove((c,p,q))
 d=boot[c,q]-boot[c,p];lo,hi=bounds(d)
 check(r,dict(experiment=c,first=p,second=q,gap_cp=rnd(actual[c,q]-actual[c,p]),ci_low=rnd(lo),ci_high=rnd(hi),overlapping_marginal_intervals=overlap(c,p,q),includes_zero=lo<=0<=hi,first_lower_pct=rate(d>0)))
assert not remaining
adj=[r for r in comp['pairs'] if r['experiment']=='F' and summary['F',r['first']]['rank']+1==summary['F',r['second']]['rank']]
assert adj==doc['adjacent_gaps'] and adj[0]==doc['leader_gap']
remaining={(c,d,p) for c,d in itertools.combinations(tests,2) for p in players}
for r in comp['effects']:
 c,d,p=r['first'],r['second'],r['champion'];remaining.remove((c,d,p))
 a,b=summary[c,p],summary[d,p]
 lo,hi=bounds(bsrank[c,p]-bsrank[d,p])
 same=tests[c][0]==tests[d][0]
 u,v=bounds(boot[d,p]-boot[c,p]) if same else (None,None)
 check(r,dict(first=c,second=d,champion=p,rank_gain=a['rank']-b['rank'],gain_low95=int(lo),gain_high95=int(hi),match_percentage_point_change=rnd(b['best_match_pct']-a['best_match_pct']),within_engine_acpl_change=rnd(b['acpl']-a['acpl']) if same else None,change_low95=rnd(u) if same else None,change_high95=rnd(v) if same else None))
assert not remaining
for pair,r in zip(itertools.combinations(tests,2),comp['correlations'],strict=True):
 x,y=pair
 xx,yy=[[summary[c,p]['rank'] for p in players] for c in pair]
 delta=[abs(a-b) for a,b in zip(xx,yy)]
 check(r,dict(first=x,second=y,spearman=rnd(stats.correlation(xx,yy)),changed=sum(t!=0 for t in delta),mean_absolute_shift=rnd(stats.mean(delta)),max_shift=max(delta)))
assert sorted(r['champion'] for r in comp['comparisons'])==players
for r in comp['comparisons']:
 p=r['champion'];a={'champion':p}
 for c in tests:
  for k in ('rank','acpl','rank_gain_vs_A','best_match_pct','game_weighted_rank'):a[c+'_'+k]=summary[c,p][k]
 for x,y in ['AB','AC','BC','DE','DF','EF','AD','BE','CF','AF']:a[x+y+'_rank_gain']=a[x+'_rank']-a[y+'_rank']
 check(r,a)
result=dict(status='PASS',configuration_scopes=expected_scope,summary_rows=len(output),original_ranks=i,score_and_rank_intervals=228,paired_gaps=1026,paired_rank_changes=285,within_engine_change_intervals=114,correlations=15,adjacent_F_containing_zero=sum(r['includes_zero'] for r in adj),primary_gap=adj[0])
(V/'statistics.json').write_text(json.dumps(result,indent=2))
print(result)
