# analyze_screen 最佳实践

> `analyze_screen` 画面**精准命中**后,按 `screen_name` 自动跑该画面声明的**额外识别器(recognizer)**,把结构化领域事实塞进返回 `extras` 字段。本文是该工具的扩展最佳实践:什么时候加识别器、怎么写、硬约束。
> 契约类定义与现状 spec(公共包基类 / 扫描器 / 方法表)归项目仓 backend doc 的 `screen-recognizers.md` 与 `architecture.md`(项目仓 `docs/develop/<game>/backend/`,`<game>` 是该项目的源码主包目录名),本文不重复。

## 1. save_image:给视觉大模型读图

`analyze_screen(save_image=True)`(仅实时模式)把已截的**同一帧**落盘并回传 `screenshot_path`——视觉大模型按路径读图,用途:

- **覆盖建档盲区**:识别结果是「部分识别」非画面全貌,识别不到的布局细节靠看图补(看图发现的语义建档确认后才可信);
- **复核识别结果**:对命中存疑 / 排障时,拿同一帧给视觉模型 double-check。

识别与读图用同一帧,省一次截图且画面不漂移。默认 `false` 不落盘,opt-in。

## 2. 什么时候加识别器

- 画面有「**该画面特有的结构化事实**」要给 agent(如某玩法备战席的金币 / 阶段 / 阵营)→ 加识别器;别让 agent 每次截图后自己 OCR 反推领域语义(server 给领域事实,agent 做决策)。
- **只读信息才进 recognizer**:需要 click 才能拿到的信息(如要点词缀弹 tooltip)不在 recognizer 产——那走 operation 流程或预采数据表。识别器只读,不 click、不写任何状态。

## 3. 契约与三步接入

识别器是一个 `ScreenRecognizer` 子类,三件套:类属性 `screen_name`(中文画面名,与建档一致)+ `extras_doc`(字段名 → 一行语义)+ `recognize(ctx, image, screen_info) -> dict | None`。接入三步:

1. **建文件**:项目 operations / application 承载包下任意位置(推荐 `<app>/recognizers/<xxx>_recognizer.py`)——扫描器自动发现,无需改注册表。
2. **写子类**:鼓励内部用领域模型(dataclass)组装再 `asdict()` 转 dict,`extras_doc` 键集与模型字段一致;`image` 是 analyze 已截的 RGB 帧,**复用别重截**。
3. **验证**:首次精准命中自动触发扫描;测试放测试仓按镜像路径建。

`extras_doc` **必声明**——它是字段说明的单一源,与 `extras` 平级随响应返回,调用方拿到数据同时拿到语义(取值格式 / 读不到时的值 / 可靠性注意);加改字段同步键集。

## 4. 硬约束(作者必读)

### 4.1 并发纯读(最易踩)

`analyze_screen` 是观察类 tool,不查运行槽——**可与运行中的 operation 并发调用**。故 `recognize` 必须纯读、可重入:

- **不写 `self.`**:recognizer 实例被并发调用共享,不得改实例状态;
- **不复用带业务语义进程级可变状态的 reader**:如某玩法 reader 成功时写模块全局 last-known-good 兜底值,并发 analyze 会与 operation 竞争污染它——要同类数据就**自写纯解析**(只 OCR + 正则,不缓存不复用);
- 透明缓存(如 OCR 服务的内部缓存,并发异常已被内部兜住)可放心复用;
- 参考写法:本项目已有同类识别器时,照最近的纯读识别器抄(通常在对应玩法的 `recognizers/` 目录下);从零写第一个时按上面三条硬约束实现。

### 4.2 OCR 缓存复用(省冗余 OCR)

`analyze` 已建一份全图 OCR 缓存。recognizer 默认 `crop_first=False` 且读无色域约束的 area → 命中同一缓存零成本;自带 crop+resize(新数组对象)或带色域的 reader 会触发独立 OCR——结果正确但非零成本,按需选择。

### 4.3 错误隔离 + JSON 可序列化

- `recognize` 抛异常 → 框架兜成 `extras=None`,**不中断 analyze**(OCR + 画面匹配照常返回);内部不必层层 try;
- 但返回 dict **必须 JSON 可序列化**(框架会校验:`datetime` / numpy 标量 / 自定义对象会被拦 → extras 整体丢失),序列化前自查类型。

### 4.4 不稳定字段不硬塞

某字段识别不可靠时返 `None`(标量)或空 `list`(集合),**不编造假信号**;能稳定产出哪些就产哪些,其余等识别成熟再加(如:阵容身份识别未验证时,阵容字段不产,只产已验证的经济类字段)。

### 4.5 精简

`extras` 直接计入 tool 响应,吃 MCP 客户端的上下文 / token 预算——只返决策需要的语义字段,别倒整张原始 OCR / 坐标表。

## 5. 扫描与缓存

- 扫描根 = 项目 operations + application 承载包;三重过滤(`__module__` 守卫 / 显式排除基类 / `*Base` 兜底);惰性触发(首次精准命中扫一次,之后进程级缓存),`refresh=True` 强制重扫(测试 / 热加);
- 与 op 扫描的唯一差异:识别器扫描期**无参实例化** → `__init__` 必须零参数、零副作用。
