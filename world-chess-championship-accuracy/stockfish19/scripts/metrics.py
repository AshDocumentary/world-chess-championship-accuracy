from common import *
import random,itertools,collections
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
keys=list(names);games=list(G);gi={g:i for i,g in enumerate(games)}
labels='ABCDEF'
files=['rankings_'+e+'_'+t+'.csv' for e in ['stockfish14','new_stockfish'] for t in ['original','exclude10','exclude14']]
def rounded(x):return round(float(x),6)
def ci(v):
 low,high=np.quantile(v,[.025,.975],method='lower')
 return [rounded(low),rounded(high)]
def samples():
 rng=random.Random(190026);n=len(G)
 draws=np.empty((10000,n),np.int16)
 for row in draws:row[:]=np.bincount(rng.choices(range(n),k=n),minlength=n)
 return draws
def compute(path=None):
 # With no export, independently calculate SF14 threshold effects as a preflight.
 data={c:{p:[] for p in names} for c in (labels if path else 'ABC')}
 counts=[0,0,0];gamesets=[set(),set(),set()]
 for a in read(path or U/'unified_stockfish_analysis.csv'):
  i=int(a['ply']);p=a['mover'];g=a['game']
  for j,bound in enumerate([3,21,29]):
   if i<bound:continue
   counts[j]+=1;gamesets[j].add(g)
   if p not in names:continue
   if path:
    for tag,c in [('sf14',labels[j]),('sf19',labels[j+3])]:
     data[c][p].append((gi[g],int(a[tag+'_loss_cp']),int(a[tag+'_match'])))
   else:data[labels[j]][p].append((gi[g],int(a['loss_cp']),-1))
 assert counts[0]==88656
 draws=samples()
 results={};S={};R={};pairs=[];intervals=[];sample={}
 for c,group in data.items():
  j=labels.index(c)%3
  sample[c]=dict(engine=14 if c<'D' else 19,first_ply=[3,21,29][j],games=len(gamesets[j]),all_moves=counts[j],champion_moves=sum(len(a) for a in group.values()))
  rows={};scores=[]
  for p,values in group.items():
   g,x,m=np.array(values).T
   ids,idx=np.unique(g,return_inverse=True)
   cnt=np.bincount(idx);total=np.bincount(idx,weights=x)
   gw=(total/cnt).mean()
   w=draws[:,ids].astype(float)
   denom=w@cnt
   assert np.all(denom>0)
   b=(w@total)/denom;scores.append(b)
   lo,hi=ci(b)
   row=dict(experiment=c,champion=names[p],games=len(ids),moves=len(x),total_loss_cp=int(x.sum()),acpl=rounded(x.mean()),median_cp=rounded(np.median(x)),sd_population_cp=rounded(x.std()),**{'pct_ge_'+str(t)+'cp':rounded(100*(x>=t).mean()) for t in (50,100,200)},best_match_pct=rounded(100*m.mean()) if path else None,exact_matches=int(m.sum()) if path else None,acpl_low95=lo,acpl_high95=hi,game_weighted_acpl=rounded(gw),game_minus_move=rounded(gw-x.mean()))
   if c=='A':
    a=orig[keys.index(p)]
    assert round(x.mean(),4)==float(a['acpl']) and [round(v,4) for v in (lo,hi)]==[float(a['bootstrap_low']),float(a['bootstrap_high'])],(p,lo,hi)
   rows[p]=row
  S[c]=s=np.array(scores)
  ranks=1+np.argsort(np.argsort(s,axis=0,kind='stable'),axis=0,kind='stable')
  for i,k in itertools.combinations(range(19),2):
   tied=s[i]==s[k];ranks[i,tied]=np.minimum(ranks[i,tied],ranks[k,tied]);ranks[k,tied]=ranks[i,tied]
  R[c]=ranks
  order=sorted(keys,key=lambda p:rows[p]['total_loss_cp']/rows[p]['moves'])
  bygame=sorted(keys,key=lambda p:rows[p]['game_weighted_acpl'])
  for i,p in enumerate(keys):
   rank=order.index(p)+1;l,h=ci(ranks[i])
   rows[p].update(rank=rank,rank_gain_vs_A=i+1-rank,normalized_rank_pct=rounded(100*(19-rank)/18),game_weighted_rank=bygame.index(p)+1,rank_low95=int(l),rank_high95=int(h),bootstrap_first_pct=rounded(100*(ranks[i]==1).mean()),bootstrap_top3_pct=rounded(100*(ranks[i]<=3).mean()),bootstrap_same_rank_pct=rounded(100*(ranks[i]==rank).mean()))
   if c=='A':assert rank==i+1
  results[c]=[rows[p] for p in order]
  for p in order:
   a=rows[p];overlaps=[]
   for q in order:
    if p==q:continue
    z=rows[q];overlap=max(a['acpl_low95'],z['acpl_low95'])<=min(a['acpl_high95'],z['acpl_high95'])
    if overlap:overlaps.append(names[q])
    if a['rank']>z['rank']:continue
    diff=s[keys.index(q)]-s[keys.index(p)];lo,hi=ci(diff)
    pairs.append(dict(experiment=c,first=names[p],second=names[q],gap_cp=rounded(z['total_loss_cp']/z['moves']-a['total_loss_cp']/a['moves']),ci_low=lo,ci_high=hi,overlapping_marginal_intervals=bool(overlap),includes_zero=bool(lo<=0<=hi),first_lower_pct=rounded((diff>0).mean()*100)))
   intervals.append({**{k:a[k] for k in ('experiment','champion','rank','acpl','acpl_low95','acpl_high95','rank_low95','rank_high95')},'overlap_with':' | '.join(overlaps)})
  if path:write(files[labels.index(c)],results[c])
  else:print(c,sample[c],[(a['champion'],a['rank_gain_vs_A']) for a in results[c][:5]])
 if not path:return
 write('confidence_intervals.csv',intervals);write('paired_gaps.csv',pairs)
 maps={c:{r['champion']:r for r in t} for c,t in results.items()}
 comparison=[];corr=[];effects=[]
 for p in names.values():
  row={'champion':p}
  for c in labels:
   a=maps[c][p]
   for k in ['rank','acpl','rank_gain_vs_A','best_match_pct','game_weighted_rank']:row[c+'_'+k]=a[k]
  for x,y in ['AB','AC','BC','DE','DF','EF','AD','BE','CF','AF']:row[x+y+'_rank_gain']=row[x+'_rank']-row[y+'_rank']
  comparison.append(row)
 for x,y in itertools.combinations(labels,2):
  changes=[a[x+'_rank']-a[y+'_rank'] for a in comparison]
  corr.append(dict(first=x,second=y,spearman=rounded(1-sum(d*d for d in changes)/1140),changed=sum(d!=0 for d in changes),mean_absolute_shift=rounded(np.mean(np.abs(changes))),max_shift=max(map(abs,changes))))
  for i,p in enumerate(names.values()):
   a,b=maps[x][p],maps[y][p]
   rg=R[x][i]-R[y][i];l,h=ci(rg);same=(x<'D')==(y<'D')
   u,v=ci(S[y][i]-S[x][i]) if same else (None,None)
   effects.append(dict(champion=p,first=x,second=y,rank_gain=changes[i],gain_low95=int(l),gain_high95=int(h),match_percentage_point_change=rounded(b['best_match_pct']-a['best_match_pct']),within_engine_acpl_change=rounded(b['acpl']-a['acpl']) if same else None,change_low95=u,change_high95=v))
 write('ranking_comparison.csv',comparison);write('rank_correlations.csv',corr);write('effects.csv',effects)
 out=dict(primary='F',scope=sample,rankings=results,comparisons=comparison,correlations=corr,effects=effects,pairs=pairs)
 dump('ranking_comparison.json',out)
 log('All statistics complete')
if __name__=='__main__':compute(None if '--check' in sys.argv else 'move_evaluations.csv')
