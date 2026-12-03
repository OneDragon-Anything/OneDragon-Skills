# od-dev-write-backend · 设计概览(what + why)

## 为什么做

各项目的 backend(对外能力层)同构,「架构怎么搭」和「加一个能力的完整任务流」需要有单一源。把「怎么搭」推给各项目自己的文档、模块按文档主题组织,读者只能找到零散说明,凑不出「从零搭 backend」和「加一个能力」这两条动线——本 skill 把这两条动线收进 skill,HTTP 端点与 MCP 工具一并覆盖。

## 定位与边界

- **管**:backend 对外能力层的**方法论与任务流**——架构与 Context 派生 / tool 该不该做 / tool 写法 / 加一个能力的完整落地流程 / 运维(重启生效 / 无状态模式)。
- **不管**:各项目 backend **现状 spec**(工具表 / 端口 / 方法清单)——归项目仓 `docs/develop/<game>/backend/`;写玩法 op 与其 MCP 可运行单元契约(→ `od-dev-write-operation`)。

## 构成

- SKILL.md 四部分:
  1. 架构与派生(三层形状 / 派生五要素 / entry 装配;运行形态:player / dev 启动参数分受众 + 无状态传输默认);
  2. 实现指南(§2.0 新增 / 修改一个工具的必做清单 6 步 + 信息分层 / server instructions / docstring / Field / 返回形状 / annotations / 测试);
  3. 工具集实践推荐(按能力域列推荐做法;MCP 工具必须配套 skill 的分工);
  4. 日志(信道划分、进程即身份 / server 三层日志配置骨架 / 排查时的日志消费路径)。
- references/analyze_screen.md(给 analyze_screen 工具加画面识别器扩展的写法,每个工具一份文档)、references/run_operation.md。

## 动机

- **偏离业界惯例之处及原因**:backend 的架构方法论放公共 skill,不放各项目文档——推给项目文档时,读者只能按文档主题找到零散说明,凑不出「从零搭 backend」和「加一个能力」两条动线。
- **实测教训**:实用测试做的真实任务是「退役一个 MCP 工具」,暴露的缺口修进了 §2.0 的删除 / 退役映射。
- **刻意不采纳的备选**:
  - server 下发 prompts / usage-guide 这类使用引导模板——使用引导归配套 skill(分工见 SKILL.md §3);
  - 部署接入配置写进本 skill——不入正文,归项目仓的 backend 文档;
  - 名字沿用只提 MCP 的叫法——对齐 write-operation / write-application 的 write- 系命名,且范围含 HTTP 端点,叫 mcp 会窄。

## 落点
公共仓 `OneDragon-Skills/skills/od-dev-write-backend/`;方法论单一源 = 本 skill,各项目 backend 的现状 spec、接入配置、开机自启归项目仓的 backend 文档。消费方式见仓 `docs/setup/ai_coding.md`。

## 状态

validated(实用测试通过:干净子 agent 按本 skill 完成真实任务「退役一个 MCP 工具」,测试全绿、重启验证通过;场景见 evals/TESTS.md)。
