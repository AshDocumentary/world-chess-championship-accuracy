from common import *
import statistics as st,collections,zipfile,math
from metrics import files,labels
def verify(o):
 # Independent aggregation from the CSV, including player-game weighting.
 stats=collections.defaultdict(list)
 n=0
 for a in read('move_evaluations.csv'):
  n+=1
  i=int(a['ply'])
  assert 3<=i<=200
  assert a['mover']==G[a['game']]['white' if i%2 else 'black']
  for t,tests in [('sf14','ABC'),('sf19','DEF')]:
   l=int(a[t+'_loss_cp'])
   assert l==loss(i,*[int(a[t+'_'+k+'_clipped_white_cp']) for k in ['before','after']])
   if a['mover'] not in names:continue
   match=int(a[t+'_best_uci']==a['uci'])
   assert a[t+'_best_uci'] and int(a[t+'_match'])==match
   for c,k in zip(tests,[3,21,29]):
    if i>=k:stats[c,names[a['mover']]].append((l,match,a['game']))
 assert n==88656 and len(stats)==114
 for c,file in zip(labels,files):
  group=o['rankings'][c]
  assert len(group)==19 and len(set(r['champion'] for r in group))==19
  assert list(read(file))==[{k:str(v) for k,v in r.items()} for r in group]
  prev=-1
  for j,r in enumerate(group,1):
   assert r['rank']==j and r['acpl']>prev
   prev=r['acpl']
   data=stats[c,r['champion']]
   x,m,g=zip(*data)
   bygame=collections.defaultdict(list)
   for l,_,gid in data:bygame[gid].append(l)
   assert (r['games'],r['moves'],r['total_loss_cp'],r['exact_matches'])==(len(bygame),len(x),sum(x),sum(m))
   for k,v in dict(acpl=st.mean(x),median_cp=st.median(x),sd_population_cp=st.pstdev(x),game_weighted_acpl=st.mean(st.mean(z) for z in bygame.values()),best_match_pct=100*st.mean(m),**{'pct_ge_'+str(q)+'cp':100*sum(y>=q for y in x)/len(x) for q in [50,100,200]}).items():assert abs(r[k]-v)<.00000051,(k,v,r)
   assert 0<=r['acpl_low95']<=r['acpl_high95'] and 1<=r['rank_low95']<=r['rank_high95']<=19
 for a in o['correlations']:
  assert abs(st.correlation([r[a['first']+'_rank'] for r in o['comparisons']],[r[a['second']+'_rank'] for r in o['comparisons']])-a['spearman'])<.00000051
 assert len(o['correlations'])==15 and len(o['pairs'])==1026 and len(o['effects'])==285
def save(file,s):Path(file).write_text(s.strip()+'\n',encoding='utf8')
def table(header,rows):
 return '\n'.join('| '+' | '.join(map(str,row))+' |' for row in [header,['---']*len(header),*rows])
