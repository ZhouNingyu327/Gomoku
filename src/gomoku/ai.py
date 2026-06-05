"""Minimax + Alpha-Beta 剪枝 AI（含必胜/必防启发）。

模块结构：
  1. 着法生成   — 合法点、必胜扫描、启发式排序
  2. minimax   — 递归搜索 + Alpha-Beta 剪枝
  3. choose_move — 对外接口：战术优先，再深度搜索
"""

from __future__ import annotations

from dataclasses import dataclass

from .board import BLACK, WHITE, Board
from .eval import evaluate
from .forbidden import is_forbidden_move

# 搜索树中“已分胜负”的极大/极小分值（远大于评估函数中的棋型分）
WIN_SCORE = 10**9


# ---------------------------------------------------------------------------
# 着法生成
# ---------------------------------------------------------------------------


def _legal_moves(board: Board, color: int) -> list[tuple[int, int]]:
    """当前方所有合法候选点：已有棋子周围 2 格内的空位。

    黑棋时排除禁手点（长连 / 三三 / 四四），白棋无禁手。
    """
    moves = [
        (r, c)
        for r, c in board.neighbors(radius=2)
        if not (color == BLACK and is_forbidden_move(board, r, c, BLACK))
    ]
    return moves


def _try_win(board: Board, color: int) -> tuple[int, int] | None:
    """战术层：是否存在一步直接成五的着法。

    对每个合法点试下 → 检查连五 → 立即悔棋恢复。
    用于 choose_move 中的“先赢先挡”，不必进入 Minimax。
    """
    for r, c in _legal_moves(board, color):
        board.place(r, c, color)
        if board.check_win(r, c):
            board.undo()
            return r, c
        board.undo()
    return None


def _ordered_moves(board: Board, color: int, limit: int = 18) -> list[tuple[int, int]]:
    """启发式排序候选着法，供 Minimax 每层扩展。

    对每个候选：试下后用 evaluate 打分，并略奖励靠近天元的位置；
    按分数降序排列，只保留前 limit 个——减少分支、提高 Alpha-Beta 剪枝率。
    空盘时退回天元 (mid, mid)。
    """
    moves = _legal_moves(board, color)
    if not moves:
        mid = board.size // 2
        return [(mid, mid)]
    scored: list[tuple[int, int, int]] = []
    for r, c in moves:
        board.place(r, c, color)
        s = evaluate(board, color)
        board.undo()
        mid = board.size // 2
        s += max(0, 6 - (abs(r - mid) + abs(c - mid)))
        scored.append((r, c, s))
    scored.sort(key=lambda x: x[2], reverse=True)
    return [(r, c) for r, c, _ in scored[:limit]]


# ---------------------------------------------------------------------------
# Minimax + Alpha-Beta
# ---------------------------------------------------------------------------


def minimax(
    board: Board,
    depth: int,
    alpha: int,
    beta: int,
    maximizing: bool,
    me: int,
) -> tuple[int, tuple[int, int] | None]:
    """Minimax 搜索，带 Alpha-Beta 剪枝。

    参数：
        depth       — 剩余搜索层数（每落一子减 1）
        alpha, beta — 剪枝窗口：当前路径上 Max 的下界 / Min 的上界
        maximizing  — True 表示当前层为 AI（me）走，要取子节点最大值
        me          — AI 棋子颜色；所有分数均从 AI 视角（越大越有利）

    返回：
        (局面分数, 本层最优着法)；着法仅在根层或需要时由调用方使用。
    """
    # 终止条件 1：上一手已形成五连
    if board.last_move:
        win = board.check_win(*board.last_move)
        if win:
            return (WIN_SCORE if win.winner == me else -WIN_SCORE), board.last_move

    # 终止条件 2：搜到深度上限或棋盘已满 → 用评估函数给叶子打分
    if depth == 0 or board.is_full():
        return int(evaluate(board, me)), None

    opp = WHITE if me == BLACK else BLACK
    color = me if maximizing else opp  # 本层轮到谁下
    moves = _ordered_moves(board, color)
    if not moves:
        return int(evaluate(board, me)), None

    best_move: tuple[int, int] | None = moves[0]

    # ---------- Max 层：AI 走，选分数最高的分支 ----------
    if maximizing:
        value = -10**10
        for r, c in moves:
            board.place(r, c, color)
            child, _ = minimax(board, depth - 1, alpha, beta, False, me)
            board.undo()
            if child > value:
                value = child
                best_move = (r, c)
            alpha = max(alpha, value)  # 更新 Max 下界
            if alpha >= beta:          # Beta 剪枝：对手不会选更差的分支
                break
        return value, best_move

    # ---------- Min 层：对手走，选分数最低的分支（对 AI 最不利） ----------
    value = 10**10
    for r, c in moves:
        board.place(r, c, color)
        child, _ = minimax(board, depth - 1, alpha, beta, True, me)
        board.undo()
        if child < value:
            value = child
            best_move = (r, c)
        beta = min(beta, value)  # 更新 Min 上界
        if alpha >= beta:       # Alpha 剪枝
            break
    return value, best_move


# ---------------------------------------------------------------------------
# 对外接口
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class MoveChoice:
    """AI 选点结果：坐标 + 决策来源（供界面展示）。"""

    row: int
    col: int
    strategy: str  # 必胜 | 必防 | Minimax | 启发兜底


def choose_move_detail(board: Board, ai_color: int, depth: int = 4) -> MoveChoice:
    """AI 选点入口，返回坐标与策略标签。"""
    opp = WHITE if ai_color == BLACK else BLACK

    win = _try_win(board, ai_color)
    if win:
        return MoveChoice(win[0], win[1], "必胜")

    block = _try_win(board, opp)
    if block:
        return MoveChoice(block[0], block[1], "必防")

    _, move = minimax(board, depth, -10**10, 10**10, True, ai_color)
    if move:
        return MoveChoice(move[0], move[1], "Minimax")

    fallback = _ordered_moves(board, ai_color, limit=1)[0]
    return MoveChoice(fallback[0], fallback[1], "启发兜底")


def choose_move(board: Board, ai_color: int, depth: int = 4) -> tuple[int, int]:
    """AI 选点（仅坐标，兼容旧调用）。"""
    choice = choose_move_detail(board, ai_color, depth)
    return choice.row, choice.col
