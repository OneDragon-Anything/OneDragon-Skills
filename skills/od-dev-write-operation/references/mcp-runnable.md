# Operation 的 MCP 可运行单元契约(机制篇)

> 写法约束(该怎么做)在 SKILL.md §5.0;本文讲**机制与现象**——探查链路怎么工作、每条约束违反后发生什么、验收操作细节。触发条件:describe 输出与预期不符 / run_operation 拒收参数 / 想了解某条契约的机制依据时读。
> 机制行为经 StarRailOneDragon backend 实测实证;各项目 backend 的实现细节以其 backend doc 为准(本文只写同构契约层与通用机制)。

## 目录

1. 探查链路:三个工具怎么协作
2. 扫描:哪些 op 进清单
3. 构造函数反射:签名即参数 schema
4. 参数类型分型与判定矩阵
5. docstring 使用说明的透传
6. 验收三连与缓存行为

## 1. 探查链路:三个工具怎么协作

agent 使用 op 的标准链路,三步各取所需(token 经济:清单紧凑、详情按需):

| 工具 | 给什么 | 何时用 |
|---|---|---|
| `list_operations(query)` | 定位符紧凑列表(类名短名;同名冲突的类给完整 op_id),不带参数 schema | 找 op:按域词过滤(类名前缀方法论保证可检索) |
| `describe_operation(op_id)` | 单体详情:op_id / 类名 / 模块 / **docstring(使用说明)** / params[](类型/必填/默认值/可传性) / debuggable | 决定怎么跑:读语义、看参数怎么传 |
| `run_operation(op_id, args)` | 解析 + 校验 + 提交运行槽;拒因结构化(缺参数/类型不符/不支持类型/并发占用) | 真跑 |

链路成立的前提 = op 写法满足探查契约(本文余下各节);违反不报错,只在某一步静默劣化。

## 2. 扫描:哪些 op 进清单

- **扫描根**:所在项目的 operations 包 + application 包(各项目 backend 定义;application 包是域分组,不要求域里有 app)。
- **三重过滤**,全部通过才进清单:
  1. `Operation` 子类,且**排除** `Application` 子类(app 编排体不是单元 op);
  2. `__module__` 守卫:类的定义模块 = 被扫描模块——**类定义必须写在被扫包的模块文件里**,`from ... import SomeOp` re-export 的不收;
  3. 类名兜底:`*Base` 结尾视为中间抽象基类,排除。
- **import 容错**:扫描要 import 整个模块,单个模块 import 期抛错**不中断全局扫描**,但该模块全部 op 从清单消失(记入返回的 failures 列表)——模块顶层零副作用零抛错是反射成立的前提。
- **`Application` 子类不进清单**的原因:app 是编排体(带配置/GUI/run-record 生命周期),运行入口是 `run_standalone_app`,不归 op 单元通道。

## 3. 构造函数反射:签名即参数 schema

describe / run 对参数的全部认知来自对 `__init__` 的**纯反射**(不实例化、无注册表、无额外声明):

- **`ctx` 按名剔除**:第一参数名字逐字是 `ctx` 才会被剔除出参数 schema。叫 `context` 等别名:反射把它当必填业务参数 → describe 显示一个传不了的 Context 类型参数,run 校验直接卡「缺少必填参数」——该 op MCP 侧不可用。这是协议字段名,不是风格偏好。
- **注解逐参数求值**:`from __future__ import annotations` 下注解是字符串,反射在**定义模块的命名空间**里逐参数求值还原;单个参数求值失败(如注解引用的类型只在 TYPE_CHECKING 导入)只该参数回退字符串注解,其余参数不受影响。回退的字符串注解按裸名白名单(str/int/float/bool/list/dict/tuple)判定可传性——白名单外的名字一律判「不支持的数据类型」,run 拒收。所以**参数注解引用的类型必须普通 import**。
- **默认值展示 repr**:describe 把默认值以 repr 展示给调用方——可读字面量(`0` / `False` / `'shop'`)是调用方传参的第一提示,对象型默认值会显示一串不可读 repr。
- **`*args` / `**kwargs` 被跳过**:签名里它们不进 schema,但实际能收参——外界不可见的盲区,禁用。

