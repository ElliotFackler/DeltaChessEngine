

from board_utils import apply_move, undo_move, positions_of_color


def get_legal_moves(board, row, col):
    """Dispatch function that returns legal moves for the piece at (row, col).

    Returns a list of tuples representing destination squares or a tuple with promotion info:
    - (to_row, to_col)
    - ((to_row, to_col), 'q')  # promotion example
    """
    # Safety checks
    if not is_on_board(row, col):
        return []
    piece = board[row][col]
    if piece == '_' or piece is None:
        return []

    color = piece[0]
    piece_type = piece[1]

    if piece_type == 'P':
        raw = get_pawn_moves(board, row, col)
    elif piece_type == 'N':
        raw = get_knight_moves(board, row, col)
    elif piece_type == 'B':
        raw = get_sliding_moves(board, row, col, [(1, 1), (1, -1), (-1, 1), (-1, -1)])
    elif piece_type == 'R':
        raw = get_sliding_moves(board, row, col, [(1, 0), (-1, 0), (0, 1), (0, -1)])
    elif piece_type == 'Q':
        raw = get_sliding_moves(board, row, col, [(1, 1), (1, -1), (-1, 1), (-1, -1), (1, 0), (-1, 0), (0, 1), (0, -1)])
    elif piece_type == 'K':
        raw = get_king_moves(board, row, col)
    else:
        # Unknown piece
        return []

    # Filter out moves that would leave the moving color's king in check
    safe_moves = []
    for m in raw:
        # m can be either (r,c) or ((r,c), 'q')
        if isinstance(m, tuple) and len(m) == 2 and isinstance(m[0], tuple):
            dest = m[0]
            promotion = m[1]
        else:
            dest = m
            promotion = None
        to_row, to_col = dest
        if is_move_safe(board, row, col, to_row, to_col, color, promotion):
            if promotion:
                safe_moves.append((dest, promotion))
            else:
                safe_moves.append(dest)
    return safe_moves


def find_king(board, color):
    for r in range(8):
        for c in range(8):
            p = board[r][c]
            if p and p != '_' and p[0] == color and p[1] == 'K':
                return (r, c)
    return None


def is_on_board(row, col):
    return 0 <= row <= 7 and 0 <= col <= 7


def get_knight_moves(board, row, col):
    moves = []
    start_piece = board[row][col]
    if start_piece == '_' or start_piece is None:
        return moves

    color = start_piece[0]
    knight_offsets = [(2, 1), (2, -1), (-2, 1), (-2, -1), (1, 2), (1, -2), (-1, 2), (-1, -2)]
    for dr, dc in knight_offsets:
        r2 = row + dr
        c2 = col + dc
        if not is_on_board(r2, c2):
            continue
        target = board[r2][c2]
        if target == '_' or target is None or target[0] != color:
            moves.append((r2, c2))
    return moves


