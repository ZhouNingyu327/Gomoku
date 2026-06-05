"""五子棋对局状态机 — 人机交替：玩家一手 → AI 一手。"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

from .ai import choose_move_detail
from .board import BLACK, WHITE, Board, WinInfo
from .forbidden import check_forbidden, is_forbidden_move


class GameMode(Enum):
    PVP = "人人对战"
    PVE = "人机对战"


@dataclass
class GomokuGame:
    board: Board
    mode: GameMode = GameMode.PVE
    human_color: int = BLACK
    current: int = BLACK
    win_info: WinInfo | None = None
    ai_depth: int = 4
    ai_busy: bool = False
    last_ai_move: tuple[int, int] | None = field(default=None, repr=False)
    last_ai_strategy: str | None = field(default=None, repr=False)
    enforce_forbidden: bool = True
    forbidden_hint: str | None = field(default=None, repr=False)

    @classmethod
    def new(
        cls,
        size: int = 15,
        mode: GameMode = GameMode.PVE,
        human_color: int = BLACK,
        ai_depth: int = 4,
    ) -> GomokuGame:
        return cls(
            board=Board(size),
            mode=mode,
            human_color=human_color,
            current=BLACK,
            ai_depth=ai_depth,
        )

    @property
    def over(self) -> bool:
        return self.win_info is not None or self.board.is_full()

    @property
    def ai_color(self) -> int:
        return WHITE if self.human_color == BLACK else BLACK

    def is_human_turn(self) -> bool:
        return (
            not self.over
            and not self.ai_busy
            and self.mode == GameMode.PVE
            and self.current == self.human_color
        )

    def is_ai_turn(self) -> bool:
        return (
            not self.over
            and not self.ai_busy
            and self.mode == GameMode.PVE
            and self.current == self.ai_color
        )

    def _forbidden_applies(self, color: int) -> bool:
        return self.enforce_forbidden and color == BLACK

    def can_play(self, r: int, c: int) -> bool:
        if self.mode == GameMode.PVP:
            if self.over or not self.board.empty(r, c):
                return False
            if self._forbidden_applies(self.current):
                return check_forbidden(self.board, r, c, BLACK) is None
            return True
        if not self.is_human_turn() or not self.board.empty(r, c):
            return False
        if self._forbidden_applies(self.human_color):
            return check_forbidden(self.board, r, c, BLACK) is None
        return True

    def human_play(self, r: int, c: int) -> bool:
        """玩家落子；成功则轮到 AI（由界面触发 ai_play）。"""
        self.forbidden_hint = None
        if self.mode == GameMode.PVP:
            if self.over or not self.board.empty(r, c):
                return False
            color = self.current
        elif not self.is_human_turn() or not self.board.empty(r, c):
            return False
        else:
            color = self.human_color

        if self._forbidden_applies(color):
            reason = check_forbidden(self.board, r, c, BLACK)
            if reason:
                self.forbidden_hint = f"禁手：{reason}"
                return False

        self.board.place(r, c, color)
        self._check_end(r, c)
        if not self.over:
            self.current = WHITE if color == BLACK else BLACK
        return True

    def commit_ai_move(self, r: int, c: int, strategy: str | None = None) -> bool:
        """将 AI 选点提交到棋盘；黑棋 AI 二次校验禁手。"""
        if self.over or not self.board.empty(r, c):
            return False
        if self._forbidden_applies(self.ai_color) and is_forbidden_move(
            self.board, r, c, BLACK
        ):
            return False
        self.board.place(r, c, self.ai_color)
        self.last_ai_move = (r, c)
        self.last_ai_strategy = strategy
        self._check_end(r, c)
        if not self.over:
            self.current = self.human_color
        return True

    def ai_play(self) -> tuple[int, int] | None:
        """同步 AI 落一手（测试用）。"""
        if not self.is_ai_turn() and not self.needs_opening_ai():
            return None
        choice = choose_move_detail(self.board, self.ai_color, self.ai_depth)
        if not self.commit_ai_move(choice.row, choice.col, choice.strategy):
            return None
        return choice.row, choice.col

    def _check_end(self, r: int, c: int) -> None:
        win = self.board.check_win(r, c)
        if win:
            self.win_info = win

    def undo(self) -> None:
        if not self.board.history:
            return
        steps = 2 if self.mode == GameMode.PVE and len(self.board.history) >= 2 else 1
        for _ in range(steps):
            if self.board.history:
                self.board.undo()
        self.win_info = None
        self.last_ai_move = None
        self.last_ai_strategy = None
        if self.board.history:
            self.current = WHITE if self.board.history[-1][2] == BLACK else BLACK
        else:
            self.current = BLACK

    def reset(
        self,
        mode: GameMode | None = None,
        human_color: int | None = None,
    ) -> None:
        mode = mode or self.mode
        human = human_color if human_color is not None else self.human_color
        fresh = GomokuGame.new(self.board.size, mode, human, self.ai_depth)
        self.__dict__.update(fresh.__dict__)

    def needs_opening_ai(self) -> bool:
        """你执白时，AI(黑)先手。"""
        return (
            self.mode == GameMode.PVE
            and self.human_color == WHITE
            and not self.board.history
            and not self.over
        )
