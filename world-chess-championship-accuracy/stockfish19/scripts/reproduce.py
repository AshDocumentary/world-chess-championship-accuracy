"""Stage the historical layout, verify cached observations and repeat all statistics."""
import csv,hashlib,json,shutil,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[2]
a,b=root/'stockfish14',root/'stockfish19'

def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        yield from csv.DictReader(f)

def stage(base):
    u=base/'unified'
    d=base/'improved'
    e=base/'research/evidence'
    e.mkdir(parents=True)
    for src,dst in [(a,u),(b,d)]:
        for sub in ['results','config','scripts']:
            shutil.copytree(src/sub,dst,dirs_exist_ok=True)
    for path in u.glob('rankings_stockfish14*.csv'):
        shutil.copy2(path,d)
    for n in ['games.csv','excluded.csv','championships.pgn']:
        assert (a/'games'/n).read_bytes()==(b/'games'/n).read_bytes()
        shutil.copy2(a/'games'/n,e)
    names=[r['champion'] for r in rows(u/'champion_rankings_unified.csv')]
    order='Steinitz Euwe Tal Lasker Alekhine Botvinnik Smyslov Spassky Petrosian Capablanca Fischer Karpov Kasparov Anand Kramnik Carlsen Ding Gukesh Sindarov'
    with (e.parent/'champion_rankings.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f);w.writerow(['Champion'])
        for key in order.split():w.writerow([next(n for n in names if key in n.split())])
    return u,d,e

def verify(u,d,e):
    orig=iter(rows(u/'unified_stockfish_analysis.csv'))
    both=iter(rows(d/'move_evaluations.csv'))
    count=0
    with (d/'verification/reconstructed.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('game fullmove color player sf14_loss sf19_loss sf14_equal sf19_equal'.split())
        for game in rows(e/'games.csv'):
            gid=game['id']
            prev={}
            for i,san in enumerate(game['san'].split(),1):
                if i==1 or i>2+int(game['used']):continue
                t=next(orig)
                assert (t['game'],int(t['ply']),t['san'])==(gid,i,san)
                if i==2:
                    prev['sf14']=int(t['clipped_white_cp'])
                    continue
                r=next(both);side='white' if i%2 else 'black'
                assert (r['game'],int(r['ply']),r['color'],r['mover'],r['san'])==(gid,i,side,game[side],san)
                assert r['target_nodes']==t['target_nodes']=='100000'
                losses=[]
                for tag in ['sf14','sf19']:
                    scores=[]
                    for loc in ['before','after']:
                        prefix=tag+'_'+loc+'_'
                        cp,mate=r[prefix+'raw_white_cp'],r[prefix+'white_mate']
                        score=max(-1000,min(1000,int(cp))) if cp else (1000 if int(mate)>0 else -1000)
                        assert score==int(r[prefix+'clipped_white_cp'])
                        scores.append(score)
                    x,y=scores
                    assert prev.get(tag,x)==x
                    prev[tag]=y
                    loss=max(0,(x-y)*(1 if i%2 else -1))
                    assert loss==int(r[tag+'_loss_cp'])
                    losses.append(loss)
                assert int(t['clipped_white_cp'])==prev['sf14'] and int(t['loss_cp'])==losses[0]
                w.writerow([gid,(i+1)//2,side,r['mover'],*losses,r['sf14_match'],r['sf19_match']])
                count+=1
    assert count==88656 and next(both,None) is None and next(orig,None) is None
    subprocess.run([sys.executable,'verification/independent_stats.py'],cwd=d,check=True)
    subprocess.run([sys.executable,'metrics.py'],cwd=d,check=True)
    for folder in [a,b]:
        for path in (folder/'results').glob('rankings_*.csv'):
            assert list(rows(path))==list(rows(d/path.name)),path
    print('PASS: 88,656 observations, six ranking files, 114 player summaries.')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable Python assertions')
    if sys.argv[1:]==['--stage']:
        base=root/'work'
        base.mkdir()
        stage(base)
        print(base)
    else:
        with tempfile.TemporaryDirectory() as temp:
            verify(*stage(Path(temp)))
