"""五子棋 Pygame — 人机交替交互。"""

from __future__ import annotations

import sys
import threading
from pathlib import Path
from queue import Empty, Queue

import pygame

from src.gomoku.board import BLACK, WHITE
from src.gomoku.game import GameMode, GomokuGame

BOARD_PX = 640
MARGIN = 36
SIDEBAR = 260
STONE_R = 14

C_WOOD = (220, 179, 92)
C_LINE = (60, 40, 20)
C_BLACK = (25, 25, 30)
C_WHITE = (245, 245, 240)
C_HIGHLIGHT = (255, 80, 60)
C_HOVER = (100, 180, 255, 90)
C_WIN = (255, 215, 0)
C_PANEL = (32, 34, 44)
C_TEXT = (235, 235, 240)
C_ACCENT = (100, 200, 255)


def _font_paths() -> list[Path]:
    if sys.platform == "win32":
        return [
            Path(r"C:\Windows\Fonts\msyh.ttc"),
            Path(r"C:\Windows\Fonts\simhei.ttf"),
            Path(r"C:\Windows\Fonts\arial.ttf"),
        ]
    if sys.platform == "darwin":
        return [
            Path("/System/Library/Fonts/PingFang.ttc"),
            Path("/System/Library/Fonts/STHeiti Light.ttc"),
            Path("/Library/Fonts/Arial Unicode.ttf"),
        ]
    return [
        Path("/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"),
        Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ]


def _font(size: int) -> pygame.font.Font:
    for p in _font_paths():
        if p.exists():
            return pygame.font.Font(str(p), size)
    return pygame.font.Font(None, size)


def _grid_to_px(r: int, c: int, cell: float) -> tuple[int, int]:
    return int(MARGIN + c * cell), int(MARGIN + r * cell)


def _px_to_grid(x: int, y: int, cell: float, size: int) -> tuple[int, int] | None:
    c = round((x - MARGIN) / cell)
    r = round((y - MARGIN) / cell)
    if 0 <= r < size and 0 <= c < size:
        return r, c
    return None


def _draw_board(
    surface: pygame.Surface,
    game: GomokuGame,
    cell: float,
    hover: tuple[int, int] | None,
) -> None:
    size = game.board.size
    pygame.draw.rect(surface, C_WOOD, pygame.Rect(0, 0, BOARD_PX, BOARD_PX), border_radius=8)

    x_left, _ = _grid_to_px(0, 0, cell)
    x_right, _ = _grid_to_px(0, size - 1, cell)
    _, y_top = _grid_to_px(0, 0, cell)
    _, y_bottom = _grid_to_px(size - 1, 0, cell)
    for i in range(size):
        _, y = _grid_to_px(i, 0, cell)
        pygame.draw.line(surface, C_LINE, (x_left, y), (x_right, y), 1)
        x, _ = _grid_to_px(0, i, cell)
        pygame.draw.line(surface, C_LINE, (x, y_top), (x, y_bottom), 1)

    if size == 15:
        for r, c in ((3, 3), (3, 11), (11, 3), (11, 11), (7, 7)):
            cx, cy = _grid_to_px(r, c, cell)
            pygame.draw.circle(surface, C_LINE, (cx, cy), 4)

    if hover and game.can_play(*hover):
        cx, cy = _grid_to_px(hover[0], hover[1], cell)
        preview = C_BLACK if game.human_color == BLACK else C_WHITE
        if game.mode == GameMode.PVP:
            preview = C_BLACK if game.current == BLACK else C_WHITE
        s = pygame.Surface((STONE_R * 2, STONE_R * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*preview[:3], 110), (STONE_R, STONE_R), STONE_R)
        surface.blit(s, (cx - STONE_R, cy - STONE_R))

    win_set = set(game.win_info.line) if game.win_info else set()
    last = game.board.last_move

    for r in range(size):
        for c in range(size):
            stone = game.board.get(r, c)
            if stone == 0:
                continue
            cx, cy = _grid_to_px(r, c, cell)
            color = C_BLACK if stone == BLACK else C_WHITE
            pygame.draw.circle(surface, color, (cx, cy), STONE_R)
            pygame.draw.circle(surface, (80, 80, 80), (cx, cy), STONE_R, 1)
            if last == (r, c):
                pygame.draw.circle(surface, C_HIGHLIGHT, (cx, cy), 5)
            if (r, c) in win_set:
                pygame.draw.circle(surface, C_WIN, (cx, cy), STONE_R + 3, 3)


def _turn_message(game: GomokuGame, ai_thinking: bool) -> tuple[str, tuple[int, int, int]]:
    if game.over:
        if game.win_info:
            if game.mode == GameMode.PVE:
                you_win = game.win_info.winner == game.human_color
                return ("你赢了！" if you_win else "电脑赢了！"), (C_WIN if you_win else (255, 120, 100))
            who = "黑棋" if game.win_info.winner == BLACK else "白棋"
            return f"{who} 获胜", C_WIN
        return "平局", C_TEXT
    if ai_thinking or game.ai_busy:
        return "电脑思考中…", C_ACCENT
    if game.mode == GameMode.PVE:
        you = "黑棋" if game.human_color == BLACK else "白棋"
        return f"请你落子（{you}）", (120, 230, 140)
    who = "黑棋" if game.current == BLACK else "白棋"
    return f"轮到 {who}", C_TEXT


