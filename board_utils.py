def apply_move(board, from_row, from_col, to_row, to_col, promotion=None):
    """Move a piece from (from_row,from_col) to (to_row,to_col).
        Returns a move_state dict that contains enough info to undo the move:
            {
                'from': (from_row, from_col),
                'to': (to_row, to_col),
                'moved_piece': piece,  # original moving piece code
                'captured_piece': captured,  # piece captured at destination (or '_')
                'promotion': promotion  # requested promotion letter or None
            }
        If promotion is provided, replace the pawn with the promoted piece type for that color.
        Note: This function does not enforce move legality; the caller must validate moves.
        """
    moved_piece = board[from_row][from_col]
    captured_piece = board[to_row][to_col]

    # Save original piece (before promotion) so we can undo
    original_moved = moved_piece

    # Move the piece
    board[to_row][to_col] = moved_piece
    board[from_row][from_col] = '_'

    # Handle promotion: promotion should be a single-letter piece type e.g. 'q', 'n', etc.
    if promotion and original_moved and len(original_moved) >= 2 and original_moved[1] == 'P':
        color = original_moved[0]
        board[to_row][to_col] = color + promotion.upper()

    move_state = {
        'from': (from_row, from_col),
        'to': (to_row, to_col),
        'moved_piece': original_moved,
        'captured_piece': captured_piece,
        'promotion': promotion,
    }
    return move_state


def pretty_print_board(board):
    # Print as standard chess board with ranks and files.
    files = '  a  b  c  d  e  f  g  h'
    print(files)
    for r in range(8):
        line_contents = [board[r][c] for c in range(8)]
        # Convert '_' to '.' for readability
        printable = [p if p != '_' else '..' for p in line_contents]
        # rank numbers start from 1 on top (matching to_algebraic in project)
        print(str(r+1) + ' ' + ' '.join(printable))
    


def positions_of_color(board, color):
    """Return a list of positions (row,col) for pieces that match color 'w' or 'b'."""
    res = []
    for r in range(8):
        for c in range(8):
            p = board[r][c]
            if p != '_' and p is not None and p[0] == color:
                res.append((r, c))
    return res


def to_fen(board):
    """Return a simple FEN-like string for the board.
    Note: This does not include castling or en-passant rights.
    Ranks are emitted from top to bottom matching the board list order.
    """
    rows = []
    for r in range(8):
        row = board[r]
        fen_row = ''
        empty = 0
        for c in range(8):
            p = row[c]
            if p == '_' or p is None:
                empty += 1
            else:
                if empty > 0:
                    fen_row += str(empty)
                    empty = 0
                # p like 'wP' or 'bK' -> letter p[1] with case for color
                ch = p[1]
                ch = ch.upper() if p[0] == 'w' else ch.lower()
                fen_row += ch
        if empty > 0:
            fen_row += str(empty)
        rows.append(fen_row)
    return '/'.join(rows)


def undo_move(board, move_state):
    """Revert a previous move using move_state returned from apply_move.
    move_state must contain keys 'from','to','moved_piece','captured_piece'
    """
    if not move_state:
        return
    fr, fc = move_state['from']
    tr, tc = move_state['to']
    moved_piece = move_state['moved_piece']
    captured = move_state['captured_piece']

    # Put moved piece back where it was
    board[fr][fc] = moved_piece
    # Restore the captured piece
    board[tr][tc] = captured


# removed duplicate old undo_move function
