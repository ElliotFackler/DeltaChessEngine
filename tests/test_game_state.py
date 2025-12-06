from ui.cli import Game
from to_algebraic_notation import from_algebraic_notation
from get_legal_moves import is_checkmate


def apply_sequence(game, seq):
    for m in seq:
        fr = from_algebraic_notation(m[0:2])
        tr = from_algebraic_notation(m[2:4])
        game.apply_move(fr[0], fr[1], tr[0], tr[1])


def test_scholar_mate_detected():
    g = Game()
    # Sequence that results in checkmate against black (as used in project examples)
    seq = ['e2e4', 'e7e5', 'd1h5', 'b8c6', 'f1c4', 'g8f6', 'h5f7']
    apply_sequence(g, seq)
    assert is_checkmate(g.board, 'b')
