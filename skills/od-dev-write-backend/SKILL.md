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

## 2. 实现指导指南

### 新增 / 修改一个工具的必做清单

> 没做完这 6 步不算改完;每步判据一句话,细则见后文对应节。

1. ☐ **backend 收敛层方法**:能力落 backend(落层判据见 §1.1);方法先 `_ensure_ready`,返回传输无关 dataclass。
2. ☐ **`*Out` 输出模型**:字段语义写在 `Field(description)`(§2.5),`from_backend(**asdict)` 一步转换。
3. ☐ **写 MCP tool**:对照四规范——docstring 三要素(§2.3)/ 参数 Field 选参(§2.4)/ 返回形状单一与异常通道(§2.5)/ annotations 双标(§2.6)。
4. ☐ **HTTP 对称评估**:两个适配器的消费者都用 → 补 `/game/*` 端点(同 backend 方法,HTTP 侧 asdict 序列化);只有 MCP 用 → 跳过本步。
5. ☐ **测试**:测试仓(`sr-od-test/test/sr_od/backend/`)对齐断言(mock backend 工厂模式,§2.7);返回结构变更必同步。
6. ☐ **重启 server 验证**:改任何 Python 代码必须重启才生效(server 进程缓存模块与实例);重启后用清单类工具确认注册,实调一次核对返回。

### 2.1 信息分层:每条信息唯一的家

写任何描述前先定位信息住哪层——同一条信息只留一处,出现复述就是放错层:

| 信息 | 唯一的家 |
|---|---|
| 跨工具全局口径(通用分辨率 / 坐标系 / 矩形格式 / 通用安全约束) | server instructions(§2.2) |
| 工具作用与信任姿态(选对 / 用对 / 解读对的依据) | tool docstring(§2.3) |
| 参数行为(是什么 / 取值约束 / 单位 / 默认) | 参数的 `Field description`(§2.4) |
| 返回字段语义 | outputSchema 各字段 description(§2.5) |
| 本次调用产生的有效数据 | 返回体(纯数据,不带说明性内容) |
| 机制行为(失败走 error / 结构化输出) | 不写——模型已知 |

### 2.2 server instructions(注入 system prompt)

`FastMCP(name, instructions=...)` 握手时返回;客户端**通常**注入 system prompt,但这是协议 Optional/MAY、非强制——所以它是最贴近常驻的层,却不能当唯一防线。

- **写什么**:跨工具全局口径。典型:游戏截图的分辨率与坐标系统一(如 1920×1080)、矩形区域格式(如 `(x1, y1, x2, y2)`)、通用安全边界。SR 实例:`prompts.py` 的 `render_instructions()`。
- **不写什么**:单工具语义(归 docstring)、参数行为(归 Field)、运行模式差异(进程级全局单份,写两套会膨胀)。
- 判据一句话:**所有工具都适用的口径 → instructions;单工具适用 → 工具级描述**。工具级语义必须自带定义(docstring 首句内联),不依赖 instructions 被注入。

### 2.3 工具 docstring:写什么

docstring 是智能体在众多工具里**选对工具**的依据——只放帮它选对、用对、解读对的哲学。三要素:

1. **一句话能做什么 + 首句标类别并带内联定义**:「观察类(只读,不改任何状态)」/「操作类(会控制游戏)」/「操作类(会改配置文件)」;
2. **关键约束与隐式上下文**:智能体猜不到的显式化——坐标空间、需窗口就绪、单跑道互斥、操作后需 sleep 等动画、与其他工具的分工;
3. **返回值语义**:原子返回(`-> str`)一行说明返回的是什么;多字段返回的字段语义住 outputSchema(§2.5),docstring 不抄返回结构。

信号:docstring 里出现流程教学、参数行为复述、返回结构重抄、机制细节括号——都是放错层。**相似工具互指**:描述里写明何时用另一个(如 `click_game` 与 `key_tap` 互指),帮 agent 消歧。

### 2.4 参数描述:Field 写什么

FastMCP 把函数签名转 inputSchema,但**不解析 docstring 的 `Args:` 段**——参数说明只能 `Annotated[type, Field(description=...)]`。

- **必须加**:智能体不靠参数名 + 类型就懂不了的——布尔开关的隐式语义(`block` / `save_image` / `pc_alt`)、单位与默认特殊的(`press_time` 秒,click 默认 0.1)、定位符格式(`op_id` 的 `<module>.<ClassName>`)、结构化入参约束(`args` 的 JSON 可序列化形态);
- **不必加**:无歧义标量、纯坐标(docstring 或 instructions 已说全局坐标系);
- 分工不重复:Field 写「参数是什么 / 取值约束」,docstring 写「整体能做什么」——同一条信息只留一处(§2.1)。

