---
name: od-dev-write-backend
description: 当要在一条龙(OneDragon)框架上开发或修改项目 backend 的对外能力层时用——新增/修改/删除 MCP tool、HTTP /game/* 端点、backend 收敛层方法、*Out 返回 schema、MCP prompts/guides,从零搭建 backend 架构(Context 派生/运行槽/entry 装配),调整 server 行为(运行模式/传输/无状态模式),以及改完后的测试与重启验证。英文:develop OneDragon project backend, add/modify MCP tool or HTTP endpoint, backend context derivation, server transport/mode changes。不触发:写游戏玩法 op(od-dev-write-operation,含 op 作为 MCP 可运行单元的写法契约)、用 MCP 工具排查运行 bug(od-dev-debug-automation)、画面建档(od-dev-screen-onboarding)。
---

# 开发 OneDragon 项目 backend(MCP/HTTP 对外能力层)

backend 是项目 Context 之上的**传输无关收敛层** + MCP / HTTP 两个适配器并行对外。本 skill 管「怎么搭、怎么设计、怎么实现、怎么验证」;各项目 backend 的**现状 spec**(具体工具表 / 端口 / 方法清单)归项目仓 `docs/develop/<game>/backend/`(SR 为 `docs/develop/sr_od/backend/`,下文引用项目仓文档均以此为实例)。

## 1. 架构与派生

### 1.1 三层形状

backend 从里到外三层,职责判据各一句话:

| 层 | 是什么 | 职责判据 |
|---|---|---|
| Layer 0 项目 Context | 运行层:截图 / OCR / 视觉模型 / 游戏控制器 / 应用执行引擎,服务懒加载(如 `SrContext(OneDragonContext)`) | backend **只消费不改**——要新运行时能力,先改 Context,再在 backend 方法里用 |
| backend 收敛层 | 持有一个 Context 实例,收敛对外能力的业务面:生命周期 / 就绪校验 / 感知与操作方法 / 运行槽(如 `SrBackendContext`) | **传输无关**:不 import MCP / HTTP 的任何东西;两个适配器的消费者都用的能力放这层 |
| 适配器层 | MCP(`mcp/app.py` 的 `create_mcp_server` + 各 `*_tools.py`)与 HTTP(`http/routes.py`)并行,闭包注入同一个 backend 实例 | 只做协议适配与序列化,不写业务逻辑;只有 MCP 客户端用的能力才放 MCP 适配器 |

进程模型:server 是独立 headless 进程(`entry/server.py`),自己构造 Context;GUI 是另一个独立入口。同一 backend 进程内靠运行槽互斥(见 1.2 第 5 要素);跨进程(GUI 与 server)无强互斥,但有窗口占用检测——运行受理被拒时文案会区分「本进程占用」与「跨进程窗口占用」。

### 1.2 派生五要素(从零搭收敛层)

新建一个项目的 backend 收敛层,类按五要素派生(SR 锚点:`src/sr_od/backend/backend_context.py` 的 `SrBackendContext` 与 `RunSlot`):

1. **构造注入 ctx**:`def __init__(self, ctx: XContext)`——由入口构造 Context 并注入,backend 不自己建 Context(测试可注入假 ctx 零副作用)。
2. **异步生命周期**:`async def start()` / `async def shutdown()`——内部用 `asyncio.to_thread` 包 Context 的同步初始化与清理(Context 初始化重,直接 await 会阻塞事件循环拖死服务);无论正常退出还是异常,finally 里都要 shutdown 释放资源。
3. **就绪门卫**:每个对外方法进入业务前先调 `_ensure_ready()`——查 `ctx.ready_for_application`,未就绪抛 `BackendNotReadyError`(适配器层把它转成 MCP tool error / HTTP 错误响应,见 §4)。
4. **ctx 不外暴露**:`ctx` property 仅同进程内部使用,适配器拿不到原始 Context——防业务逻辑漏进适配器层。
5. **运行槽单跑道**:所有「运行」类操作(一条龙 / 独立应用 / 单 op / 开游戏)走同一个运行槽——槽做两件事:**单跑道互斥**(future 未完成检查与提交在同一把锁内原子完成)与**终态固化**(顶层 try/finally,任何路径都固化终态,不卡 running);执行按 app 路径(委托框架 `run_application` 共享入口)与 op 路径(槽自管 `start_running → op.execute() → finish_running`)分派。

### 1.3 entry 装配四步

入口文件(`entry/server.py` 模式)按序四步:

1. **先做日志分流**——⚠️ 必须在 Context 构造之前:Context 构造期间就会打框架日志,分流晚了会混入其他进程身份的共享日志文件(SR 锚点:`server.py` 的 `_configure_server_logging`)。
2. `XContext()` 构造运行层。
3. `XBackendContext(ctx)` 后 `await backend.start()`(走 1.2 第 2 要素的线程池初始化)。
4. 装配 app:同一个 FastMCP 实例上注册 MCP tool(`create_mcp_server`)+ 挂 HTTP 路由(`register_http_routes`)→ `streamable_http_app()` 产出 Starlette app → uvicorn 起 HTTP 服务(MCP 与 HTTP 同进程同 app 共存);finally 里 `await backend.shutdown()`。

架构现状细节(方法表 / 模块布局 / 画面识别器机制)读项目仓 `architecture.md`;启动方式 / 端口 / 开机自启读 `entry.md`。

### 1.4 运行形态:受众分模式 + 无状态传输

MCP server 的受众定位分**两类**,靠**启动参数**区分,不做配置文件或代码级开关:

- **player(默认)**:游戏玩家——玩家面工具 + skill 让 agent 替自己完成**全部游戏内容**;
- **dev**:项目维护者——在玩家面之上额外暴露维护类工具(画面建档写操作 / op 节点流转图 / 录屏取证)。

约定三条:

1. **工具面划分判据是「维护自动化产品」vs「完成游戏内容」**,不是读写性质——游戏内容操作载体(如 `run_operation`)、配置读写都在玩家面。新增工具**默认进玩家面**(玩家面缺工具 = 玩家任务办不成);维护类必须显式登记进开发专属名单(如 SR 的 `mcp/modes.py` `DEV_ONLY_TOOLS`,单一源),并用契约测试锁「dev 工具集 − player 工具集 == 名单」防漂移。
2. **模式是进程级状态**,切换 = 重启 server;模式差异不进 server instructions(全局单份,两套会膨胀)。
3. **无状态传输**(`FastMCP(..., stateless_http=True)`)是默认形态:server 不发 session id,重启对客户端零感知(旧会话凭证作废的问题从根上消失,客户端零恢复操作)。前提是工具全「一问一答」、无 server 主动推送需求——需要主动推送(sampling / 资源订阅变更)时才回到有状态会话,并在项目仓 doc 记录原因。
