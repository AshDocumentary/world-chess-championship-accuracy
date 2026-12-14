from common import *
import zipfile,io,chess,chess.pgn,collections
def norm(n):return {'Gukesh D':'Gukesh','Magnus Carlsen':'Carlsen','Ian Nepomniachtchi':'Nepomniachtchi'}.get(n,n.split(',')[0])
def check():
 log('Locked F = official SF19, ply 29. All six use 100000 nodes. Starting input audit.')
 assert len(names)==19 and len(G)==1055
 z=zipfile.ZipFile(E/'historical.zip')
 assert z.comment.decode()=='f7532b3a0a6370fc4451a089e32b686a3b96238a'
 ids=set();seen=set();excluded={};forced=0;term=[];count=0;overs=0
 adj=iter(read(U/'unified_stockfish_analysis.csv'))
 d=db();d.executescript('create table if not exists pos(id integer primary key,prefix text unique,cp int,needed int,terminal int);create table if not exists moves(g text,i int,player text,san text,uci text,prior int,post int,forced int,primary key(g,i));')
 seenpos={};scores={};L=collections.defaultdict(list);plays=collections.defaultdict(set);ranked=0
 for path in sorted(p for p in z.namelist() if p.endswith('.pgn')):
  y=int(path.split('study_')[1][:4])
  for j,chunk in enumerate(z.read(path).decode().split('[Event "')[1:],1):
   gid=f'{y}-{j:02}';reason='disputed' if y==1909 else 'forfeit' if (y,j) in ((1972,2),(2006,5)) else 'rapid' if j>{2006:12,2012:12,2023:14}.get(y,999) else None
   if reason:excluded[y,j]=reason;continue
   game=chess.pgn.read_game(io.StringIO('[Event "'+chunk))
   h=game.headers;g=G[gid];ids.add(gid)
   assert not game.errors and (norm(h['White']),norm(h['Black']),h['Result'],h['Round'])==(g['white'],g['black'],g['result'],g['round']),gid
   assert g['white']!=g['black'] and int(g['year'])==y
   seq=[];b=chess.Board();ss=g['san'].split();end=int(g['used'])+2;overs+=len(ss)>200
   assert end==min(200,len(ss))-int(gid in ('1929-08','2024-07','2024-09'))
   for i,m in enumerate(game.mainline_moves(),1):
    san=ss[i-1];assert b.parse_san(san)==m,(gid,i)
    only=i>=3 and i<=end and b.legal_moves.count()==1
    b.push(m);seq.append(m.uci())
    if not 2<=i<=end:continue
    a=next(adj);player=g['white' if i%2 else 'black']
    assert (a['game'],int(a['ply']),a['mover'],a['san'],int(a['target_nodes']))==(gid,i,player,san,100000),(gid,i)
    raw=int(a['raw_white_cp']) if a['raw_white_cp'] else None
    mate=int(a['white_mate']) if a['white_mate'] else None
    cp=clip(raw,mate);assert cp==int(a['clipped_white_cp'])
    terminal=b.is_stalemate() or b.is_checkmate()
    if terminal:term.append((gid,i,cp));assert b.is_stalemate() and cp==0
    else:assert int(a['nodes'])>0 and int(a['depth'])>0
    key=' '.join(seq);idx=seenpos.get(key)
    if idx is None:
     idx=len(seenpos)+1;seenpos[key]=idx;scores[idx]=cp
     d.execute('insert or ignore into pos values(?,?,?,0,?)',(idx,key,cp,int(terminal)))
    assert scores[idx]==cp
    if i>=3:
     count+=1;forced+=only
     l=loss(i,prev,cp);assert prev==int(a['before_cp']) and l==int(a['loss_cp'])
     if player in names:
      L[player].append(l);plays[player].add(gid);ranked+=1
      d.execute('update pos set needed=1 where id=?',(prior,))
     d.execute('insert or ignore into moves values(?,?,?,?,?,?,?,?)',(gid,i,player,san,m.uci(),prior,idx,int(only)))
    prior=idx;prev=cp
   assert len(seq)==len(ss)==int(g['plies']) and tuple(seq) not in seen,gid
   seen.add(tuple(seq))
 assert next(adj,None)==None and ids==set(G) and count==88656 and ranked==67178 and len(seenpos)==79143
 assert excluded=={(int(x['year']),int(x['chapter'])):x['reason'] for x in read(E/'excluded.csv')}
 for x in orig:
  k=short(x['champion']);assert (len(plays[k]),len(L[k]),sum(L[k]))==tuple(int(x[a]) for a in ('games','moves','total_loss_cp'))
 d.commit()
 data=dict(games=len(ids),excluded=len(excluded),decisions=count,ranked=ranked,forced=forced,terminal=term,over200=overs,prefixes=len(seenpos),sf14best=d.execute('select sum(needed) from pos').fetchone()[0],input_sha256={str(p):sha(p) for p in (E/'historical.zip',E/'games.csv',U/'unified_stockfish_analysis.csv',U/'champion_rankings_unified.csv')})
 dump('audit.json',data);log('Audit passed',data);d.close()
if __name__=='__main__':check()
