# od-dev-write-backend · 设计概览(what + why)

## 为什么做

替代已删除的 `od-dev-mcp-backend`(同仓旧 skill):旧版把「架构怎么搭」整块推给项目仓 doc,且模块按文档主题组织,缺「从零搭 backend」与「加一个能力的任务流」视角。重建时与用户逐模块讨论定稿,scope 明确纳入 HTTP 对称侧。

## 定位与边界

- **管**:backend 对外能力层的**方法论与任务流**——架构与 Context 派生 / tool 该不该做 / tool 写法 / 加一个能力的完整落地流程 / 运维(重启生效 / 无状态模式)。
- **不管**:各项目 backend **现状 spec**(工具表 / 端口 / 方法清单)——归项目仓 `docs/develop/<game>/backend/`;写玩法 op 与其 MCP 可运行单元契约(→ `od-dev-write-operation`);用工具排查运行 bug(→ `od-dev-debug-automation`)。

## 与旧 skill 的差异

- 名字:`od-dev-mcp-backend` → `od-dev-write-backend`,对齐 write-operation / write-application 的 write- 系命名;scope 含 HTTP,名字里的 mcp 会窄。
- 新增架构与派生章节(三层形状 / 派生五要素 / entry 装配)——旧版推给项目仓的「怎么搭」方法论收编进 skill;现状 spec 仍在项目仓。

## 模块规划(逐模块讨论填写,当前完成度)

1. ✅ 架构与派生
2. 能力设计(该不该做 tool 的判定流;正本=旧版已验证的能力边界两问 + P 原则,重建时按需收编)
3. tool 写法(annotations / Field / 返回形状 / docstring)
4. 落地流程(backend 方法 → schema → MCP → HTTP → 测试 → 重启的任务流)
5. 运维(重启生效 / 无状态模式 / 日志信道)

模块 2-5 的旧版可复用素材:已删除的 od-dev-mcp-backend 的 references(design-principles / implementation)与 SR 仓 `docs/develop/sr_od/backend/` 两篇文档(design-principles.md / mcp-implementation.md,内容同构)——重建各模块时以讨论定稿为准收编,不整块照搬。

## 状态

draft(架构模块已写,其余模块待讨论;未实测,完成全部模块后按 writing-skills 流程走 GREEN 实测与终审)
