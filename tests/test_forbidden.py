import unittest

from src.gomoku.board import BLACK, WHITE, Board
from src.gomoku.forbidden import check_forbidden, forbidden_reason, is_forbidden_move


class TestForbidden(unittest.TestCase):
    def test_overline_six(self):
        b = Board(15)
        for c in range(5):
            b.place(7, c, BLACK)
        self.assertTrue(is_forbidden_move(b, 7, 5))
        reason = check_forbidden(b, 7, 5)
        self.assertEqual(reason, "长连")

    def test_exactly_five_not_overline(self):
        b = Board(15)
        for c in range(4):
            b.place(7, c, BLACK)
        self.assertFalse(is_forbidden_move(b, 7, 4))

    def test_double_open_three(self):
        b = Board(15)
        for r, c in ((7, 5), (7, 6), (5, 7), (6, 7)):
            b.place(r, c, BLACK)
        self.assertTrue(is_forbidden_move(b, 7, 7))
        self.assertEqual(check_forbidden(b, 7, 7), "三三")

    def test_double_four(self):
        b = Board(15)
        for r, c in ((7, 4), (7, 5), (7, 6), (4, 7), (5, 7), (6, 7)):
            b.place(r, c, BLACK)
        self.assertTrue(is_forbidden_move(b, 7, 7))
        self.assertEqual(check_forbidden(b, 7, 7), "四四")

    def test_white_no_forbidden(self):
        b = Board(15)
        for c in range(5):
            b.place(7, c, WHITE)
        self.assertFalse(is_forbidden_move(b, 7, 5, WHITE))

    def test_winning_five_allowed(self):
        b = Board(15)
        for c in range(4):
            b.place(7, c, BLACK)
        b.place(7, 4, BLACK)
        self.assertIsNone(forbidden_reason(b, 7, 4))


if __name__ == "__main__":
    unittest.main()
