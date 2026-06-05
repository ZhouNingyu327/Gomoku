"""棋型评估：为 Minimax 提供局面分数。"""

from __future__ import annotations

from .board import BLACK, EMPTY, WHITE, Board

SCORE = {
    "FIVE": 10_000_000,
    "OPEN_FOUR": 200_000,
    "FOUR": 25_000,
    "OPEN_THREE": 8_000,
    "THREE": 1_500,
    "OPEN_TWO": 400,
    "TWO": 80,
    "ONE": 10,
}


def _analyze_line(cells: list[int], me: int) -> int:
    opp = WHITE if me == BLACK else BLACK
    s = "".join("X" if x == me else ("O" if x == opp else ".") for x in cells)
    score = 0
    patterns = (
        ("XXXXX", SCORE["FIVE"]),
        (".XXXX.", SCORE["OPEN_FOUR"]),
        ("OXXXX.", SCORE["FOUR"]),
        (".XXXXO", SCORE["FOUR"]),
        (".XXX.", SCORE["OPEN_THREE"]),
        ("OXXX.", SCORE["THREE"]),
        (".XXXO", SCORE["THREE"]),
        (".XX.", SCORE["OPEN_TWO"]),
        ("OXX.", SCORE["TWO"]),
        (".XXO", SCORE["TWO"]),
        (".X.", SCORE["ONE"]),
    )
    for pat, val in patterns:
        if pat in s:
            score += val
    return score


def _line_at(board: Board, r: int, c: int, dr: int, dc: int, me: int, span: int = 11) -> list[int]:
    half = span // 2
    block = WHITE if me == BLACK else BLACK
    cells: list[int] = []
    for i in range(-half, half + 1):
        nr, nc = r + dr * i, c + dc * i
        if board.in_bounds(nr, nc):
            cells.append(board.get(nr, nc))
        else:
            cells.append(block)
    return cells


def _positional(board: Board, me: int) -> int:
    """天元与星位附近略加分。"""
    mid = board.size // 2
    bonus = 0
    for r in range(board.size):
        for c in range(board.size):
            if board.get(r, c) != me:
                continue
            dist = abs(r - mid) + abs(c - mid)
            bonus += max(0, 8 - dist)
    return bonus


def evaluate(board: Board, me: int) -> int:
    opp = WHITE if me == BLACK else BLACK
    my_score = _positional(board, me)
    opp_score = _positional(board, opp)
    checked: set[tuple[int, int, int, int]] = set()
    for r in range(board.size):
        for c in range(board.size):
            if board.get(r, c) == EMPTY:
                continue
            color = board.get(r, c)
            for dr, dc in ((1, 0), (0, 1), (1, 1), (1, -1)):
                key = (r, c, dr, dc)
                if key in checked:
                    continue
                checked.add(key)
                line = _line_at(board, r, c, dr, dc, me)
                if color == me:
                    my_score += _analyze_line(line, me)
                else:
                    opp_score += _analyze_line(line, opp)
    return my_score - int(opp_score * 1.08)
