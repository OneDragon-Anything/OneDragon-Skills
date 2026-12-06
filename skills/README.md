# skills/

OneDragon 公共 skill,两类:开发者 skill(`od-dev-*`)和不带 dev 的 `od-` skill(操作游戏客户端的启动器)。每个 skill 一个目录:`SKILL.md`(agent 指令)+ `design/`(设计概览)+ 按需 `references/`。

命名 / 结构 / 硬规范 / 维护流程见根 [AGENTS.md](../AGENTS.md);写作细则见 `od-dev-writing-skills` skill。

## skill 索引

| skill | 用途 |
|---|---|
| `od-dev-pr-review` | 审查/验证一个 open PR 是否可合并(确认问题 → 代码审查 → 离线检查 → 实机验证;审查结论和实机验证是两个独立状态,记录带实机验证清单);也管无人值守批量巡检 open PR、续测某个 PR、查看审查记录 |
| `od-dev-pr-finishing` | 把已开的 PR 推到完善可合并(checks / CodeRabbit review / 清 unresolved thread / 跨仓 PR 协同) |
| `od-dev-screen-onboarding` | 游戏画面建档(screen_info area / 模板);调试撞陌生画面先建档再改;坐标获取与模板精准定位(§4.5) |
| `od-dev-write-application` | 新建 / 修改 / 调试 Application(把 Operation 组合成可运行 app) |
| `od-dev-write-backend` | 开发 / 修改 MCP backend(tool 能力边界判定 / 设计原则 / 实现规范 / 画面额外识别器) |
| `od-dev-release-ci` | 发布管线与 CI(构建→签名→发布→分发 / 测试仓联动三层 fallback;以系列里领先的实现为基准提炼,各项目按它补齐差异) |
| `od-dev-write-operation` | 新建 / 修改 / 调试单个 Operation |
| `od-dev-writing-agent-instructions` | 编写 AGENTS.md / CLAUDE.md 类 always-on 入口文件(分层 / 取舍 / 反模式) |
| `od-dev-writing-skills` | 创建 / 修改 skill 的写作规范(七节主流程 + 文末完工检查表;本仓方法论基石) |
| `od-dev-run-iteration` | 开始 / 继续 / 恢复一次完整迭代(架构级改动、新功能这类要立项走全套流程的;迭代内进度用它记) |
| `od-dev-agent-autonomous-mode` | 自主推进模式的开启、运行与停止(挂机下多需求线并行、不逐项确认) |
| `od-mihoyo-launcher` | 通过米哈游启动器操作游戏客户端(更新游戏、定位游戏、查版本、脚本驱动启动器界面) |

## 部分安装说明

skill 间有互引(单一源设计,刻意不复制内容):开发三件套(screen-onboarding / write-application / write-operation)+ 完整迭代入口(od-dev-run-iteration,迭代内进度用它)存在**文件级**互引(如 framework-pitfalls 只在 write-operation),**建议整套装**;writing-agent-instructions 相对独立,可单装;writing-skills 只在写游戏玩家 skill 时用到画面建档 skill 的画面文档格式(`references/player-skill.md` 引 `od-dev-screen-onboarding` §4.5),要写玩家 skill 的建议随套装;PR 对(pr-review / pr-finishing)互相路由,**成对装**(pr-review 软引 screen-onboarding);两个基础设施域 skill(write-backend / release-ci)相对独立,可单装(分别软引开发链 / PR 对)。
