"""Write both clean PGNs from the frozen game ledger, checking legality and uniqueness."""
import csv,io,shutil
from pathlib import Path
import chess.pgn

root=Path(__file__).resolve().parents[2]
games=root/'stockfish14/games'
seen=set()
out=io.StringIO()
for r in csv.DictReader((games/'games.csv').open(encoding='utf-8-sig')):
    g=chess.pgn.Game()
    g.headers.update(Event='World Chess Championship',Round=r['round'],White=r['white'],
                     Black=r['black'],Result=r['result'],GameID=r['id'],EventYear=r['year'])
    b=g.board()
    node=g
    for san in r['san'].split():
        node=node.add_variation(b.push_san(san))
    key=tuple(b.move_stack)
    assert len(key)==int(r['plies']) and key not in seen
    seen.add(key)
    print(g.accept(chess.pgn.StringExporter(headers=True,comments=False,variations=False)),file=out,end='\n\n')
assert len(seen)==1055
for folder in ['stockfish14','stockfish19']:
    (root/folder/'games/championships.pgn').write_bytes(out.getvalue().encode('utf8'))
print(len(seen),'legal and unique games in each file')
