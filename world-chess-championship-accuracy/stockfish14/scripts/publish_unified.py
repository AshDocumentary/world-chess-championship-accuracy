from unify import *
import random,zipfile,itertools,math,shutil
plan=json.loads(Path('plan.json').read_text())
assert plan['pilot']==sample
n,h=plan['n'],plan['h']
B=sorted(set([100000,200000,350000,h]))
def dump(path,data):Path(path).write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')
def doc(path,s):Path(path).write_text(s.strip()+'\n',encoding='utf8')
def raw(path,budgets,gs):
 count=0
 with open(path,'w',newline='',encoding='utf8') as f:
  w=csv.writer(f);w.writerow('game year ply mover san target_nodes raw_white_cp white_mate clipped_white_cp depth nodes seconds before_cp loss_cp'.split())
  for b in budgets:
   for g in gs:
    san=G[g]['san'].split()
    prev=None
    for i,k in enumerate(M[g],2):
     v=cache[b,k];x=v['cp'];mate=v['mate'];c=v['raw_cp']
     assert (mate is None)!=(c is None)
     assert x==(max(-1000,min(1000,c)) if mate is None else (1000 if mate>0 else -1000))
     if v['nodes'] is None:
      assert g=='2007-10' and i==len(san) and x==0
      board=chess.Board()
      for u in k.split():board.push_uci(u)
      assert board.is_stalemate()
     else:assert v['nodes']>0 and v['depth']>0,(g,i,v)
     w.writerow([g,g[:4],i,player(g,i),san[i-1],b,c,mate,x,v['depth'],v['nodes'],v['seconds'],prev,None if prev==None else loss(i,prev,x)])
     prev=x;count+=1
 return count
assert raw('unified_stockfish_analysis.csv',[n],G)==89711
raw('pilot_evaluations.csv',[b for b in B if b!=n],sample)
d=totals(n,G);a=rates(n,G);order=sorted(P,key=a.get)
assert len(order)==19
# Cross-check the exported rows without relying on the aggregation routines.
verify=collections.defaultdict(list);last={}
for r in csv.DictReader(open('unified_stockfish_analysis.csv')):
 g=r['game'];i=int(r['ply']);x=int(r['clipped_white_cp'])
 assert int(r['target_nodes'])==n
 if i==2:assert g not in last and not r['loss_cp']
 else:
  j,y=last[g];assert j==i-1 and y==int(r['before_cp'])
  cp=max(0,(y-x)*(1 if i%2 else -1))
  assert cp==int(r['loss_cp'])
  verify[G[g]['white' if i%2 else 'black']].append(cp)
 last[g]=(i,x)
assert all(last[g][0]==int(G[g]['used'])+2 for g in G)
assert sum(map(len,verify.values()))==88656 and sum(len(verify[p]) for p in P)==67178
assert all(abs(st.mean(verify[p])-a[p])<1e-9 and set(by[p])==set(d[p]) for p in P)
# Resample whole games jointly, preserving shared games and side weighting.
rng=random.Random(190026)
obs=[[(p,d[p][g]) for p in P if g in d[p]] for g in G]
boots={p:[] for p in P}
for rep in range(10000):
 sums=dict.fromkeys(P,0);counts=dict.fromkeys(P,0)
 for game in rng.choices(obs,k=len(obs)):
  for p,(x,t) in game:sums[p]+=x;counts[p]+=t
 if min(counts.values())==0:continue
 for p in P:boots[p].append(sums[p]/counts[p])
def ci(values):
 s=sorted(values)
 return [round(s[int((len(s)-1)*q)],4) for q in (.025,.975)]
rank=[]
for j,p in enumerate(order,1):
 lo,up=ci(boots[p])
 rank.append(dict(rank=j,champion=names[p],games=len(d[p]),moves=len(verify[p]),total_loss_cp=sum(verify[p]),acpl=round(a[p],4),bootstrap_low=lo,bootstrap_high=up,nodes=n))
save('champion_rankings_unified.csv',rank);dump('champion_rankings_unified.json',rank)
ratesB={b:rates(b,sample) for b in B}
sens=[]
for p in order:
 z=totals(n,sample)[p]
 sens.append(dict(champion=names[p],sample_games=len(z),sample_moves=sum(y for x,y in z.values()),**{f'acpl_{b}':round(ratesB[b][p],4) for b in B},change=round(ratesB[h][p]-ratesB[n][p],4)))
