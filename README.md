# Gomoku — 五子棋 AI

**数算B课程大作业** · 15×15 五子棋 · 黑棋连珠禁手 · **Minimax + Alpha-Beta** 人机对战

**GitHub：** `https://github.com/你的用户名/Gomoku`（请替换为实际仓库地址）

---

## 项目背景

五子棋规则简洁，但状态空间随棋盘和步数快速增长，是实践**博弈树搜索**与**启发式评估**的典型场景。本项目在标准五子棋上实现：

- 完整对局流程（人机轮流、双人对战、悔棋）
- **连珠规则下黑棋禁手**（长连、三三、四四）
- 基于 **Minimax + Alpha-Beta 剪枝** 的电脑对手

目标：将课堂所学的搜索、剪枝、评估与规则约束落地为可运行、可测试、可演示的完整小项目。

---

## 核心算法（课程知识点）

| 知识点 | 实现 | 文件 |
|--------|------|------|
| 博弈树 / Minimax | 极大极小递归，固定深度搜索 | `src/gomoku/ai.py` |
| Alpha-Beta 剪枝 | `alpha`/`beta` 窗口剪枝 | `src/gomoku/ai.py` |
| 启发式评估 | 棋型串匹配 + 位置分 | `src/gomoku/eval.py` |
| 规则约束 | 黑棋禁手检测 | `src/gomoku/forbidden.py` |
| 模块化工程 | 逻辑与 Pygame UI 分离 | `src/gomoku/` / `src/ui/` |

**决策顺序：** 必胜 → 必防 → Minimax(深度 d) → 启发式兜底。  
**复杂度：** 约 O(b^d)，b ≤ 18（候选着法上限），默认 d = 4。

详细说明见 [`docs/gomoku.md`](docs/gomoku.md)；课程报告见 [`docs/report.md`](docs/report.md)。

---

## 功能演示

截图请放入 [`docs/screenshots/`](docs/screenshots/)（运行游戏后自行截取主界面、对局、禁手提示、胜负画面）。

```powershell
python assignment.py
```

**对局流程：** 你落一子 → 电脑自动应一手 → 循环直至胜负。侧栏显示电脑**决策来源**（必胜 / 必防 / Minimax）。

| 按键 | 作用 |
|------|------|
| 左键 | 你的回合落子（悬停预览） |
| `B` | 切换执黑 / 执白 |
| `P` | 双人对战 |
| `F` | 开关黑棋禁手（人人模式） |
| `U` | 悔棋（人机模式撤回一轮） |
| `R` | 重新开始 |
| `[` / `]` | AI 深度 2–6（默认 4） |

---

## 黑棋禁手（连珠）

仅**黑棋**受限；白棋无禁手。

| 禁手 | 说明 |
|------|------|
| **长连** | 落子后连续黑子 > 5（恰好 5 为胜，合法） |
| **三三** | 同时形成两个及以上活三 `.XXX.` |
| **四四** | 同时形成两个及以上四 |

---

## 项目结构

```text
├── src/
│   ├── gomoku/       # board, forbidden, eval, ai, game
│   └── ui/           # gomoku_app.py
├── tests/
├── docs/             # gomoku.md, report.md, screenshots/
├── assignment.py     # 默认入口
├── gomoku.py
├── requirements.txt
├── LICENSE
└── README.md
```

---

## 环境要求

- Python 3.10+
- Windows / macOS / Linux

```powershell
cd PythonProject
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python assignment.py
```

---

## 测试

```powershell
python -m unittest discover -s tests -v
```

---

## AI 工具声明

本项目使用 **Cursor / Copilot 类 AI 工具**辅助以下部分：

- Pygame 界面布局与侧栏文案样板
- README / 报告文档结构与排版
- 部分函数中文注释润色

以下核心逻辑经**本地单元测试与人工阅读核对**，作者对正确性负责：

- `minimax` / Alpha-Beta 递归与剪枝
- `evaluate` 棋型评估
- `forbidden` 禁手判定
- `game` 人机回合状态机

---

## 参考与致谢

- 课程作业说明：[`assignmentP.md`](assignmentP.md)
- Pygame：https://www.pygame.org/docs/

## LICENSE

MIT — 见 [`LICENSE`](LICENSE)