### 2.5 返回结构:怎么写

**形状单一**:一个工具一套返回形状,三规则:

1. **多字段返回** → MCP 层 pydantic `*Out` 模型,`Field(description)` 写在字段上 + `from_backend()` 以 `**asdict` 一步转换(框架层保持纯 dataclass,MCP 契约解耦;样板:`schemas.py` 的 `AnalyzeScreenOut` 族);
2. **原子返回**(纯路径 / 纯确认文案)→ 直给 `-> str`,docstring 一行说明返回值语义;
3. **两个禁令**:禁 `-> dict`(裸 dict 无 outputSchema,字段描述无处安放);禁失败兜底 union(`Out | dict` 使 outputSchema 变包裹形态,模型读到两种形状——失败一律走异常通道)。

FastMCP 按返回类型注解自动生成 outputSchema,五条实测路径(mcp 1.28.1)——决定上面规则怎么落:

| 返回注解 | Field description |
|---|---|
| 顶层 dataclass | **丢失**(sdk 剥元数据) |
| 嵌套 dataclass | 保留 |
| BaseModel(顶层与嵌套) | **全保留** → 所以用 `*Out` 模型 |
| `-> dict` | 无 outputSchema → 禁 |
| `-> str` / `-> bool` | 包裹单字段 schema,text 通道裸值 → 原子语义一句放 docstring |

**失败走异常通道**(返回体纯度三分法):一次返回只属三种形态之一——①纯结果(只含有效数据,机制字段不混入);②业务多态(调用方能据此继续行动的正常分支,如「验证等待中」「多候选」,用判别字段表达);③异常(只能到此为止的失败,走异常 → MCP tool error / HTTP 错误响应,原因文本带下一步提示)。分界:拿到**还能继续做事**的是结果,**只能到此为止**的是异常。⚠️ 停机守卫类 `BaseException` 子类不能裸透传(框架泛型兜底只接 Exception,穿透即连接断)——工具层捕获后 `raise RuntimeError(文案) from e`。

**业务形状 union**(`RunStartOut | RunFinishOut` 这类)是唯一许可的 union:分支由参数或匹配结果键控(如 block 参数),两分支都是正常结果——与失败兜底 union 的分界就在「分支键是正常多态还是失败」。新工具优先拆双工具或参数归一,勿盲目仿写。

### 2.6 annotations:机器可读副作用标注

**双标原则**(缺一不可):docstring 首句文字标注(给人和模型读)+ `mcp.tool(annotations=ToolAnnotations(...))`(给客户端按副作用筛选 / 自动确认)。分类:

| 类别 | 标法 | 例 |
|---|---|---|
| 纯观察 | `readOnlyHint=True` | 查询 / 截图 / 分析类 |
| 操作(改状态非破坏) | 都不标(默认非 read_only) | 点击 / 运行 / 改配置 |
| 不可逆 / 破坏性 | `destructiveHint=True` | 删 area / 关游戏 |

⚠️ **字段名 camelCase**(`readOnlyHint` / `destructiveHint`,与 JSON wire 一致)——snake_case 会被 pydantic 当 extra 静默忽略、标注失效。`openWorldHint` / `idempotentHint` 判据:只在「客户端会因此改变确认 / 缓存策略」时才标,本项目工具操作本地游戏运行时,默认不标。

### 2.7 测试:mock backend 工厂 + 序列化层冒烟

工具层测试**不连真游戏**——`make_*(backend)` 工厂 + `MagicMock` backend 注入,直接调用 tool 函数断言委托与返回(SR 锚点:`sr-od-test/test/sr_od/backend/test_mcp_app.py` 的 `_mock_backend` / `make_get_run_status` 直调模式)。三个要点:

- **序列化层冒烟**:带 outputSchema 的工具,测试要做「调用 fn → jsonschema 校验返回」——函数层断言绕过 FastMCP 序列化层,注解与实际返回不符会在真客户端炸(H1 教训,已有对应测试锁全部带 schema 工具);
- **契约测试锁工具面**:dev 工具集 − player 工具集 == `DEV_ONLY_TOOLS` 名单(§1.4),防名单漂移;
- **返回结构变更必同步**:改返回字段先 grep 消费点与测试断言值,测试红先判断是代码错还是期望过时,禁无脑改期望值。

## 3. 常用基础工具

**分工前提:MCP 不是独立使用的系统**——server 只提供原子能力,**不做引导通道**(不设 prompts / usage-guide 之类的模板下发;旧设计已裁)。工具怎么组合、什么场景用哪些,由**配套 skill** 承载:每个玩法 / 任务域一份 skill,内部引用 MCP 工具组成操作流。新增工具时同步评估:它的使用引导归哪个 skill——没有就建 skill,别往 server 塞引导内容。

