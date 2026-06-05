# 数算B大作业报告 — Gomoku 五子棋 AI

> **GitHub 仓库：** `https://github.com/你的用户名/Gomoku`（提交前替换为真实链接）  
> **姓名 / 学号：** （填写）  
> **日期：** 2026 年

---

## 1. 项目摘要

本项目实现 15×15 **五子棋人机对战**：玩家与电脑轮流落子，支持**黑棋连珠禁手**、悔棋、双人对战。AI 采用 **Minimax + Alpha-Beta 剪枝**，辅以棋型评估、必胜/必防启发式。界面使用 Pygame，核心逻辑与 UI 分离。

---

## 2. 项目背景

五子棋规则简单但搜索空间大，适合用博弈树算法实践课堂知识。本项目在经典五子棋上增加**连珠禁手**（长连、三三、四四），使黑方规则更接近正式比赛，并迫使 AI 在合法着法集合内搜索，体现「算法 + 规则约束」的综合应用。

---

## 3. 核心算法

| 算法 / 结构 | 实现位置 | 复杂度（简述） |
|-------------|----------|----------------|
| 邻接式棋盘、连五判定 | `board.py` | 落子 O(1)，判胜 O(1)（仅查最后一手四方向） |
| 禁手模式扫描 | `forbidden.py` | O(1) 每点（四方向 × 定长线段） |
| 棋型评估 | `eval.py` | O(V) 每局面，V 为已有棋子数 |
| Minimax + Alpha-Beta | `ai.py` | O(b^d)，b≤18，d 默认 4 |
| 人机状态机 | `game.py` | 事件驱动，无额外渐近复杂度 |

**Minimax 伪代码：**

```
function minimax(state, depth, maximizing):
    if 终局 or depth=0: return evaluate(state)
    if maximizing:
        return max(minimax(child, depth-1, false) for each move)
    else:
        return min(minimax(child, depth-1, true) for each move)
```

Alpha-Beta 在 `alpha >= beta` 时剪枝，着法按评估分预排序以提高剪枝率。

---

## 4. 模块结构

```text
src/gomoku/   board, forbidden, eval, ai, game
src/ui/       gomoku_app.py
tests/        单元测试
```

---

## 5. 创新点与亮点

- **连珠禁手**集成到人机双方（黑棋），非简单五子连珠
- **战术层**：必胜、必防优先于深度搜索
- **后台线程**计算 AI，界面显示「电脑思考中」与决策来源（必胜/必防/Minimax）
- **防御性校验**：`commit_ai_move` 对黑棋 AI 二次禁手检查

---

## 6. 运行与测试

```powershell
pip install -r requirements.txt
python assignment.py
python -m unittest discover -s tests -v
```

---

## 7. 自评（对照评分标准）

| 维度 | 自评 | 说明 |
|------|------|------|
| 核心功能 30 | 良～优 | 人机/双人、禁手、悔棋、胜负完整 |
| 知识点 30 | 优 | 自实现 Minimax、Alpha-Beta、评估、禁手 |
| 代码质量 20 | 良 | 模块化、中文注释、单元测试 |
| 文档 10 | 良 | README + 本报告 + 截图目录 |
| 创新 10 | 良 | 禁手 + 决策来源展示 + 后台 AI |

---

## 8. AI 工具声明

使用 Cursor / 大语言模型辅助：项目骨架、Pygame 界面样板、文档排版与注释润色。**Minimax 递归、Alpha-Beta 剪枝、评估函数、禁手判定逻辑**均在本地运行测试并人工核对。详见 README「AI 工具声明」一节。

---

## 9. 参考

- 课程说明：`assignmentP.md`
- Pygame 文档：https://www.pygame.org/docs/
- 算法说明：`docs/gomoku.md`