def main():
 a=jsonread('audit.json');o=jsonread('ranking_comparison.json')
 for p,h in a['input_sha256'].items():assert sha(p)==h
 verify(o)
 ranks=o['rankings'];F=ranks['F'];scope=o['scope']
 top,second=F[:2]
 M={c:{x['champion']:x for x in ranks[c]} for c in labels}
 corr={r['first']+r['second']:r for r in o['correlations']}
 pair=[r for r in o['pairs'] if r['experiment']=='F']
 gap=pair[0]
 assert gap['first']==top['champion'] and gap['second']==second['champion']
 adjacent=[p for p in pair if M['F'][p['second']]['rank']==M['F'][p['first']]['rank']+1]
 def effects(xy):return [r for r in o['effects'] if r['first']+r['second']==xy]
 def extremes(xy):
  rows=effects(xy);g=[r['rank_gain'] for r in rows]
  def players(b):return ', '.join(short(r['champion']) for r in rows if r['rank_gain']==b)
  if max(g)==0:return 'No changes'
  return f'{players(max(g))} (+{max(g)}) and {players(min(g))} ({min(g)})'
 def shift(xy):
  v=corr[xy]
  return f"{xy[0]}→{xy[1]} moves {v['changed']} of 19 champions, with a mean absolute shift of {v['mean_absolute_shift']:.2f} places and Spearman ρ = {v['spearman']:.3f}."
 def trajectory(key):
  p=names[key];r=M['F'][p]
  return f"{key} goes from #{M['A'][p]['rank']} in A to #{r['rank']} in F ({r['acpl']:.2f} ACPL, {r['games']} games)."
 def span(r):return f"{r['acpl_low95']:.2f}–{r['acpl_high95']:.2f}"
 def rr(r):return f"{r['rank_low95']}–{r['rank_high95']}"
 def dif(r):return f"{r['ci_low']:.3f} to {r['ci_high']:.3f}"
 def outline(xy):
  v=corr[xy]
  return [xy[0]+'→'+xy[1],f"{v['spearman']:.4f}",v['changed'],f"{v['mean_absolute_shift']:.2f}",v['max_shift'],extremes(xy)]
 matrix=table(['Change','Spearman ρ','Ranks changed','Mean absolute shift','Maximum','Largest gains and losses'],[outline(xy) for xy in ['AB','AC','BC','DE','DF','EF','AD','BE','CF','AF','AE','BD','BF','CD','CE']])
 design=table(['Test','Engine','Start ply','Games with moves','All decisions','Champion decisions'],[[k,'SF'+str(t['engine']),t['first_ply'],t['games'],t['all_moves'],t['champion_moves']] for k,t in scope.items()])
 board=table(['F','Champion','ACPL','95% interval','Rank interval','Games','Moves','Best move %','Gain vs A'],[[r['rank'],r['champion'],f"{r['acpl']:.3f}",span(r),rr(r),r['games'],r['moves'],f"{r['best_match_pct']:.1f}",f"{r['rank_gain_vs_A']:+}"] for r in F])
 paths=table(['Champion','A','B','C','D','E','F','A→F gain','95% gain range'],[[p,*[M[c][p]['rank'] for c in labels],f"{r['rank_gain']:+}",f"{r['gain_low95']} to {r['gain_high95']}"] for r in effects('AF') for p in [r['champion']]])
 car=M['F'][names['Carlsen']]
 changed=sum(x['game_weighted_rank']!=x['rank'] for x in F)
 gw=min(F,key=lambda r:r['game_weighted_rank'])
 overlap=sum(r['overlapping_marginal_intervals'] for r in pair)
 uncertain=sum(r['includes_zero'] for r in adjacent)
 firsts=[r for r in pair if r['first']==top['champion'] and r['includes_zero']]
 close=', '.join(short(r['second']) for r in firsts) or 'none'
 strongest=max(F,key=lambda r:abs(r['game_minus_move']))
 cuts=[]
 for xy in ('AB','AC','BC','DE','DF','EF'):
  z=effects(xy);v=[r['within_engine_acpl_change'] for r in z]
  cuts.append([xy[0]+'→'+xy[1],sum(n>0 for n in v),f"{st.median(v):+.3f}",f"{min(v):+.3f} to {max(v):+.3f}",sum(r['change_low95']<=0<=r['change_high95'] for r in z)])
 cutoff=table(['Test','Higher ACPL','Median change (cp)','Range (cp)','Change CI includes 0'],cuts)
 save('final_research_report.md',f"""# Championship move accuracy after move 14

**{top['champion']} ranks first** at {top['acpl']:.3f} average centipawn loss, followed by {second['champion']} at {second['acpl']:.3f}. Their observed gap is {gap['gap_cp']:.3f} cp per move. Its paired 95% bootstrap interval is {dif(gap)} cp. The estimate describes the decisions in this archive under a fixed search limit.

The primary result, F, uses Stockfish 19 at 100,000 nodes from White's 15th move. It counts 46,265 decisions by the 19 champions. All 1,055 games were audited. Ten ended before a qualifying decision. This is an independent study of championship accuracy.

**How much did the opening matter?** With Stockfish 19 fixed, removing the first 14 moves per side increased ACPL for {cuts[4][1]} of 19 champions. The median increase was {cuts[4][2]} cp. Just {corr['DF']['changed']} champions changed places. Moving the cutoff from ten full moves to fourteen left the top three unchanged. The measured loss is sensitive to the cutoff even where the order holds.

**How much did the engine matter?** At the original cutoff the version switch moved {corr['AD']['changed']} players, averaging {corr['AD']['mean_absolute_shift']:.2f} places in absolute terms. With both changes applied, {corr['AF']['changed']} players moved and the rank correlation with the original was {corr['AF']['spearman']:.3f}. Effects can offset each other. Ding went from fifth in A to eighth in D and back to fifth in F. Carlsen led all six tests, but the paired interval against Sindarov spans zero. Sindarov contributed only 13 games.

## Primary result

{board}

Lower ACPL ranks higher. Ranks use unrounded values. Intervals reflect resampling whole games. A positive gain means a move toward first place. The complete tables include dispersion, threshold rates and equal-game averages.

## Nine questions

1. **Does Carlsen remain first?** {'Yes' if car['rank']==1 else 'No'}. {trajectory('Carlsen')} Carlsen takes first place in {car['bootstrap_first_pct']:.1f}% of the resamples.
2. **What changes when the openings are removed?** {shift('AC')} {shift('DF')} See the within-engine table below for score changes.
3. **Do the earlier champions improve?** {' '.join(trajectory(k) for k in ['Fischer','Kasparov','Capablanca'])} The six-column table separates their cutoff and engine changes.
4. **Where do recent champions finish?** {' '.join(trajectory(k) for k in ['Gukesh','Ding','Sindarov'])} The size of each player's sample matters when interpreting those places.
5. **Who moves furthest?** The largest A→F changes are {extremes('AF')}. With SF19 held fixed, the D→F extremes are {extremes('DF')}.
6. **How much does the engine matter?** {shift('AD')} {shift('BE')} {shift('CF')} These comparisons keep the moves fixed and use order because centipawn calibration differs.
7. **Which gaps are distinguishable?** The leader's paired interval against the runner-up {'includes' if gap['includes_zero'] else 'excludes'} zero. Across F, {uncertain} of the 18 adjacent intervals include zero. Individual 95% intervals overlap in {overlap} of 171 pairs. These are exploratory, pointwise checks. Tiny differences deserve little weight even when a point estimate determines the order.
8. **Do 10 and 14 moves agree?** {shift('BC')} {shift('EF')} The largest E→F changes are {extremes('EF')}.
9. **What can we conclude?** The comparison describes how closely championship decisions agree with a specific finite search. Removing early moves reduces the direct contribution of prepared play. Theory can continue past move 14. Different opponents, difficulty, training and sample sizes prevent a causal era adjustment or a finding about all-time greatness.

## How to read the six tests

{design}

{paths}

## What happens to scores within each engine?

Each row summarizes 19 player-level changes, later minus earlier. The median gives each champion one vote. A higher ACPL means greater measured loss. The sample changes at each cutoff.

{cutoff}

## Weighting check

Giving every contributing game equal weight puts {gw['champion']} first and changes {changed} of 19 ranks in F. The largest absolute change in average loss is for {strongest['champion']} ({strongest['game_minus_move']:+.3f} cp, game minus move). Move weighting remains primary.

For all 15 correlations, adjacent gaps and equal-game ranks, see [rank stability](rank_stability_report.md). See [methods](methodology.md), [validation](dataset_validation.md) and [limitations](research_limitations.md) for the scoring rules, archive scope and interpretation.""")
 save('rank_stability_report.md',f"""# How sensitive is the order?

{matrix}

A, B and C use Stockfish 14. D, E and F use Stockfish 19. Within each group the first scored plies are 3, 21 and 29. Positive gains move toward first. Mixed comparisons that change both factors cannot isolate either. Spearman measures ordering and can remain high even if two neighbors swap places.

## Primary adjacent pairs

The gap equals the second player's ACPL minus the first's. A positive gap favors the first. These are paired intervals across 10,000 resamples, preserving any games the players share. The following players have a gap interval against the leader that includes zero across all head-to-leader comparisons in F — {close}.

{table(['First','Second','Gap (cp)','95% gap interval','Contains 0','Individual CIs overlap','First lower %'],[[p['first'],p['second'],f"{p['gap_cp']:.3f}",dif(p),p['includes_zero'],p['overlapping_marginal_intervals'],f"{p['first_lower_pct']:.1f}"] for p in adjacent])}

## Rank ranges and weighting in F

{table(['Champion','Rank','95% rank range','Same rank %','First %','Top 3 %','Equal-game ACPL','Equal-game rank'],[[r['champion'],r['rank'],rr(r),*[f"{r[k]:.2f}" for k in ['bootstrap_same_rank_pct','bootstrap_first_pct','bootstrap_top3_pct','game_weighted_acpl']],r['game_weighted_rank']] for r in F])}

[All interval overlaps by name](confidence_intervals.csv) · [All 1,026 pair comparisons](paired_gaps.csv) · [All paired changes](effects.csv). These intervals describe game-selection uncertainty only. Repeated matches, correlated games and the number of comparisons limit statistical interpretation.""")
 validation(a,scope,design)
 dump('documentary_data.json',dict(title='World Championship move accuracy',independent=True,primary='F',primary_results=F,leader_gap=gap,adjacent_gaps=adjacent,scope=scope,settings=dict(nodes=100000,first_scored_move='15. White',engine='Stockfish 19',unit='centipawns lost per eligible move',lower_is_better=True,bootstrap_game_draws=10000,interval_percent=95),archive_games=1055,rank_paths=o['comparisons'],ranking_tables=ranks,correlations=o['correlations'],paired_changes=o['effects'],cautions=['No cross-version ACPL conversion','Opening theory may continue past move 14','Opponent strength, position complexity and sample sizes vary','Intervals are descriptive and pointwise','Measures championship decisions only'],sources=['ranking_comparison.json','dataset_validation.md','methodology.md','research_limitations.md']))
 assert jsonread('documentary_data.json')['primary_results']==F
 print('F',[(r['champion'],r['acpl']) for r in F])
