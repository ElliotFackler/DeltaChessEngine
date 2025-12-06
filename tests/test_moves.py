import pytest

from board_setup import initialize_board
from get_legal_moves import get_pawn_moves, get_knight_moves, get_legal_moves
from to_algebraic_notation import from_algebraic_notation, to_algebraic_notation


def to_algs(moves):
    res = []
    for m in moves:
        if isinstance(m, tuple) and len(m) == 2 and isinstance(m[0], tuple):
            dest = m[0]
        else:
            dest = m
        res.append(to_algebraic_notation(dest[0], dest[1]))
    return res


def test_pawn_moves_initial():
    board = initialize_board()
    fr, fc = from_algebraic_notation('e2')
    raw = get_pawn_moves(board, fr, fc)
    algs = to_algs(raw)
    assert 'e3' in algs and 'e4' in algs


def test_knight_moves_initial():
    board = initialize_board()
    fr, fc = from_algebraic_notation('g1')
    moves = get_knight_moves(board, fr, fc)
    algs = [to_algebraic_notation(r, c) for r, c in moves]
    assert set(algs) >= {'f3', 'h3'}


def test_legal_moves_list_returned():
    board = initialize_board()
    fr, fc = from_algebraic_notation('e2')
    legal = get_legal_moves(board, fr, fc)
    algs = to_algs(legal)
    assert 'e3' in algs
