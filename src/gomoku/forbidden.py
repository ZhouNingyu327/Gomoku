"""黑棋禁手检测（连珠 Renju 规则：长连、四四、三三）。"""

from __future__ import annotations

from .board import BLACK, EMPTY, WHITE, Board, DIRS

OPEN_THREE_PATTERNS = (".XXX.",)
FOUR_PATTERNS = (
    ".XXXX.",
    "OXXXX.",
    ".XXXXO",
    "#XXXX.",
    ".XXXX#",
    "OXXXX#",
    "#XXXXO",
)


def _line_at(
    board: Board, r: int, c: int, dr: int, dc: int, me: int = BLACK, span: int = 11
) -> tuple[str, int]:
    """与 eval.py 相同：以 (r,c) 为中心取线段，盘外记为 #。"""
    half = span // 2
    cells: list[str] = []
    for i in range(-half, half + 1):
        nr, nc = r + dr * i, c + dc * i
        if not board.in_bounds(nr, nc):
            cells.append("#")
        else:
            v = board.get(nr, nc)
            if v == me:
                cells.append("X")
            elif v == EMPTY:
                cells.append(".")
            else:
                cells.append("O")
    return "".join(cells), half


def _count_patterns(line: str, center: int, patterns: tuple[str, ...]) -> int:
    total = 0
    for pat in patterns:
        plen = len(pat)
        for i in range(len(line) - plen + 1):
            if line[i : i + plen] == pat and i <= center < i + plen:
                total += 1
    return total


def _overline(board: Board, r: int, c: int) -> bool:
    for dr, dc in DIRS:
        forward = board.count_line(r + dr, c + dc, dr, dc, BLACK)
        backward = board.count_line(r - dr, c - dc, -dr, -dc, BLACK)
        if forward + backward + 1 > 5:
            return True
    return False


def forbidden_reason(board: Board, r: int, c: int, color: int = BLACK) -> str | None:
    """落子后若违例返回禁手名称，否则 None。调用方须已 place 黑子于 (r,c)。"""
    if color != BLACK or board.get(r, c) != BLACK:
        return None

    if _overline(board, r, c):
        return "长连"
    if board.check_win(r, c):
        return None

    open_three = 0
    fours = 0
    for dr, dc in DIRS:
        line, center = _line_at(board, r, c, dr, dc, BLACK)
        open_three += _count_patterns(line, center, OPEN_THREE_PATTERNS)
        fours += _count_patterns(line, center, FOUR_PATTERNS)

    if open_three >= 2:
        return "三三"
    if fours >= 2:
        return "四四"
    return None


def is_forbidden_move(board: Board, r: int, c: int, color: int = BLACK) -> bool:
    if color != BLACK or not board.empty(r, c):
        return False
    board.place(r, c, color)
    try:
        return forbidden_reason(board, r, c, color) is not None
    finally:
        board.undo()


def check_forbidden(board: Board, r: int, c: int, color: int = BLACK) -> str | None:
    """试探落子并返回禁手原因（不落子到原盘）。"""
    if color != BLACK or not board.empty(r, c):
        return None
    board.place(r, c, color)
    try:
        return forbidden_reason(board, r, c, color)
    finally:
        board.undo()
