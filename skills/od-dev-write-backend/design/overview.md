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
2. ✅ 实现指导指南(必做清单 6 步 + 信息分层 / instructions / docstring / Field / 返回形状 / annotations / 测试;原「描述规范」章更名并账入任务清单,入口判定被否不收)
3. ✅ 常用基础工具(工具面清单 / tool 与 operation 分工 / 画面识别;分工说明:MCP 不做引导通道必须配套 skill;recognizer 最佳实践入 references/analyze_screen.md,确立每工具一文档模式)
4. ✅ 日志(信道划分进程即身份 / server 三层配置骨架 / 排查消费路径)
5. 收尾阶段:候选已清(引导通道裁掉由分工说明替代,部署接入不入正文,能力判定被否);待 description 校准 → GREEN 实测 → 终审

可复用素材:SR 仓 `docs/develop/sr_od/backend/` 两篇(design-principles.md / mcp-implementation.md,与已删旧 references 同构)——重建各模块时以讨论定稿为准收编,不整块照搬。

## 状态

draft(架构模块已写,其余模块待讨论;未实测,完成全部模块后按 writing-skills 流程走 GREEN 实测与终审)
