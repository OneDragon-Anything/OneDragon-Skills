# 实测任务留档

## 已跑实测

### 2026-11-17 · GREEN 通过

- **任务**:退役 MCP 工具 `capture_game_screen`(真实 backend 改动:删工具 + HTTP 对称评估 + backend 方法 + 测试同步 + 双仓提交 + 重启验证)
- **执行方式**:干净子 agent,只给 SKILL.md + 任务说明书(含本机事实:测试仓独立 / 跑测命令 / 并行批纪律 / 重启方式),不喂结论
- **结果**:279 backend 测试全绿;双仓 commit(主仓 fa91f9b3f / 测试仓 34ae2c13);重启后 `tools/list`(37 工具)确认已除名、`GET /game/capture` 404、实调 `analyze_screen(save_image=true)` 正常
- **发现并已修入 skill**:§2.0 缺删除/退役映射(逆依赖链删法 + 消费者查证 + 引用同步 grep + HTTP 端点查证面)——反馈原文要点:清单措辞全为新增心态,删除靠自行推导;5 处 skill/文档引用靠个人习惯抓出而非 skill 指引
- **未采纳的反馈**:BaseException 约束耦合在「写工具」节(执行者自认非问题);步骤 6 复核措辞(现文已有括号处理,读漏)

## 负例问法(看着相关但不应触发本 skill)

- 「帮我用 MCP 工具打开游戏跑一条龙」——工具**使用**,玩家场景 → sr-od 玩家 skill / guide,不是 backend 开发
- 「op 跑到一半卡住了,帮我排查」→ od-dev-debug-automation
- 「给某某画面建个 area / 加个模板」→ od-dev-screen-onboarding