### 3.1 基础工具面:一个 backend 应默认提供

OneDragon 系 backend 的通用骨架工具面(系列共享的工具名按地基级接口名保留;SR 实例:`mcp/app.py` 内联注册 + 各 `*_tools.py` 分组注册):

| 域 | 工具 | 一句话作用 |
|---|---|---|
| 游戏感知 | `check_game_window` | 窗口状态(在跑吗 / 是否激活 / 缩放) |
| | `capture_game_screen` | 截图落盘回路径(喂视觉大模型用) |
| | `analyze_screen` | 截图 + OCR + 建档画面匹配 → agent 理解画面(见 3.3) |
| 游戏直接操作 | `open_game` / `close_game` | 开游戏(可选自动登录)/ 发关闭信号 |
| | `click_game` / `key_tap` / `drag` / `input_text` | 原子输入:点击 / 按键 / 拖拽 / 文本输入(1080p 坐标,无内置等待) |
| | `goto_screen` | 沿建档路由边自动导航到目标画面 |
| 运行管理 | `run_one_dragon` / `run_standalone_app` / `run_operation` | 三种运行触发(见 3.2) |
| | `list_applications` / `list_operations` / `describe_operation` / `describe_operation_flow`(dev) | 探查:能跑什么 / 参数 schema / 节点流转图 |
| | `get_run_status` / `stop_run` | 统一运行态查询与停止(单跑道) |
| screen_info 维护(dev 面) | `create_screen` / `upsert_screen_area` / `delete_screen_area` / `list_screen_names` / `get_screen_detail` | 画面建档的 CRUD 与查询 |
| 配置收敛 | `list_app_configs` / `describe_config` / `get_config` / `set_config` / `add_config_item` / `delete_config_item` / `update_config_item` | 按 `app_id` 路由的配置读写,写穿缓存 + 写入前校验 |
| | `update_game_config` | 框架级配置(语言 / 游戏路径) |
| 引导 | `list_mcp_usage_guides` / `get_mcp_usage_guide` | prompt 模板以普通 tool 暴露(不会主动消费 prompts 的客户端的 `--help` 入口) |

项目特化工具(游戏数据查询 / 账号接入等)不入通用骨架,按项目需求加,命名带资源前缀(如 SR 的 `character_lookup` / `relic_lookup` / `mys_*`)。

### 3.2 tool 与 operation 的分工:哪些经 operation 提供

判据一句话:**单步原子 → tool;有编排 / 有游戏业务逻辑 → operation**。

- **tool 只做原子感知与原子操作**:一次调用一件事(截一张图 / 点一下 / 查一个状态),无内部流程编排。编排逻辑写进 tool = 复制 op 层职责,且把「多步流程」焊死在 server 代码里,改流程要重启 server。
- **多步游戏内容流程(进副本 / 领奖励 / 打一场战斗)做成 operation**(`@operation_node` 节点图,经画面路由 / `round_by_*` 组织)——agent 经 `list_operations` / `describe_operation` 探查、`run_operation` 触发;写 op 的方法论归 `od-dev-write-operation`。
- **也别让 agent 手搓原子 tool 序列完成固定流程**:原子组合只用于**探索期**(agent 拿点击 / 截图自主探路、走查新画面);走通的固定流程**沉淀成 op**——手搓序列每一步都可能在画面流转后断掉,固化流程是代码,有重试 / 验证 / 失败定位。
- 运行触发的三种形态对应:一条龙全套(`run_one_dragon`)/ 独立应用(`run_standalone_app`)/ 单 op(`run_operation`)——后两者是「agent 自由组合 op」的入口。

### 3.3 画面识别:agent 理解画面的基础能力

`analyze_screen` 是 agent 理解画面游戏含义的**唯一入口**——agent 直接看截图只能看到像素,看不懂游戏语义;「这块区域是什么按钮 / 这个数字是什么资源」的语义只能由 server 经建档给出(§2 的领域事实原则)。

它给三层事实:

1. **建档命中**(可作操作依据):已建档 screen_info 的 area 实测结果——area 名携带建档时确认过的语义;
2. **OCR 坐标**:「哪里有什么字」的精确坐标;无建档背书时不推断业务含义;
3. **画面特化识别器 extras**:画面精准命中后,按画面名调注册的额外识别器,回传该画面特有的结构化领域事实(机制见项目仓 `architecture.md`;新增识别器见 `screen-recognizers.md`)。

