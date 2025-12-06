def initialize_board():
    """Create the initial chess board with the starting position.

    Board representation: 8x8 list-of-lists, rows 0..7 top down.
    White pieces start on rows 0 and 1, black on rows 6 and 7.
    """
    empty_row = ['_'] * 8
    black_back_row = ['bR', 'bN', 'bB', 'bQ', 'bK', 'bB', 'bN', 'bR']
    black_front_row = ['bP'] * 8
    white_front_row = ['wP'] * 8
    white_back_row = ['wR', 'wN', 'wB', 'wK', 'wQ', 'wB', 'wN', 'wR']

    initial_board = [
        white_back_row,
        white_front_row,
        empty_row.copy(),
        empty_row.copy(),
        empty_row.copy(),
        empty_row.copy(),
        black_front_row,
        black_back_row,
    ]
    return initial_board
