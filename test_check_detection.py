from get_legal_moves import get_legal_moves, is_square_attacked, find_king

# Construct a custom board to test pinned pawn and attack detection
# Board coordinates: rows 0..7 top-down per current implementation
empty = ['_']*8
board = [list(row) for row in [
    ['wR','wN','wB','wQ','wK','wB','wN','wR'],
    ['wP']*8,
    ['_']*8,
    ['_']*8,
    ['_']*8,
    ['_']*8,
    ['bP']*8,
    ['bR','bN','bB','bQ','bK','bB','bN','bR'],
]]

# Clear board except relevant pieces
for r in range(8):
    for c in range(8):
        board[r][c] = '_'

# Place white king at e1 (row 0, col 4)
board[0][4] = 'wK'
# Place white pawn at e2 (row 1, col 4)
board[1][4] = 'wP'
# Place black rook at e8 (row 7, col 4)
board[7][4] = 'bR'

print('Board set up:')
for r in range(8):
    print(board[r])

print('\nTesting is_square_attacked for e1 (0,4) by black (b):')
attacked = is_square_attacked(board, 0, 4, 'b')
print('Attacked:', attacked)
assert not attacked, "Initially e1 should not be attacked because pawn blocks the rook"

# Remove the pawn to expose the king
board[1][4] = '_'
print('\nPawn removed, board now:')
for r in range(8):
    print(board[r])

attacked2 = is_square_attacked(board, 0, 4, 'b')
print('Attacked after pawn moved:', attacked2)
assert attacked2, 'e1 should now be under attack by the black rook.'

# Now re-place the pawn at e2 and test that the pawn has no legal moves (since moving would expose king to check)
board[1][4] = 'wP'
print('\nLegal moves for pawn at e2 (1,4):')
legal = get_legal_moves(board, 1, 4)
print('Legal moves:', legal)
# Pawn's forward move to e3 should not be legal because it would expose king to check by rook
assert legal == [], 'Pawn's move should be blocked because it pins pawn to the king.'

print('\nAll tests passed.')
