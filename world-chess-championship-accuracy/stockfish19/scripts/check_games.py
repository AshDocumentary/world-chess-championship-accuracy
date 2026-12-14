"""Compare every complete PGN main line to the frozen input SAN ledger."""
from pathlib import Path
import chess.pgn,csv,sys,io
root=Path(__file__).resolve().parents[2]
a=root/'stockfish14/games'
b=root/'stockfish19/games'
pgn=a/'championships.pgn'
assert pgn.read_bytes()==(b/pgn.name).read_bytes()
ledger={r['id']:r for r in csv.DictReader((a/'games.csv').open(encoding='utf-8-sig'))}
def moves(game):
    board=game.board()
    result=[]
    for m in game.mainline_moves():
        result.append(board.san(m))
        board.push(m)
    assert not game.errors
    return result
seen=set()
with pgn.open(encoding='utf8') as f:
    while (game:=chess.pgn.read_game(f)) is not None:
        h=game.headers
        gid=h['GameID']
        r=ledger[gid]
        assert gid not in seen and moves(game)==r['san'].split()
        assert [h[k] for k in ['White','Black','Result','Round']]==[r[k] for k in ['white','black','result','round']]
        seen.add(gid)
assert len(seen)==1055 and seen==set(ledger)
print('Both PGNs match all 1,055 complete game records.')
if len(sys.argv)>1:
    excluded={(int(r['year']),int(r['chapter'])) for r in csv.DictReader((a/'excluded.csv').open(encoding='utf-8-sig'))}
    verified=set()
    for path in Path(sys.argv[1]).glob('*.pgn'):
        year=int(path.name.split('study_')[1][:4])
        for j,part in enumerate(path.read_text(encoding='utf-8-sig').split('[Event "')[1:],1):
            if (year,j) in excluded:continue
            gid=f'{year}-{j:02}'
            game=chess.pgn.read_game(io.StringIO('[Event "'+part))
            assert gid not in verified and moves(game)==ledger[gid]['san'].split(),gid
            verified.add(gid)
    assert verified==seen
    print('All retained moves match the source PGNs.')