def _draw_sidebar(
    surface: pygame.Surface,
    game: GomokuGame,
    fonts: dict,
    ai_thinking: bool,
) -> None:
    rect = pygame.Rect(BOARD_PX, 0, SIDEBAR, BOARD_PX)
    pygame.draw.rect(surface, C_PANEL, rect)
    x = BOARD_PX + 16
    y = 20
    surface.blit(fonts["title"].render("五子棋", True, C_TEXT), (x, y))
    y += 36
    surface.blit(fonts["sm"].render("人机对战 · 轮流落子", True, (160, 165, 180)), (x, y))
    y += 32

    msg, color = _turn_message(game, ai_thinking)
    surface.blit(fonts["md"].render(msg, True, color), (x, y))
    y += 32

    if game.forbidden_hint:
        surface.blit(fonts["sm"].render(game.forbidden_hint, True, (255, 120, 100)), (x, y))
        y += 24

    if game.mode == GameMode.PVE:
        you = "黑" if game.human_color == BLACK else "白"
        ai = "白" if game.human_color == BLACK else "黑"
        surface.blit(fonts["sm"].render(f"你: {you}棋    电脑: {ai}棋", True, C_TEXT), (x, y))
        y += 24
        if game.last_ai_move:
            ar, ac = game.last_ai_move
            surface.blit(fonts["sm"].render(f"电脑上一手: ({ar},{ac})", True, (160, 165, 180)), (x, y))
            y += 24
        if game.last_ai_strategy:
            surface.blit(
                fonts["sm"].render(f"决策: {game.last_ai_strategy}", True, (120, 200, 255)),
                (x, y),
            )
            y += 24

    surface.blit(fonts["sm"].render(f"AI 搜索深度: {game.ai_depth}", True, (160, 165, 180)), (x, y))
    y += 36

    flow = [
        "【对局流程】",
        "1. 你点击落一子",
        "2. 电脑自动应一手",
        "3. 重复直到分胜负",
        "",
        "左键: 落子",
        "U: 悔棋(撤回一轮)",
        "R: 重开",
        "B: 切换执黑/执白",
        "P: 双人对战",
        "F: 黑棋禁手开关",
        "[ / ]: AI 深度",
        "",
        "黑棋禁手: 长连/三三/四四",
    ]
    for line in flow:
        surface.blit(fonts["sm"].render(line, True, (150, 155, 170)), (x, y))
        y += 22


def _start_ai_thread(game: GomokuGame, out: Queue) -> None:
    def worker() -> None:
        move = choose_move_bg(game)
        out.put(move)

    threading.Thread(target=worker, daemon=True).start()


def choose_move_bg(game: GomokuGame) -> tuple[int, int, str] | None:
    from src.gomoku.ai import choose_move_detail

    choice = choose_move_detail(game.board.copy(), game.ai_color, game.ai_depth)
    return choice.row, choice.col, choice.strategy


def run_gomoku() -> int:
    pygame.init()
    game = GomokuGame.new(mode=GameMode.PVE, human_color=BLACK, ai_depth=4)
    size = game.board.size
    cell = (BOARD_PX - 2 * MARGIN) / (size - 1)
    screen = pygame.display.set_mode((BOARD_PX + SIDEBAR, BOARD_PX))
    pygame.display.set_caption("五子棋 — 人机对战")
    clock = pygame.time.Clock()
    fonts = {"title": _font(26), "md": _font(18), "sm": _font(14)}

    hover: tuple[int, int] | None = None
    ai_queue: Queue | None = None
    ai_thinking = False

    def request_ai() -> None:
        nonlocal ai_queue, ai_thinking
        if not game.is_ai_turn() and not game.needs_opening_ai():
            return
        if ai_thinking:
            return
        ai_thinking = True
        ai_queue = Queue()
        _start_ai_thread(game, ai_queue)

    def poll_ai() -> None:
        nonlocal ai_thinking, ai_queue
        if not ai_thinking or ai_queue is None:
            return
        try:
            move = ai_queue.get_nowait()
        except Empty:
            return
        if move and not game.over:
            r, c, strategy = move
            game.commit_ai_move(r, c, strategy)
        ai_thinking = False
        ai_queue = None

    if game.needs_opening_ai():
        request_ai()

    running = True
    while running:
        poll_ai()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEMOTION:
                if event.pos[0] < BOARD_PX:
                    hover = _px_to_grid(*event.pos, cell, size)
                else:
                    hover = None
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if event.pos[0] >= BOARD_PX:
                    continue
                pos = _px_to_grid(*event.pos, cell, size)
                if pos and game.human_play(*pos):
                    if game.is_ai_turn():
                        request_ai()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    game.reset()
                    game.forbidden_hint = None
                    ai_thinking = False
                    ai_queue = None
                    if game.needs_opening_ai():
                        request_ai()
                elif event.key == pygame.K_u:
                    game.undo()
                    ai_thinking = False
                    ai_queue = None
                elif event.key == pygame.K_b:
                    hc = WHITE if game.human_color == BLACK else BLACK
                    game.reset(GameMode.PVE, hc)
                    ai_thinking = False
                    ai_queue = None
                    if game.needs_opening_ai():
                        request_ai()
                elif event.key == pygame.K_p:
                    game.reset(GameMode.PVP)
                    ai_thinking = False
                    ai_queue = None
                elif event.key == pygame.K_f:
                    game.enforce_forbidden = not game.enforce_forbidden
                    game.forbidden_hint = None
                elif event.key == pygame.K_LEFTBRACKET:
                    game.ai_depth = max(2, game.ai_depth - 1)
                elif event.key == pygame.K_RIGHTBRACKET:
                    game.ai_depth = min(6, game.ai_depth + 1)

        screen.fill((18, 20, 28))
        _draw_board(screen, game, cell, hover)
        _draw_sidebar(screen, game, fonts, ai_thinking)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    return 0
