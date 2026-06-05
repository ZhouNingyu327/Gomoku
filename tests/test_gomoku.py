import unittest

from src.gomoku.ai import _legal_moves, choose_move_detail
from src.gomoku.board import BLACK, WHITE, Board
from src.gomoku.forbidden import is_forbidden_move
from src.gomoku.game import GameMode, GomokuGame


class TestGomoku(unittest.TestCase):
    def test_horizontal_win(self):
        b = Board(9)
        for c in range(5):
            b.place(4, c, BLACK)
        win = b.check_win(4, 4)
        self.assertIsNotNone(win)
        self.assertEqual(win.winner, BLACK)

    def test_human_ai_alternate(self):
        g = GomokuGame.new(size=9, mode=GameMode.PVE, ai_depth=2)
        self.assertTrue(g.human_play(4, 4))
        self.assertTrue(g.is_ai_turn())
        g.ai_play()
        self.assertEqual(len(g.board.history), 2)
        self.assertTrue(g.is_human_turn())
        self.assertIn(g.last_ai_strategy, ("必胜", "必防", "Minimax", "启发兜底"))

    def test_undo_pve(self):
        g = GomokuGame.new(size=9, mode=GameMode.PVE, ai_depth=2)
        g.human_play(4, 4)
        g.ai_play()
        g.undo()
        self.assertEqual(len(g.board.history), 0)

    def test_cannot_play_when_over(self):
        g = GomokuGame.new(size=9, mode=GameMode.PVE)
        for c in range(4):
            g.board.place(4, c, BLACK)
        g.board.place(4, 4, BLACK)
        g._check_end(4, 4)
        self.assertTrue(g.over)
        self.assertFalse(g.human_play(0, 0))

    def test_opening_ai_when_human_white(self):
        g = GomokuGame.new(size=9, mode=GameMode.PVE, human_color=WHITE, ai_depth=2)
        self.assertTrue(g.needs_opening_ai())
        g.ai_play()
        self.assertEqual(len(g.board.history), 1)
        self.assertEqual(g.board.history[0][2], BLACK)
        self.assertTrue(g.is_human_turn())

    def test_ai_black_never_chooses_forbidden(self):
        b = Board(15)
        for r, c in ((7, 5), (7, 6), (5, 7), (6, 7)):
            b.place(r, c, BLACK)
        for r, c in _legal_moves(b, BLACK):
            self.assertFalse(is_forbidden_move(b, r, c, BLACK))
        choice = choose_move_detail(b, BLACK, depth=2)
        self.assertFalse(is_forbidden_move(b, choice.row, choice.col, BLACK))


if __name__ == "__main__":
    unittest.main()
