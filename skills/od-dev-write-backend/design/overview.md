# od-dev-write-backend · 设计概览(what + why)

## 为什么做

替代已删除的 `od-dev-mcp-backend`(同仓旧 skill):旧版把「架构怎么搭」整块推给项目仓 doc,且模块按文档主题组织,缺「从零搭 backend」与「加一个能力的任务流」视角。重建时与用户逐模块讨论定稿,scope 明确纳入 HTTP 对称侧。

## 定位与边界

- **管**:backend 对外能力层的**方法论与任务流**——架构与 Context 派生 / tool 该不该做 / tool 写法 / 加一个能力的完整落地流程 / 运维(重启生效 / 无状态模式)。
- **不管**:各项目 backend **现状 spec**(工具表 / 端口 / 方法清单)——归项目仓 `docs/develop/<game>/backend/`;写玩法 op 与其 MCP 可运行单元契约(→ `od-dev-write-operation`);用工具排查运行 bug(→ `od-dev-debug-automation`)。

## 与旧 skill 的差异

- 名字:`od-dev-mcp-backend` → `od-dev-write-backend`,对齐 write-operation / write-application 的 write- 系命名;scope 含 HTTP,名字里的 mcp 会窄。
- 新增架构与派生章节(三层形状 / 派生五要素 / entry 装配)——旧版推给项目仓的「怎么搭」方法论收编进 skill;现状 spec 仍在项目仓。

## 模块规划(逐模块讨论填写,当前完成度;顺序后续可调)

1. ✅ 架构与派生(含 1.4 运行形态:player/dev 启动参数分受众 + 无状态传输默认)
2. ✅ 实现指南(§2.0 必做清单 6 步 + 信息分层 / instructions / docstring / Field / 返回形状 / annotations / 测试)
3. ✅ 工具集实践推荐(四能力域清单;MCP 必须配套 skill 的分工;recognizer 最佳实践入 references/analyze_screen.md,确立每工具一文档模式)
4. ✅ 日志(信道划分进程即身份 / server 三层配置骨架 / 排查消费路径)
5. 收尾阶段:候选已清(引导通道裁掉由分工说明替代,部署接入不入正文,能力判定被否);待 description 校准 → GREEN 实测 → 终审

素材归宿:SR 仓原 design-principles.md / mcp-implementation.md / mcp.md 三篇已删除(2026-11-17,SR 仓 3eb73bec4),方法论单一源 = 本 skill;mcp.md 独有的接入配置 / 开机自启折进 SR 仓 entry.md。

## 状态

validated(GREEN 2026-11-17:干净子 agent 按本 skill 完成真实任务「退役 capture_game_screen 工具」,279 测试全绿、双仓提交、重启验证通过;实测反馈已修入 §2.0 删除/退役映射。终审 2026-11-16 通过(4 必修 9 建议修全落地))
