# od-dev-writing-skills · 设计概览(what + why)

## 为什么做

项目 skill 部署到不确定的智能体环境,需要项目特定的自包含 / 落点 / 风格规范;不固化则每次写 skill 易踩红线。做成 skill 而非 docs:skill 触发时自动注入执行上下文(主动),docs 要记得翻(被动)。

## 现行结构

SKILL.md 七节主流程,细则全内联:

1. **先对齐**(需求确认:四问 / 对话提取 / 该不该建——源 Anthropic skill-creator 的 Capture Intent + Interview);
2. **产出物形态**(目录树含 scripts / assets / evals + 加载语义 + 拆分判据 + 章节序号 + 长文件目录);
3. **SKILL.md 怎么写**(3.1 frontmatter 把触发器写好 / 3.2 结构层 / 3.3 句子层 / 3.4 环境坑·计划先行);
4. **内容边界**(方法论可泛化细节可具体 / 数值归属 / 引用先按使用者二分再按目标项目区分 + 接口名两个问题 + 防过时四档 + 删除改名时清引用);
5. **design 档案**(why 三层归宿 / overview 最小清单 / design 不写过程记录 / ADR 提议判据含伪 ADR 反面清单);
6. **测试验证**(单轮定性实测 + 两类制度 + RCA + evals 留档);
7. **完整流程**(8 步 checklist;文末完工检查表一张两用:第 5 步初查自查、第 8 步终审交干净子 agent;表含 8 项,含清晰度扫描)。

references 只留「特定环节配套物」:`design-docs.md`(ADR 配套格式)、`skill-testing.md`(测试细则)、`skill-feedback.md`(反馈格式)。

## 结构设计原则

- 单一源原则:**细则按消费时机归位**——动笔必需的归位内联 SKILL.md,特定环节配套物(格式模板 / 测试细则)才留 references;摘要-全文双源必漂移,不设「SKILL.md 摘要 + 细则库」形态。与 Anthropic skill-creator 一致(主流程全内联,references 放 schemas 类配套物);官方无「进阶技艺库」形态,不设该定位。
- 「4 硬规范」不单列,溶解进 §3/§4/§5;自检职能由 §7 完工检查表承接(清单比抽象规范好过)。

## 立场与裁定台账(维护者视角)

