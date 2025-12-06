

from to_algebraic_notation import from_algebraic_notation, to_algebraic_notation
from get_legal_moves import get_legal_moves
from board_utils import apply_move, pretty_print_board, positions_of_color


def get_input(board):
    current_player_color = 'w'

    # Keep loop going as long as game is active.
    while not is_game_over():
        pretty_print_board(board)
        print(f"Current player: {current_player_color}")

        players_move = input("Enter move (e.g. e2 e4 or e2e4 or 'quit'): ").strip()
        if players_move.lower() in ['quit', 'exit']:
            print("Exiting game.")
            break

        try:
            parsed = parse_move_input(players_move)
        except ValueError as exc:
            print("Invalid input:", exc)
            continue

        from_row, from_col, to_row, to_col, promotion = parsed
        piece = board[from_row][from_col]
        if piece == '_' or piece is None:
            print("No piece at that square.")
            continue
        if piece[0] != current_player_color:
            print("That's not your piece.")
            continue

        legal = get_legal_moves(board, from_row, from_col)
        # normalize moves so ((r,c), 'q') or (r,c)
        target_list = [m if isinstance(m[0], int) or isinstance(m, tuple) and len(m) == 2 and isinstance(m[0], int) else m for m in legal]
        allowed = False
        for m in legal:
            if isinstance(m, tuple) and len(m) == 2 and isinstance(m[0], tuple):
                # promotion or similar: ((r,c), 'q')
                dest = m[0]
            else:
                dest = m
            if dest == (to_row, to_col):
                allowed = True
                break
        if not allowed:
            print("That move is not legal for the selected piece.")
            pretty = []
            for m in legal:
                if isinstance(m, tuple) and len(m) == 2 and isinstance(m[0], tuple):
                    pretty.append(to_algebraic_notation(m[0][0], m[0][1]))
                elif isinstance(m, tuple):
                    pretty.append(to_algebraic_notation(m[0], m[1]))
                else:
                    # Unknown format
                    pass
            print("Legal moves:", pretty)
            continue

        # Apply move
        apply_move(board, from_row, from_col, to_row, to_col, promotion)

        # Switch player
        current_player_color = 'b' if current_player_color == 'w' else 'w'




def print_board(board):
    # Deprecated; use pretty_print_board from board_utils instead
    for i in board:
        print(i)
        print("\n")


def parse_move_input(text):
    """Parse user input into (from_row, from_col, to_row, to_col, promotion).
    Accepts forms like: 'e2 e4', 'e2e4', 'e2->e4', 'e7 e8 q' (or e7e8q).
    """
    if not text:
        raise ValueError("Empty input")
    text = text.replace('->', ' ').replace('-', ' ').replace(',', ' ')
    parts = text.split()
    promotion = None
    if len(parts) == 0:
        raise ValueError('Empty input')
    # if user wrote e2e4 or e7e8q
    if len(parts) == 1:
        t = parts[0]
        # possible formats: e2e4, e2e4q
        if len(t) == 4 or len(t) == 5:
            from_sq = t[0:2]
            to_sq = t[2:4]
            if len(t) == 5:
                promotion = t[4]
        else:
            raise ValueError('Unsupported single-word move syntax')
    elif len(parts) >= 2:
        from_sq = parts[0]
        to_sq = parts[1]
        if len(parts) >= 3:
            promotion = parts[2]
    else:
        raise ValueError('Unsupported input format')

    # Convert to coordinates
    fr, fc = from_algebraic_notation(from_sq)
    tr, tc = from_algebraic_notation(to_sq)
    # Normalization: ensure ints, promotion normalized to lowercase letter or None
    if promotion:
        promotion = promotion.lower()
    return fr, fc, tr, tc, promotion

def is_game_over():
    return False