def validation(a,scope,design):
 pilot=jsonread('pilot.json')
 dct={c:[k for k,g in G.items() if int(g['used'])+2<scope[c]['first_ply']] for c in 'BEF'}
 assert len(dct['F'])==10
 assert [scope[c]['champion_moves'] for c in 'ABCDEF']==[67178,52671,46265]*2
 assert sum(int(g['used']) for g in G.values())==88656
 save('dataset_validation.md',f"""# Archive and output checks

## Coverage

The [archived PGNs](https://github.com/michael1241/wcc_analysis/tree/f7532b3a0a6370fc4451a089e32b686a3b96238a/analysed_pgns) provide 1,079 records. The original scope excludes the ten disputed 1909 games, two unplayed forfeits (1972 game 2 and 2006 game 5) and 12 rapid games (four each in 2006, 2012 and 2023). The 1,055 remaining games cover 1886 through 2026. This follows the classical succession through the title split. Both the 1948 and 2007 title tournaments and the played games of the unfinished 1984 match count. The ledger uses event start year and one-based PGN sequence, which may differ from round number.

Every retained PGN main line was legally replayed. After normalizing player names, both colors, the result, round, year, complete move sequence and ply count matched the supplied ledger. All retained IDs matched. No two games shared an identical full UCI sequence. Each scored row matched its side to move, SAN, game, ply, baseline, clipped score and loss. This verifies consistency with the pinned archive and prior selection rules. It cannot rule out errors shared with the source or missing games outside it.

## Eligibility

{design}

Eight games run past ply 200. The last unsourced plies of 1929-08, 2024-07 and 2024-09 remain outside the original mask. A and D include 329 forced decisions across both colors. The one retained terminal position, stalemate at 2007-10 ply 130, is zero. A game can contribute for just one side. All-move counts include unranked opponents. Champion counts are the actual denominators pooled over individual player tables.

- No moves after Black's tenth move in {', '.join(dct['B'])}.
- No moves after Black's fourteenth move in {', '.join(dct['F'])}.

## Engine checks

The [official announcement](https://stockfishchess.org/blog/2026/stockfish-19/) and [release record](https://github.com/official-stockfish/Stockfish/releases/tag/sf_19) identify stable SF19. The universal Windows download passed its SHA-256 check. Both engines passed UCI identity and readiness checks. The new executable reported AVX512ICL with VNNI and nn-1a298aa575a0.nnue. SF14 reported AVX2 and nn-3475407dc199.nnue. See engine_configuration.json for executable hashes and UCI details.

The pilot included {', '.join(pilot['games'])}. It measured {pilot['engines']['19']['positions_per_sec']:.2f} SF19 and {pilot['engines']['14']['positions_per_sec']:.2f} SF14 positions per second with {pilot['workers']} workers. Its forecast for the remaining work was {pilot['eta_minutes']:.1f} minutes. Pilot results were retained.

There are {a['prefixes']:,} unique SF19 histories including the stalemate. The {a['sf14best']:,} distinct SF14 histories needed for champion first-choice matching reproduced the stored clipped scores. Original scores remain the sole source of A–C losses. The export checked legality of all pre-move best choices and exact matching on forced replies where searched.

## Statistical checks

A reproduced each champion's original games, moves, loss sum, rank, ACPL and both bootstrap endpoints at published precision. A separate pass recomputed every player count, mean, median, population standard deviation, threshold percentage, match rate and game-weighted mean from the move export. All 114 summaries matched. Pearson correlations of the rank vectors reproduced all 15 Spearman results. Source hashes follow.

{table(['File','SHA-256'],[[Path(k).name,h] for k,h in a['input_sha256'].items()])}
""")
if __name__=='__main__':
 main()
 try:
  from package_results import package
 except ModuleNotFoundError:
  package=None
 if package is not None:
  package()
