# od-dev-release-ci · 设计概览(what + why)

## 为什么做

系列里各项目的发布 / CI 体系进度不一:领先的一侧已有多 job 分解 / SignPath 签名 / PR label 构建 / 三层 fallback / mirrorchyan+CNB 分发 / requires_secrets 双档,其余项目还停在早期形态(单 job 巨石 / 无签名 / 两层 fallback)。体系是组织级方法论(同一套产品形态:Installer/Launcher/环境包/模型包;同一套组织 release 仓:OneDragon-Env / OneDragon-YOLO;同一套测试仓协作协议)→ 提炼公共 skill,作为各仓 workflow 的演进准绳与差异台账。

## 定位与边界
- **管**:发布管线方法论(触发 / job 分解 / 打包环境钉死 / 产物组装 / 签名门控 / release 模板 / 分发联动)+ test-check 联动机制(三层 fallback / secrets 双档 / 编码)。
- **不管**:具体 YAML / spec / 产物名(各仓);PR 协作流程语义(→ pr-review / pr-finishing);业务代码。

## 构成
- SKILL.md:checklist + 快速判据;references/build-release.md(管线主参考);references/test-check.md(测试仓联动);references/distribution.md(分发 + 运营类速览)。

## 动机

- **偏离业界惯例之处及原因**:暂无——没有记载刻意偏离通用 CI 做法的地方。
- **实测教训**:暂无——还没做过实用测试(见状态节)。
- **刻意不采纳的备选**:各仓继续沿用自己的旧 workflow、互相参照——落后形态照抄只会把缺口复制一遍,所以定一份准绳,各仓按它逐项补齐(见「提炼基准」)。

## 提炼基准

以系列里最领先的一份实现为基底;其余项目跟随时以本 skill 为准绳逐项补齐落后点,不再反向参照旧实现。

## 落点
公共仓 `OneDragon-Skills/skills/od-dev-release-ci/`。消费方式见仓 `docs/setup/ai_coding.md`。

## 状态

draft(方法论覆盖型,提炼自已实操的 CI 配置,领先的一侧经多次发布验证;RED 可省,GREEN 待做——下次任一项目改 CI / 发版时按本 skill 走,观察 gap)。