- **写法来源与血缘**:本 skill 以 `superpowers:writing-skills` 为基底做的**特殊改进适配**——整合其通用核心(frontmatter / 触发词覆盖 / token 效率 / 结构模板 / form-to-failure / 何时建),适配点 = 本仓特有约束(自包含引用 / design+ADR 维护者档案 / 一条龙生态落点)+ 刻意偏离其 Iron Law(RED 制度,见下条);并整合 Anthropic 官方实践(Capture Intent / degrees of freedom / 高价值形态 / 部分读取新知)。全部内容内联,无外引依赖。
- **Iron Law 不采纳**(每 skill 必先 RED baseline):按两类分法,方法论覆盖型 RED 可省(单一 baseline 外部效度不足 / 模型异构);GREEN 实测两类都不可省。
- **测试制度**:单轮子 agent 定性实测,不做量化基建(skill 低频修改,养不起);测试场景(任务 + 负例问法)留档 `evals/TESTS.md` 重测复用;挂载验证正负例双查;「eval-first」顺序不翻转——§1 需求确认已吸收其精神(知情裁定)。
- **引用深度**:官方「one level deep」不立规——references 只指 SKILL.md(它总是全文加载,无部分读取风险)。
- **引用范围两维(使用者 / 目标项目)**:§4.3 先按使用者二分——游戏玩家 skill 的目标环境 = skill 挂载 + 项目 MCP server,不保证克隆项目仓库,故白名单只有项目 MCP 工具与其他游戏玩家 skill(放公共仓的玩家 skill 收窄为各项目共有的框架级工具);开发者 skill 环境必有完整仓库,全境可提及(项目内容按目标项目区分收窄)。再按目标项目区分——框架 skill 限公共包相关内容(会被装进多个游戏项目,提及单游戏内容必断链);游戏项目 skill 限该项目内全境。刻意不采纳:反面禁令清单(白名单式正话写法下禁令自动成立);「都必须是 git 追踪」总括与兜底形态条目(均由硬性门槛涵盖)。
- **约束校准**:采纳 degrees of freedom 的任务定档 + 默认偏松倾向;不引入三档术语(本仓纯指令型 skill 用不上中自由档);不做按模型调优(无多模型测试资源;跨模型可用性由「不为特定模型调档 + RCA 过滤」**预判**——此为未验证假设,视实际跨模型使用修正)。
- **frontmatter**:可选字段 compatibility 硬依赖才写;license / metadata / allowed-tools 不用(内部仓无分发场景,author / version 归 git,跨工具不绑 allowed-tools);skills-ref 校验器未引入——本仓消费走 `npx skills add` 标准安装器,frontmatter 不合规会被整条跳过,故提交前按 §3.1 / §7 完工检查表人工核对兜底(不上校验器)。
- **独立评审 1(对标官方,20 项)**:报告存 [`reviews/2026-12-review-1-official-alignment.md`](reviews/2026-12-review-1-official-alignment.md)。M2(superpowers 兄弟外路由 + 生态限定词)不处理;M1(pushy 句)最小补;其余全部采纳或随结构调整解决。
- **独立评审 2(终态复审,20 项)**:报告存 [`reviews/2026-12-review-2-final-state.md`](reviews/2026-12-review-2-final-state.md)。全部处置,细节见报告。
- **checklist 触发**:内容直判——含「有顺序、漏任一步不算完成」的必做序列必须配 checklist,跳过条件写进步骤内;不用「流程类 / 非流程类」中间标签。checklist 无全文位置规定(Anthropic 官方指南与 superpowers:writing-skills 均无此要求),位置随序列所在章节排;completion gate 与末步自验证有上游对应物,保留。GREEN「谁跑」条款:被委派子 agent 按规范字面自行编排 utility test 属合法解读(evals 实测支持)。
- **语言规范**:正文中文为主、英文短语附后;禁电报腔黑话,自造词一律白话。§7 完成闸门句单一;8 步动作序列与完工检查表分工显式化(8 步 = 动作序列,完工检查表 = 判据汇总,第 5 步初查 / 第 8 步终审各过一遍)。
- **出处背书禁令**:规则正文不写「某官方文档说」类出处从句——读者看不到被引文档,出处不构成行为指导;数字与结论直接写,考据来源归本档案(本台账的「源 Anthropic skill-creator」等记载即其归宿)。规则沉淀在 §3.3「写规则,不写立场,不引出处背书」,与 §4.3 引用硬性门槛自洽(被引目标须在已提交仓库内)。
- **收尾审查制度**:自检查不出盲区类问题 → 终审由干净子 agent 按完工检查表 + 清晰度标准做 review(§7 第 8 步,改实质指令必做;纯排版退回自查);自查降为第 5 步初查,只挡低级漏项;§3.2 收尾条款「优先干净子 agent,自查兜底」;§6 分「实测查行为 / review 查文本」两道。实证:措辞残留 / 出处背书 / 黑话类盲区均由外部视角(用户 / 干净子 agent / 独立评审)抓出,自查未发现;干净子 agent 实测(evals T2)一轮抓 5 个卡点,两轮独立评审各 20 项(报告见 reviews/)。
- **清单名实**:§7 两用清单(第 5 步初查自查 + 第 8 步终审检查表)统一叫「完工检查表」;§3.2 收尾条款的清单叫「收尾验证清单」;「自检」作为动作词(自检问句 / 读者自检)保留。制度改动必须全文一致性扫尾(所有引用它的文件同步改),拒绝点状修补。
- **例子政策**:方法可泛化,细节可具体——指令本体的具体(步骤 / 命令 / 模板 / 脚本)直接写,叙事佐证归 design 动机段;仓库 AGENTS.md 已同步口径。

## 落点

- 根 `skills/`(跨工具源);`od-dev-` 前缀;junction 挂载(见仓库 AGENTS.md)。
- 自检(扫描范围 = SKILL.md + references/*.md + design):章节序号全部从 1 起 ✓;references 三文件均 <100 行,无需目录 ✓;术语统一 agent / 合理化 ✓。

## 状态

- **draft(GREEN-pending)**:历次修订均过实测与终审循环(场景见 `evals/TESTS.md`);端到端 GREEN 实测仍待跑。
