"""五子棋棋盘与胜负判定。

维护 N×N 网格状态，提供落子/悔棋、五连检测及候选点生成。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterator

# 棋子颜色：0=空位，1=黑棋，2=白棋
EMPTY = 0
BLACK = 1
WHITE = 2

# 四方向增量 (dr, dc)：横、竖、主对角、副对角
DIRS = ((1, 0), (0, 1), (1, 1), (1, -1))


@dataclass
class WinInfo:
    """五连胜利信息：获胜方颜色及连成五子的坐标列表。"""

    winner: int
    line: list[tuple[int, int]]


class Board:
    """五子棋棋盘：二维网格 + 落子历史，支持复制与悔棋。"""

    def __init__(self, size: int = 15) -> None:
        self.size = size
        self.grid = [[EMPTY] * size for _ in range(size)]
        self.history: list[tuple[int, int, int]] = []  # (行, 列, 颜色)
        self.last_move: tuple[int, int] | None = None

    def copy(self) -> Board:
        """深拷贝棋盘，供搜索/模拟分支使用。"""
        b = Board(self.size)
        b.grid = [row[:] for row in self.grid]
        b.history = self.history[:]
        b.last_move = self.last_move
        return b

    def in_bounds(self, r: int, c: int) -> bool:
        """坐标是否在棋盘范围内。"""
        return 0 <= r < self.size and 0 <= c < self.size

    def get(self, r: int, c: int) -> int:
        return self.grid[r][c]

    def empty(self, r: int, c: int) -> bool:
        """该格在界内且为空。"""
        return self.in_bounds(r, c) and self.grid[r][c] == EMPTY

    def place(self, r: int, c: int, color: int) -> None:
        """落子并记录历史；重复落子抛出 ValueError。"""
        if not self.empty(r, c):
            raise ValueError(f"非法落子 ({r},{c})")
        self.grid[r][c] = color
        self.history.append((r, c, color))
        self.last_move = (r, c)

    def undo(self) -> None:
        """撤销最近一手；无历史则静默返回。"""
        if not self.history:
            return
        r, c, _ = self.history.pop()
        self.grid[r][c] = EMPTY
        self.last_move = self.history[-1][:2] if self.history else None

    def count_line(self, r: int, c: int, dr: int, dc: int, color: int) -> int:
        """从 (r,c) 沿 (dr,dc) 方向统计连续同色棋子数（不含起点）。"""
        n = 0
        cr, cc = r, c
        while self.in_bounds(cr, cc) and self.grid[cr][cc] == color:
            n += 1
            cr += dr
            cc += dc
        return n

    def check_win(self, r: int, c: int) -> WinInfo | None:
        """检测 (r,c) 落子后是否形成五连；是则返回 WinInfo。"""
        color = self.grid[r][c]
        if color == EMPTY:
            return None
        for dr, dc in DIRS:
            # 正反向延伸 + 当前子 = 该方向总连子数
            forward = self.count_line(r + dr, c + dc, dr, dc, color)
            backward = self.count_line(r - dr, c - dc, -dr, -dc, color)
            total = forward + backward + 1
            if total >= 5:
                line = self._collect_line(r, c, dr, dc, color)
                return WinInfo(winner=color, line=line[:5])
        return None

    def _collect_line(
        self, r: int, c: int, dr: int, dc: int, color: int
    ) -> list[tuple[int, int]]:
        """收集某方向上以 (r,c) 为中心的全部同色连子坐标。"""
        cells = [(r, c)]
        cr, cc = r + dr, c + dc
        while self.in_bounds(cr, cc) and self.grid[cr][cc] == color:
            cells.append((cr, cc))
            cr += dr
            cc += dc
        cr, cc = r - dr, c - dc
        while self.in_bounds(cr, cc) and self.grid[cr][cc] == color:
            cells.insert(0, (cr, cc))
            cr -= dr
            cc -= dc
        return cells

    def is_full(self) -> bool:
        """棋盘是否已无空位（和棋判定用）。"""
        return all(cell != EMPTY for row in self.grid for cell in row)

    def neighbors(self, radius: int = 2) -> Iterator[tuple[int, int]]:
        """候选落点：已有棋子周围空位；空盘则返回天元。"""
        seen: set[tuple[int, int]] = set()
        stones = [(r, c) for r in range(self.size) for c in range(self.size) if self.grid[r][c]]
        if not stones:
            mid = self.size // 2
            yield mid, mid
            return
        for sr, sc in stones:
            for dr in range(-radius, radius + 1):
                for dc in range(-radius, radius + 1):
                    if dr == 0 and dc == 0:
                        continue
                    r, c = sr + dr, sc + dc
                    if self.empty(r, c) and (r, c) not in seen:
                        seen.add((r, c))
                        yield r, c
