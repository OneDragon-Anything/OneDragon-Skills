# run_operation 最佳实践(运行族:探查 → 触发 → 跟踪)

> `run_operation` 是 operation 的通用运行入口,与 `run_one_dragon` / `run_standalone_app` 共享同一运行槽与状态机;配套探查族(`list_operations` / `describe_operation`)与运行态族(`get_run_status` / `stop_run`)组成完整使用语境。本文讲这族工具的工作流与机制;op 本身怎么写(节点图 / round 结果)归 `od-dev-write-operation`,本文不重复。

## 1. 工作流:探查 → 核对 → 触发 → 跟踪

跑一个 op 的标准顺序:

1. **`list_operations(query=域词)`**:按子串过滤找候选(不传 query 是全量,很长);`op_id` 格式 `<module>.<ClassName>`;
2. **`describe_operation(op_id)`**:核对参数 schema(每个参数标 `json_serializable` 直传 / `coercible` 传 dict 自动规整)与整体 `debuggable`(必填参数都可传才算;False 的 op 经 MCP 跑不了,只能代码内编排);
3. **`run_operation(op_id, args, block=False)`**:默认不阻塞——受理即返 `RunStartOut`(带 `started_at`,可作日志 tail 锚点);
4. **`get_run_status` 轮询**:运行中返回当前 op / 节点 / 画面 / 重试;终态返回结果与失败定位(`failed_node`);
5. 需要中断才 `stop_run`(见 §4 信号语义)。

`block=True` 只适合秒级短 op;分钟级运行一律 `block=False` + 轮询,agent 等待期间保持交互能力。

## 2. op_id 解析与参数规整

- **完整 op_id 随时可调**(实时解析,不经缓存);**类名短名**(如 `MoveDirectly`)命中多个同名类时报错并列出候选(防误运行),且短名依赖进程内扫描缓存——**server 重启后短名才可命中**,新写的 op 尤其如此;
- **args 是 JSON dict**,按构造参数名传;可传性由 describe 的标记决定:
  - JSON 标量 / list / dict 直传(`json_serializable=True`);
  - `@dataclass` + `from_dict` 参数及其 `Optional` / `list` / `dict` 容器传对应 JSON 结构(`coercible=True`,实例化前自动 `from_dict` 规整);
  - `tuple` / `set` 参数传 list 自动转换;
  - **其余自定义类(含容器 / Optional 形态)拒绝**——校验报错会说明,这种 op 属编排件,不该经 MCP 单跑,提示走 application;
- 校验(`validate_args`)在提交运行槽**之前**干跑,拒绝不占跑道。

## 3. 单跑道与拒绝恢复

所有运行(一条龙 / 独立应用 / 单 op / 开游戏)共享同一运行槽。已有运行时新触发被拒(`RunStartRefusedError`,文案区分「本进程占用」与「跨进程窗口占用」)。恢复路径二选一:等当前运行终态(轮询 `get_run_status`),或 `stop_run` 后重试。

## 4. stop 信号语义(运行族的共性,易误读)

`stop_run` / `close_game` 这类信号型工具,返回只表「**信号已发**」非「已结束」——过渡期 `get_run_status` 仍显示 running,以其**离开 running** 为准;`stopped=False` 是无运行的幂等结果,非错误。op 停止是协作式:当前节点完成后退出,不是强杀。

## 5. 读状态别走 op

读游戏状态用观察类工具(`analyze_screen` + 识别器,或专用查询工具),一次调用直接返回结构化数据。别为拿数据造「读数 op」——op 占单跑道、要 block 等完,`data` 字段是节点编排的内部传值通道,不是读数接口。