def is_square_attacked(board, row, col, by_color):
    """Return True if any piece of `by_color` attacks (row, col) on `board`.
    This is an attack-only checker — it doesn't consider pins or moving piece restrictions.
    It simulates attack vectors for pawn/knight/king and sliding pieces.
    """
    # Pawn attacks (direction depends on color)
    if by_color == 'w':
        # White pawns attack one row forward (increase row index) diagonally
        pr = row - 1
    else:
        # Black pawns attack one row backward (decrease row index) diagonally
        pr = row + 1
    for pc in (col - 1, col + 1):
        if is_on_board(pr, pc):
            p = board[pr][pc]
            if p != '_' and p is not None and p[0] == by_color and p[1] == 'P':
                return True

    # Knight attacks
    knight_offsets = [(2, 1), (2, -1), (-2, 1), (-2, -1), (1, 2), (1, -2), (-1, 2), (-1, -2)]
    for dr, dc in knight_offsets:
        r = row + dr
        c = col + dc
        if is_on_board(r, c):
            p = board[r][c]
            if p != '_' and p[0] == by_color and p[1] == 'N':
                return True

    # Sliding pieces: rook/queen, bishop/queen
    # Rook-like
    for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        r = row + dr
        c = col + dc
        while is_on_board(r, c):
            p = board[r][c]
            if p != '_' and p is not None:
                if p[0] == by_color and (p[1] == 'R' or p[1] == 'Q'):
                    return True
                break
            r += dr
            c += dc

    # Bishop-like
    for dr, dc in [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
        r = row + dr
        c = col + dc
        while is_on_board(r, c):
            p = board[r][c]
            if p != '_' and p is not None:
                if p[0] == by_color and (p[1] == 'B' or p[1] == 'Q'):
                    return True
                break
            r += dr
            c += dc

    # King adjacent squares
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            r = row + dr
            c = col + dc
            if is_on_board(r, c):
                p = board[r][c]
                if p != '_' and p is not None and p[0] == by_color and p[1] == 'K':
                    return True
    return False


def is_move_safe(board, from_row, from_col, to_row, to_col, color, promotion=None):
    """Return True if moving the piece at (from_row, from_col) to (to_row, to_col)
    does not leave the side `color` in check. Uses apply_move/undo_move.
    """
    # Apply the move, then find the king and check if it's under attack.
    move_state = apply_move(board, from_row, from_col, to_row, to_col, promotion)
    # After applying the move, find king
    king_pos = find_king(board, color)
    if not king_pos:
        # No king found (invalid board) — not safe
        undo_move(board, move_state)
        return False
    krow, kcol = king_pos
    attacked = is_square_attacked(board, krow, kcol, 'b' if color == 'w' else 'w')
    undo_move(board, move_state)
    return not attacked


def is_in_check(board, color):
    """Return True if `color` side's king is currently in check."""
    king_pos = find_king(board, color)
    if not king_pos:
        return False
    krow, kcol = king_pos
    return is_square_attacked(board, krow, kcol, 'b' if color == 'w' else 'w')


def has_any_legal_move(board, color):
    """Return True if any legal move exists for `color` on `board`."""
    # iterate through all pieces of the color and check legal moves
    for (r, c) in positions_of_color(board, color):
        moves = get_legal_moves(board, r, c)
        if moves:
            return True
    return False


def is_checkmate(board, color):
    """Return True if `color` is checkmated (in check and has no legal moves)."""
    return is_in_check(board, color) and not has_any_legal_move(board, color)


def is_stalemate(board, color):
    """Return True if `color` has no legal moves but is not in check."""
    return (not is_in_check(board, color)) and (not has_any_legal_move(board, color))


def get_sliding_moves(board, row, col, directions):
    """Generic sliding move generator for bishop, rook and queen.
    `directions` is a list of (dr,dc) steps.
    """
    moves = []
    start_piece = board[row][col]
    if start_piece == '_' or start_piece is None:
        return moves
    color = start_piece[0]
    for dr, dc in directions:
        r2, c2 = row + dr, col + dc
        while is_on_board(r2, c2):
            target = board[r2][c2]
            if target == '_' or target is None:
                moves.append((r2, c2))
            else:
                if target[0] != color:
                    moves.append((r2, c2))
                break
            r2 += dr
            c2 += dc
    return moves


def get_king_moves(board, row, col):
    moves = []
    start_piece = board[row][col]
    if start_piece == '_' or start_piece is None:
        return moves
    color = start_piece[0]
    for dr in [-1, 0, 1]:
        for dc in [-1, 0, 1]:
            if dr == 0 and dc == 0:
                continue
            r2 = row + dr
            c2 = col + dc
            if not is_on_board(r2, c2):
                continue
            target = board[r2][c2]
            if target == '_' or target is None or target[0] != color:
                moves.append((r2, c2))
    # Note: Castling not implemented here yet
    return moves

def get_pawn_moves(board, row, col):
    # Find all legal moves for the pawn

    moves = []

    pawn_code = board[row][col]
    pawn_color = pawn_code[0]

    if pawn_color == 'w': # Pawn is white, moving downwards on the board (increasing row index)
        direction = 1
        start_row = 1
        promotion_row = 7
        opponent_color = 'b'
    else: # Pawn is black, moving down
        direction = -1
        start_row = 6
        promotion_row = 0
        opponent_color = 'w'



    # Two-square move from start row
    if row == start_row:
        r2 = row + (direction * 2)
        if is_on_board(r2, col) and board[row + direction][col] == '_' and board[r2][col] == '_':
            moves.append((r2, col))

    # Single move forward
    r1 = row + direction
    if is_on_board(r1, col) and board[r1][col] == '_':
        if r1 == promotion_row:
            moves.append(((r1, col), 'q'))
        else:
            moves.append((r1, col))

    # Capture diagonally to the right
    c_right = col + 1
    if c_right <= 7 and is_on_board(r1, c_right) and board[r1][c_right] != '_' and board[r1][c_right][0] == opponent_color:
        if r1 == promotion_row:
            moves.append(((r1, c_right), 'q'))
        else:
            moves.append((r1, c_right))

    # Capture diagonally to the left
    c_left = col - 1
    if c_left >= 0 and is_on_board(r1, c_left) and board[r1][c_left] != '_' and board[r1][c_left][0] == opponent_color:
        if r1 == promotion_row:
            moves.append(((r1, c_left), 'q'))
        else:
            moves.append((r1, c_left))

    return moves


    