能力边界与解读纪律**写进工具描述**(每次工具选择必然可见):识别是「部分识别」非画面全貌、散落 OCR 只给坐标不给结论、建档盲区靠读图补且建档确认后才可信。画面建档本身的方法论(怎么建 area / 模板 / id_mark)归 `od-dev-screen-onboarding`,本 skill 不重复。给画面加**额外识别器(recognizer)**时,读 `references/analyze_screen.md`(该工具的扩展最佳实践:接入三步 / 并发纯读等硬约束)——后续每个工具的最佳实践,均按「一个工具一个独立文档」放 `references/<工具名>.md`。

## 4. 日志

### 4.1 信道划分:进程即文件身份

日志按**写它的进程**分流,不按内容——GUI 与 server 常同时跑,混写同一文件会导致按天轮转时 rename 失败(文件被另一进程持有)且无法归因。三文件对照(SR 实例,全部在项目根 `.log/`):

| 文件 | 装什么 |
|---|---|
| `log.txt` | GUI 进程日志(含 GUI 里跑的 op),按天轮转 |
| `mcp_server.log` | MCP server 运行日志:框架日志 + **server 里跑的 op 日志**,按天轮转 |
| `stdout.log` | server 进程的 stdout/stderr 流:启动现场 / 崩溃 traceback / 绕过 logging 的直接打印,**不参与轮转**(每次启动重开) |

判据:新进程入口照此配专属日志文件,不给两进程留同路径。`stdout.log` 的写入方是**拉起 server 的启动方**(启动脚本 / daemon / GUI 服务页重定向子进程标准流),server 自己不知道这个文件——它有内容基本等于「启动早期出事了或崩了」。

### 4.2 server 三层日志配置(搭 backend 照抄)

入口在 Context 构造前按序做三层(SR 锚点:`entry/server.py` 的三个 `_configure_*` 函数,每层为什么的因果看该文件注释):

1. **框架 logger 分流**:框架 logger 切到 server 专属日志文件并**关 console handler**——不关则框架日志双写进 stdout 流,进程身份失真;
2. **root logger 抢先挂同文件 handler**:第三方库(如 MCP SDK)构造时会 `basicConfig` 给 root 挂裸 stderr handler,抢先占位后其 basicConfig 变 no-op,业务 logger 单一信道不漂移;
3. **uvicorn logger 族兜底路由**:上一层「root 已被占位则跳过」的分支下,显式给 uvicorn logger 族挂同文件 handler 并关传播。

⚠️ **编码坑**:stdout 被重定向到文件时 Windows 默认 locale(GBK)编码,中文变乱码——入口先 `reconfigure(encoding='utf-8')` 再干活。

### 4.3 排查时的日志消费路径

MCP 工具**不返回日志正文**——读日志是智能体自己的事(读运行时文件),工具只给锚点(`get_run_status` 返回 `started_at`,可作 tail 定位起点)。排查顺序:

1. **先确认这次运行从哪个入口触发**:`get_run_status` 的 `source` 字段(`mcp` / `http` / GUI)——同一个 op 两个入口都能跑,日志落各自进程文件;
2. **按问题选文件**:查 server 行为 / op 运行过程 → `mcp_server.log`;查启动失败 / 崩溃 → `stdout.log`;查 GUI 里跑的 → GUI 日志文件;
3. tail 时用 `started_at` 对齐当次现场(`stdout.log` 尾部可能来自历史启动,勿作当次判读)。

### 1.4 运行形态:受众分模式 + 无状态传输

MCP server 的受众定位分**两类**,靠**启动参数**区分,不做配置文件或代码级开关:

- **player(默认)**:游戏玩家——玩家面工具 + skill 让 agent 替自己完成**全部游戏内容**;
- **dev**:项目维护者——在玩家面之上额外暴露维护类工具(画面建档写操作 / op 节点流转图 / 录屏取证)。

约定三条:

1. **工具面划分判据是「维护自动化产品」vs「完成游戏内容」**,不是读写性质——游戏内容操作载体(如 `run_operation`)、配置读写都在玩家面。新增工具**默认进玩家面**(玩家面缺工具 = 玩家任务办不成);维护类必须显式登记进开发专属名单(如 SR 的 `mcp/modes.py` `DEV_ONLY_TOOLS`,单一源),并用契约测试锁「dev 工具集 − player 工具集 == 名单」防漂移。
2. **模式是进程级状态**,切换 = 重启 server;模式差异不进 server instructions(全局单份,两套会膨胀)。
3. **无状态传输**(`FastMCP(..., stateless_http=True)`)是默认形态:server 不发 session id,重启对客户端零感知(旧会话凭证作废的问题从根上消失,客户端零恢复操作)。前提是工具全「一问一答」、无 server 主动推送需求——需要主动推送(sampling / 资源订阅变更)时才回到有状态会话,并在项目仓 doc 记录原因。
