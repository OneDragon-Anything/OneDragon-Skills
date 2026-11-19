"""资源闸门机械半:影响面申报求交 + lines.md 校验。

用法(编排者在并行模式下、新线首次进入资源阶段前跑):
  python impact_gate.py check --workdir <工作台路径> [--lines <lines.md 路径>]
      校验 lines.md 行格式(列数/状态枚举/申报指针文件存在),只读不改文件。
  python impact_gate.py gate --workdir <工作台路径> --new <线名> --entering <阶段名>
      双层判定:声明性层(代码文档面/共享资产面按申报求交,含目录包含) +
      时点性层(实机/重启 × 在飞线当前实况)。
      有写盘副作用:判定报告落 <工作台>/adjudications/gate-<线名>-<时间戳>.txt(只增不覆)。

退出码: 0=无机械冲突(可进语义半裁判官) / 1=有冲突或需细化(排队或细化重判) /
2=申报或登记格式不合格(打回,先修格式)。标准库自包含,零第三方依赖。

申报文件格式契约(与 skill references/concurrency.md §2 一致):
  - 三个固定子标题: 代码文档面 / 共享资产面 / 共享资源面(markdown 标题行含关键词即认);
  - 每个子标题下为列表(一行一项),空列表合法;子标题缺失或节内混入非列表文字行=不合格;
  - 共享资源面列表项含「实机」「重启」关键词即认为带该标记。
"""

import argparse
import re
import sys
import time
from pathlib import Path

# 与文档契约对齐的常量(单一源=skill references/concurrency.md §2;改这里必须同步那边)
SURFACE_KEYS = ("代码文档面", "共享资产面", "共享资源面")
RESOURCE_TOKENS = ("实机", "重启")
STATES = ("排队", "推进中", "暂停", "收口", "废弃")
LIVE_STATES = ("推进中",)
MACHINE_STAGES = ("实机探索", "实机验证")  # 占实机窗口的阶段集合
ALL_STAGES = ("实机探索", "迭代设计", "循环对抗", "实施", "review", "实机验证")
COLUMNS = ("线名", "来源指针", "轻重档", "状态", "当前阶段", "优先级", "影响面申报指针", "备注")


class GateError(Exception):
    """格式不合格(退出码 2)。"""


def normalize_path(raw: str) -> str:
    """路径归一:小写、正斜杠、去 './' 前缀、去尾部 '/'——供求交与包含判定。"""
    p = raw.strip().lower().replace("\\", "/")
    while p.startswith("./"):
        p = p[2:]
    return p.rstrip("/")


def parse_surface(path: Path) -> dict[str, list[str]]:
    """解析申报文件 → {层名: 条目列表}。子标题缺失/混入说明文字 = GateError。"""
    text = path.read_text(encoding="utf-8")
    found: dict[str, list[str]] = {}
    current: str | None = None
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            current = None
            for key in SURFACE_KEYS:
                if key in stripped:
                    current = key
                    found.setdefault(key, [])
                    break
            continue
        if current is None:
            continue
        if not stripped:
            continue
        if stripped.startswith(("-", "*")):
            found[current].append(stripped.lstrip("-* ").strip())
        else:
            raise GateError(
                f"{path.name} 的「{current}」节内混入非列表行: {stripped[:40]!r}(禁说明文字混入列表)"
            )
    missing = [k for k in SURFACE_KEYS if k not in found]
    if missing:
        raise GateError(f"{path.name} 缺子标题: {', '.join(missing)}(三个固定子标题缺一即不合格)")
    return found


def parse_lines(path: Path, workdir: Path) -> list[dict[str, str]]:
    """解析并校验 lines.md → 行字典列表。行格式非法 = GateError。"""
    rows: list[dict[str, str]] = []
    lines = [ln.rstrip() for ln in path.read_text(encoding="utf-8").splitlines()]
    body = [ln for ln in lines if ln.strip().startswith("|")]
    if len(body) < 2:
        raise GateError("lines.md 没有可解析的表格(至少表头+分隔行)")
    for raw in body[2:]:  # 跳过表头与分隔行
        cells = [c.strip() for c in raw.strip().strip("|").split("|")]
        if len(cells) != len(COLUMNS):
            raise GateError(f"行列数 {len(cells)} ≠ {len(COLUMNS)}: {raw[:50]!r}")
        row = dict(zip(COLUMNS, cells))
        if row["状态"] not in STATES:
            raise GateError(f"线「{row['线名']}」状态非法: {row['状态']!r}(合法: {'/'.join(STATES)})")
        if row["当前阶段"] and row["当前阶段"] != "-" and row["当前阶段"] not in ALL_STAGES:
            raise GateError(f"线「{row['线名']}」阶段非法: {row['当前阶段']!r}")
        pointer = row["影响面申报指针"]
        if pointer and pointer != "-":
            p = Path(pointer)
            if not p.is_absolute():
                p = workdir / p
            if not p.is_file():
                raise GateError(f"线「{row['线名']}」申报指针不指向真实文件: {pointer}")
        rows.append(row)
    return rows


def has_overlap(a: list[str], b: list[str]) -> list[str]:
    """声明性求交:精确相等 + 目录前缀包含(A 报目录、B 报其下文件=交叉)。返回冲突对描述。"""
    hits: list[str] = []
    for x in a:
        nx = normalize_path(x)
        if not nx:
            continue
        for y in b:
            ny = normalize_path(y)
            if not ny:
                continue
            if nx == ny or nx.startswith(ny + "/") or ny.startswith(nx + "/"):
                hits.append(f"{x} × {y}")
    return hits