save('sensitivity_analysis.csv',sens)
pairs=[]
for p,q in itertools.combinations(order,2):
 lo,hi=ci([y-x for x,y in zip(boots[p],boots[q])])
 base=ratesB[n][q]-ratesB[n][p];high=ratesB[h][q]-ratesB[h][p]
 pairs.append(dict(first=names[p],second=names[q],acpl_gap=round(a[q]-a[p],4),bootstrap_low=lo,bootstrap_high=hi,sample_primary_gap=round(base,4),sample_higher_gap=round(high,4),sample_reversal=base*high<0))
save('pairwise_uncertainty.csv',pairs)
close=[r for r in pairs if r['acpl_gap']<=1]
dump('documentary_data.json',dict(metric='ACPL, lower is better',scope='Classical title play 1886–2026 only',primary_nodes=n,higher_nodes=h,ranking=rank,close_pairs=close,sensitivity=sens,caution='Game resampling measures dependence on the games selected. Close ranks can change with search effort.'))
doc('engine_configuration.md',f"""
# Stockfish 14 NNUE
Windows AVX2 build from sf_14 with embedded nn-3475407dc199.nnue. SHA-256 of executable {sha}. Python 3.13 and chess 1.11.2. Six concurrent UCI processes, one thread and 8 MiB hash each, no external tablebases. Every uncached search uses a fresh game token to issue ucinewgame and reset search state. Standard start plus actual UCI sequence preserves repetition history. Cache key includes binary hash, node target and the entire prefix. SQLite commits after each completed response. Use this database only with this configuration.

Primary limit {n:,} nodes per position. Actual counts can vary with engine stopping behavior. Higher check {h:,} nodes. All pilot-only evaluations are separate. The retained pilot at the primary limit is reused. Matching 350k searches from the previous installation are reused only at 350k.

To reproduce, keep the project directory layout. Use the sf14 virtual environment and Stockfish-sf_14/src/stockfish.exe under sf14. From unified run unify.py, then publish_unified.py. The existing engine.py contains the reused worker. Re-running unify.py resumes its local checkpoint. The ZIP includes raw scores, scripts and original inputs, excluding binaries, virtual environment and local database.
""")
doc('methodology.md',f"""
# Unified championship comparison
The [game ledger](../research/evidence/games.csv) comes from the archived PGNs. Follow the original [eligibility decisions](../research/methodology.md) through the classical split and reunification. Include all title appearances, both title tournaments, challengers and losing defenses. All players are analyzed. Only the 19 classical champions appear in the ranking.

Use the same 88,656 eligible decisions as before. Ply two is the baseline. Begin scoring at ply three and stop at ply 200 or the ledger endpoint. Three final plies lacking original tags remain outside the scoring mask (1929–08, 2024–07, 2024–09). Include forced replies. Use integer White scores clipped to ±1,000 cp, with signed mates at the bounds. White loses max(0, previous minus current), Black the reverse. Divide summed loss by all eligible moves. Sort unrounded player means ascending.

## Pilot
For each champion pick four games halfway through each quarter of their ordered ledger using floor((2j+1)N/8) for j=0 through 3. Take the union and include both sides. This samples all 19 and allows players more than four games via opponents. For each candidate compare against 350k on identical games. Require Spearman rank correlation at least .90, median clipped score difference at most 15 cp in absolute value across unique prefixes, and mean absolute player ACPL deviation at most 2.5. Use the first passing budget in ascending order. The 350k comparison against itself is a fallback, not evidence of convergence. No champion identity enters the rule. Higher checks reuse the same games and remain separate. See plan.json for game IDs.

## Interpretation
Resample all 1,055 whole games jointly with replacement 10,000 times (seed 190026), preserving shared opponents. Recompute move-weighted ACPL. Report empirical 2.5th and 97.5th percentiles for player scores and paired differences. Positive gaps mean the second player lost more. These descriptive intervals measure variation with game selection. They do not account for within-match dependence, era, opponent strength, time controls, engine bias or multiple comparisons. The observed archive is a census under these rules. The one-cp threshold flags close pairs for discussion. All 171 pairs receive the same tests. A change of order on the pilot does not establish a reversal in the full corpus.
""")
doc('data_validation.md',f"""
# Checks passed
The original ledger excluded ten disputed games, twelve rapid games and two forfeits from 1,079 records. No blitz games entered. Replayed all 1,055 legal mainlines and checked uniqueness by complete UCI sequence. Used {len(positions(G)):,} distinct prefixes for 89,711 position rows including baselines. The primary export contains only the {n:,} node target. Confirmed raw score conversion, positive search depths and node counts for searched positions (2007-10 ends in verified stalemate with score zero and no reported node count), continuous ply indices and adjacent scores. Independently recomputed all exported losses and 19 aggregates. The 88,656 decisions include 67,178 by champions. Game counts overlap whenever both opponents were champions.

The higher-budget comparison uses exactly {len(sample)} games from the pilot. There are {len(boots[P[0]])} complete bootstrap replicates. Original archived evaluations were never used as primary scores. See the [source validation](../research/data_validation.md).
""")
doc('research_sources.md',"""
# Sources
- [Archive register and original match references](../research/research_sources.md). The pinned archive is included in research/evidence/historical.zip. The extracted game ledger and exclusions are included alongside it.
- [Official Stockfish 14 release](https://github.com/official-stockfish/Stockfish/releases/tag/sf_14) and [NNUE weights](https://github.com/official-stockfish/networks/blob/master/nn-3475407dc199.nnue).
- [Engine configuration and reproduction](engine_configuration.md). This project's raw engine outputs underpin all numerical rankings. Earlier broadcast and calibration statistics are historical context only.
""")
report=f"""# Stockfish 14 and the 19 classical world champions

{names[order[0]]} recorded the lowest average centipawn loss in classical title games under a common {n:,}-node search. The ranking describes these games. It cannot establish overall playing strength across eras.

| Rank | Champion | Games | Decisions | ACPL | Game resampling range (95%) |
|---:|---|---:|---:|---:|---:|
"""+'\n'.join('| {rank} | {champion} | {games} | {moves} | {acpl:.3f} | {bootstrap_low:.2f}–{bootstrap_high:.2f} |'.format(**r) for r in rank)+"""

## Search sensitivity
| Target nodes | Rank correlation vs 350k | Median score difference in cp | Mean player ACPL deviation | Positions/s |
|---:|---:|---:|---:|---:|
"""+'\n'.join('| {nodes} | {rho:.3f} | {median_cp} | {mean_acpl_difference:.3f} | {positions_per_second:.1f} |'.format(**t) for t in plan['tests'])+f"""

The pilot covers {len(sample)} games. The {n:,} versus {h:,} node comparison reverses {sum(r['sample_reversal'] for r in close)} of the {len(close)} pairs separated by at most one ACPL in the full ranking. Compare only matched pilot scores when judging search sensitivity.

## Close results
Gap = second player minus first. A resampling range spanning zero suggests the observed order depends on which games are included.

| First | Second | Full gap | 95% range | Pilot gap at {n:,} | Pilot gap at {h:,} |
|---|---|---:|---:|---:|---:|
"""+'\n'.join('| {first} | {second} | {acpl_gap:.3f} | {bootstrap_low:.2f} to {bootstrap_high:.2f} | {sample_primary_gap:.3f} | {sample_higher_gap:.3f} |'.format(**r) for r in close)+"""

See [methodology](methodology.md), [all pairwise comparisons](pairwise_uncertainty.csv), [validation](data_validation.md) and [source register](research_sources.md). For documentary use, identify classical World Championship games and ACPL in the opening explanation. Treat tightly clustered players as peers.
"""
doc('research_report.md',report)
files=[Path(p) for p in 'engine.py unify.py publish_unified.py pilot.csv plan.json progress.log pilot_evaluations.csv champion_rankings_unified.csv champion_rankings_unified.json unified_stockfish_analysis.csv engine_configuration.md sensitivity_analysis.csv methodology.md research_report.md data_validation.md documentary_data.json research_sources.md pairwise_uncertainty.csv'.split()]
files+=[Path('../research')/p for p in ['research_sources.md','methodology.md','data_validation.md','champion_rankings.csv','evidence/historical.zip','evidence/games.csv','evidence/excluded.csv','evidence/calculate.py','evidence/snapshot2021.zip']]
dest=Path('../stockfish_all19_unified.zip')
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
 for f in files:z.write(f,f.resolve().relative_to(Path('..').resolve()))
with zipfile.ZipFile(dest) as z:assert z.testzip()==None and len(z.namelist())==len(files)
print(report[:2100].encode('ascii','replace').decode())

