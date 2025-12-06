from board_setup import initialize_board
from board_utils import pretty_print_board, apply_move, undo_move, positions_of_color, to_fen
from get_legal_moves import get_legal_moves, is_checkmate, is_stalemate, is_in_check
from to_algebraic_notation import to_algebraic_notation, from_algebraic_notation


class Game:
    def __init__(self):
        self.board = initialize_board()
        self.current_player = 'w'
        self.history = []  # stack of (move_state, player)

    def switch_player(self):
        self.current_player = 'b' if self.current_player == 'w' else 'w'

    def legal_moves_for(self, from_row, from_col):
        return get_legal_moves(self.board, from_row, from_col)

    def apply_move(self, from_row, from_col, to_row, to_col, promotion=None):
        move_state = apply_move(self.board, from_row, from_col, to_row, to_col, promotion)
        self.history.append((move_state, self.current_player))
        self.switch_player()

    def undo(self):
        if not self.history:
            print("Nothing to undo")
            return
        move_state, player = self.history.pop()
        undo_move(self.board, move_state)
        self.current_player = player


def start_cli():
    game = Game()
    print('Welcome to Chess (CLI)')
    print("Commands: move like 'e2 e4' or 'e2e4', 'moves e2' to see legal moves, 'undo', 'quit', 'help'")

    while True:
        pretty_print_board(game.board)
        print(f"Current player: {game.current_player}")
        text = input('> ').strip()
        if not text:
            continue
        parts = text.split()
        cmd = parts[0].lower()
        if cmd in ('quit', 'exit'):
            print('Goodbye!')
            break
        if cmd == 'help':
            print("Commands: move like 'e2 e4' or 'e2e4', 'moves e2' to see legal moves, 'undo', 'quit', 'help'")
            continue
        if cmd == 'undo':
            game.undo()
            continue
        if cmd == 'history':
            for idx, (move_state, player) in enumerate(game.history, start=1):
                fr, fc = move_state['from']
                tr, tc = move_state['to']
                promo = move_state.get('promotion')
                notation = f"{player}: {to_algebraic_notation(fr,fc)}->{to_algebraic_notation(tr,tc)}" + (f"={promo}" if promo else "")
                print(f"{idx}. {notation}")
            continue
        if cmd == 'fen':
            print('FEN:', to_fen(game.board))
            continue

        if cmd == 'moves':
            if len(parts) < 2:
                print("Usage: moves <from_square>")
                continue
            frm = parts[1]
            try:
                fr, fc = from_algebraic_notation(frm)
            except Exception as ex:
                print('Bad square:', ex)
                continue
            lm = game.legal_moves_for(fr, fc)
            pretty = []
            for m in lm:
                if isinstance(m, tuple) and len(m) == 2 and isinstance(m[0], tuple):
                    pretty.append(to_algebraic_notation(m[0][0], m[0][1]) + ("=" + m[1] if m[1] else ""))
                elif isinstance(m, tuple):
                    # pure destination tuple
                    pretty.append(to_algebraic_notation(m[0], m[1]))
            print('Legal moves from', frm, ':', pretty)
            continue
        # Else assume move input — accept a variety of formats and re-prompt until valid
        def parse_move_text(text):
            text = text.strip()
            if not text:
                raise ValueError('empty input')
            # Normalize separators
            t = text.replace('->', ' ').replace('-', ' ').replace(',', ' ')
            parts_local = t.split()
            promotion = None
            if len(parts_local) == 1:
                token = parts_local[0]
                if len(token) == 4 or len(token) == 5:
                    from_sq = token[0:2]
                    to_sq = token[2:4]
                    promotion = token[4] if len(token) == 5 else None
                else:
                    raise ValueError('expected move like e2e4 or "e2 e4"')
            else:
                from_sq = parts_local[0]
                to_sq = parts_local[1]
                if len(parts_local) >= 3:
                    promotion = parts_local[2]

            # Validate algebraic squares
            fr, fc = from_algebraic_notation(from_sq)
            tr, tc = from_algebraic_notation(to_sq)
            return fr, fc, tr, tc, promotion

        parsed_move = None
        attempt_text = text
        handled_command = False
        while parsed_move is None:
            try:
                fr, fc, tr, tc, promotion = parse_move_text(attempt_text)
                parsed_move = (fr, fc, tr, tc, promotion)
                break
            except ValueError as exc:
                # If the user entered a different command now, handle it
                maybe = attempt_text.split()
                if maybe:
                    maybe_cmd = maybe[0].lower()
                    if maybe_cmd in ('quit', 'exit', 'help', 'undo', 'moves', 'history', 'fen'):
                        parts = maybe
                        cmd = maybe_cmd
                        handled_command = True
                        break
                print('Invalid move format:', exc)
                attempt_text = input("Enter move (e.g. e2 e4) or a command ('help'): ").strip()
                if not attempt_text:
                    continue
        if handled_command:
            continue
        fr, fc, tr, tc, promotion = parsed_move

        # Check piece ownership
        piece = game.board[fr][fc]
        if piece == '_' or piece is None:
            print('No piece at', to_algebraic_notation(fr, fc))
            continue
        if piece[0] != game.current_player:
            print("That's not your piece")
            continue

        # Check move legality
        legal = game.legal_moves_for(fr, fc)
        allowed = False
        for m in legal:
            if isinstance(m, tuple) and len(m) == 2 and isinstance(m[0], tuple):
                dest = m[0]
            else:
                dest = m
            if dest == (tr, tc):
                allowed = True
                break
        if not allowed:
            print('Illegal move. Use "moves <square>" to list legal moves for a piece')
            continue

        # Execute move
        game.apply_move(fr, fc, tr, tc, promotion)

        # After move, check game state for check/checkmate/stalemate
        to_move = game.current_player  # player to move after the move we just made
        if is_checkmate(game.board, to_move):
            print('Checkmate!')
            winner = 'White' if to_move == 'b' else 'Black'
            print(f"{winner} wins.")
            break
        if is_stalemate(game.board, to_move):
            print('Stalemate — draw.')
            break
        if is_in_check(game.board, to_move):
            print(f"{ 'White' if to_move == 'w' else 'Black'} is in check.")

        continue


if __name__ == '__main__':
    start_cli()