## 4. 参数类型分型与判定矩阵

判定三旗(`json_serializable` / `coercible` / 值匹配)从**单一规整源**派生(值→注解的规整函数,校验干跑与实例化前规整共用,行为不漂移),describe 显示与实际校验一致:

| 注解形态 | json_serializable | coercible | 可传值与运行时行为 |
|---|---|---|---|
| 标量 / 未参数化容器 | True | False | JSON 值直传 |
| `list[str]` / `dict[str, int]` / `tuple[str, str]` 等(元素 JSON 型) | True | False | 直传;tuple/set 注解接受 list 值,实例化前转换为对应容器 |
| `@dataclass`+`from_dict`(裸注解) | False | True | 传 dict → `from_dict` 转实例 |
| `Optional[dataclass]` | False | True | 传 dict → 转实例;传 null → 保留 None |
| `list[dataclass]` / `dict[str, dataclass]` | False* | True | 传 `list[dict]` / `{k: dict}` → 逐元素转实例;元素混合非 dict → 拒(错误带期望形态) |
| 普通自定义类(非 dataclass)及其 `Optional` / 容器形态 | False | False | **拒**:「不支持的数据类型,请走 application」 |

\* `list[dataclass]` 的 serializable 按元素级判定为 False(元素不可直传),但 coercible=True 已覆盖传值。

**写法推论**(对应 SKILL.md §5.0 契约):要给 MCP 传结构化参数,按 `@dataclass`+`from_dict` 新写(顶层 / Optional / list / dict 容器全支持);领域对象(角色/光锥实例)不进签名——它们的类没有 `from_dict`,任何形态都会被拒;传名字或键,`__init__` 内转换,转换失败抛带可用值的 `ValueError`。

debuggable 的定义 = 所有**必填**参数可经 JSON 传入(json_serializable 或 coercible)。纯导航无参 op 天然 True;它是「MCP 单元成形」的验收线——describe 输出里直接看。

## 5. docstring 使用说明的透传

- describe 把**本类** docstring 整段透传(cleandoc 清惯例缩进):远程使用者看不到源码,op 语义(效果/起终点/副作用/参数含义)对它的**唯一来源**就是这里。
- 取值必须用本类自有 docstring(`cls.__dict__`),不能沿继承链取——本类未写 docstring 时若取到基类的,会把基类描述错安到所有未写 docstring 的 op 头上,比不透传更误导。未写 → None。
- 内容规范(两段式:效果+起终点/副作用行/参数段)与「写效果不写过程」口径见 SKILL.md §5.0;**核对以 describe 实际输出为准**(写的人自己读一遍透传结果,等于站在远程使用者视角验收)。
- 不做结构化解析(不拆「起点画面」为独立字段):消费者是 agent,读自然语言无障碍;解析引入格式脆弱性,收益为零。

## 6. 验收三连与缓存行为

新 op 实机前的验收三连:

1. `list_operations(query=域词)` 找得到(类名含域词才精准命中);
2. `describe_operation(op_id)` 核对:params 与设计一致 / debuggable 达标 / docstring 使用说明完整;
3. `run_operation(op_id, args)` 单跑。

**缓存行为**(实测):

- **完整 op_id 实时解析,不经扫描缓存**——新写的 op 用 `<module>.<ClassName>` 随时可 describe / run;
- **类名短名走进程内扫描缓存**——新 op 的短名要**重启 MCP server**(重新扫描)后才命中;短名多命中时 run 拒绝并列出候选(防误运行),此时必须用完整 op_id;
- 改了任何 Python 代码,server 进程缓存的模块不会自动更新——「改完跑、行为没变」先重启 server 再怀疑代码。
