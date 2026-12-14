from common import *
# Run with the existing project chess environment after the engine pass.
import chess
def validate():
 d=db()
 audit=jsonread('audit.json')
 assert dict(d.execute('select ver,count(*) from ev group by ver'))=={14:audit['sf14best'],19:audit['prefixes']}
 assert d.execute('select count(*) from ev join pos using(id) where ver=14 and ev.cp!=pos.cp').fetchone()[0]==0
 assert not d.execute('select 1 from ev join pos using(id) where terminal=0 and (best is null or nodes<=0 or depth<=0)').fetchone()
 full={};old={}
 for v,k,raw,mate,cp,depth,nodes,best in d.execute('select * from ev'):
  assert cp==clip(raw,mate)
  if v==14:old[k]=best
  else:full[k]=(raw,mate,cp,depth,nodes,best)
 rows=iter(read(U/'unified_stockfish_analysis.csv'));used=set()
 for gid,g in G.items():
  board=chess.Board();board.push_san(g['san'].split()[0]);board.push_san(g['san'].split()[1])
  r=next(rows);assert (r['game'],r['ply'])==(gid,'2')
  for _,i,p,san,uci,bef,aft,forced in d.execute('select * from moves where g=? order by i',(gid,)):
   if bef not in used:
    board.parse_uci(full[bef][-1])
    if bef in old:board.parse_uci(old[bef])
    used.add(bef)
   board.push_uci(uci)
   a=next(rows);assert a['game']==gid and int(a['ply'])==i and a['mover']==p and a['san']==san
   assert int(r['clipped_white_cp'])==int(a['before_cp'])
   v,w=full[bef],full[aft]
   assert p not in names or bef in old
   line=dict(game=gid,year=g['year'],round=g['round'],white=g['white'],black=g['black'],result=g['result'],ply=i,mover=p,color='white' if i%2 else 'black',san=san,uci=uci,champion=int(p in names),forced=forced,before_id=bef,after_id=aft,target_nodes=100000)
   for pre,x,y,b,l in [('sf14',[(r[z] or None) for z in fields],[(a[z] or None) for z in fields],old.get(bef),int(a['loss_cp'])),('sf19',v,w,v[5],loss(i,v[2],w[2]))]:
    for when,z in [('before',x),('after',y)]:line.update({pre+'_'+when+'_'+key:val for key,val in zip(fields,z)})
    line.update({pre+'_loss_cp':l,pre+'_best_uci':b,pre+'_match':None if b==None else int(b==uci)})
    if forced and b:assert uci==b
   yield line;r=a
 assert next(rows,None)==None
 d.close()
fields=['raw_white_cp','white_mate','clipped_white_cp','depth','nodes']
if __name__=='__main__':
 write('evaluations.tmp',validate());Path('evaluations.tmp').replace('move_evaluations.csv')
 log('Move export and legality checks passed')