def cmd_check(args: argparse.Namespace) -> int:
    workdir = Path(args.workdir)
    parse_lines(Path(args.lines) if args.lines else workdir / "lines.md", workdir)
    print("lines.md 校验通过")
    return 0


def cmd_gate(args: argparse.Namespace) -> int:
    workdir = Path(args.workdir)
    entering = args.entering
    if entering not in ALL_STAGES:
        print(f"未知阶段: {entering}(合法: {'/'.join(ALL_STAGES)})", file=sys.stderr)
        return 2
    rows = parse_lines(Path(args.lines) if args.lines else workdir / "lines.md", workdir)
    new_rows = [r for r in rows if r["线名"] == args.new]
    if not new_rows:
        print(f"lines.md 中找不到线: {args.new}", file=sys.stderr)
        return 2
    new_row = new_rows[0]
    if not new_row["影响面申报指针"] or new_row["影响面申报指针"] == "-":
        print(f"线「{args.new}」无影响面申报指针——先行线/轻线先落 surfaces/ 最小申报", file=sys.stderr)
        return 2

    def surface_of(row: dict[str, str]) -> dict[str, list[str]]:
        p = Path(row["影响面申报指针"])
        if not p.is_absolute():
            p = workdir / p
        return parse_surface(p)

    try:
        new_surface = surface_of(new_row)
    except GateError as e:
        print(f"[新线申报不合格] {e}", file=sys.stderr)
        return 2

    # 在飞资源线 = 推进中 且 当前阶段属资源阶段(探索/实施/review/实机验证)
    live = [r for r in rows if r["状态"] in LIVE_STATES and r["线名"] != args.new
            and r["当前阶段"] in ("实机探索", "实施", "review", "实机验证")]

    conflicts: list[str] = []
    notes: list[str] = []
    for other in live:
        try:
            osurf = surface_of(other)
        except GateError as e:
            print(f"[在飞线「{other['线名']}」申报不合格——回炉修格式] {e}", file=sys.stderr)
            return 2
        # 声明性层:代码文档面 × 共享资产面(与在飞线两面交叉判)
        for key in ("代码文档面", "共享资产面"):
            hits = has_overlap(new_surface[key], osurf[key])
            conflicts.extend(f"[{key}] {other['线名']}: {h}" for h in hits)
        # 时点性层:申报文本不作互斥依据,只按当前实况判
        new_tokens = {t for item in new_surface["共享资源面"] for t in RESOURCE_TOKENS if t in item}
        other_on_machine = other["当前阶段"] in MACHINE_STAGES
        entering_machine = entering in MACHINE_STAGES
        if entering_machine and other_on_machine:
            conflicts.append(f"[资源时点] {other['线名']}: 新线即将进入实机段 × 该线当前正占用实机")
        if "重启" in new_tokens and other_on_machine:
            conflicts.append(f"[资源时点] {other['线名']}: 新线将触发重启 × 该线当前正占用实机")
        if not other_on_machine:
            other_tokens = {t for item in osurf["共享资源面"] for t in RESOURCE_TOKENS if t in item}
            if "实机" in other_tokens or "重启" in other_tokens:
                notes.append(f"{other['线名']}: 申报含实机/重启标记但当前不在实机段——错峰排程项,不是闸门冲突")

    stamp = time.strftime("%Y%m%d-%H%M%S")
    report = workdir / "adjudications" / f"gate-{args.new}-{stamp}.txt"
    report.parent.mkdir(parents=True, exist_ok=True)
    body = [f"机械半判定: 新线={args.new} 即将进入={entering}", f"在飞资源线: {len(live)} 条", ""]
    body += ([*conflicts, ""] if conflicts else ["无冲突"])
    body += notes
    report.write_text("\n".join(body) + "\n", encoding="utf-8")
    print(f"冲突 {len(conflicts)} 项;错峰提示 {len(notes)} 项;报告: {report}")
    if conflicts:
        print("处置: 声明性冲突可细化申报后重跑;资源时点冲突=排队或错峰(见 concurrency.md §3/§6)")
        return 1
    print("无机械冲突——可进语义半(裁判官批任务书,见 line-templates.md §8)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_check = sub.add_parser("check", help="校验 lines.md 行格式")
    p_check.add_argument("--workdir", required=True, help="编排者工作台目录")
    p_check.add_argument("--lines", default=None, help="lines.md 路径(缺省=<workdir>/lines.md)")
    p_check.set_defaults(func=cmd_check)
    p_gate = sub.add_parser("gate", help="资源闸门机械半判定")
    p_gate.add_argument("--workdir", required=True, help="编排者工作台目录")
    p_gate.add_argument("--new", required=True, help="待过闸线名(与 lines.md 线名列逐字一致)")
    p_gate.add_argument("--entering", required=True, help="即将进入的阶段名(实施/review/实机探索/实机验证)")
    p_gate.add_argument("--lines", default=None, help="lines.md 路径(缺省=<workdir>/lines.md)")
    p_gate.set_defaults(func=cmd_gate)
    args = parser.parse_args()
    try:
        return args.func(args)
    except GateError as e:
        print(f"[格式不合格] {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
