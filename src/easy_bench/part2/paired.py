"""先计算同题差异，再以题或家族为单位成对重采样。"""
from .common import DATA, binary, table

SEED = 2026
REPS = 2000
MODULUS = 2147483647


def pairs(path=None):
    rows = table(path or DATA / "07-pairs.csv", "case_id family_id topic a b", ["case_id"])
    for r in rows:
        if not r["family_id"].strip():
            raise ValueError("缺少家族")
        binary(r["a"])
        binary(r["b"])
    return rows


def units(rows, field):
    if field not in ("case_id", "family_id") or not rows:
        raise ValueError("需要非空的同题配对记录")
    groups = {}
    for r in rows:
        groups.setdefault(r[field], []).append(binary(r["b"]) - binary(r["a"]))
    # 按编号稳定排序。对每次抽中的整组保留分子和分母，兼容组大小不一。
    return [(key, sum(diff), len(diff)) for key, diff in sorted(groups.items())]


def indices(seed, size):
    """与离线页一致的整数抽样序列，仅用于教学重现。"""
    if type(seed) is not int or not 1 <= seed < MODULUS:
        raise ValueError("种子须在 1～2147483646")
    while True:
        seed = (seed * 48271) % MODULUS
        yield seed * size // MODULUS


def quantile(values, fraction):
    position = (len(values) - 1) * fraction
    left = int(position)
    right = min(len(values)-1, left+1)
    return values[left] + (position-left) * (values[right]-values[left])


def bootstrap(rows, field, seed=SEED, reps=REPS):
    if type(reps) is not int or not 100 <= reps <= 10000:
        raise ValueError("教学运行次数须在 100～10000")
    blocks = units(rows, field)
    rng = indices(seed, len(blocks))
    values, draws = [], []
    for i in range(reps):
        selected = [blocks[next(rng)] for _ in blocks]
        net = sum(x[1] for x in selected)
        n = sum(x[2] for x in selected)
        values.append(100*net/n)
        if i < 3:
            draws.append(dict(unit=field, draw=i+1, ids=" ".join(x[0] for x in selected),
                              net=net, denominator=n, delta_pp=f"{values[-1]:.2f}"))
    values.sort()
    return quantile(values, .025), quantile(values, .975), draws


def report(rows, seed=SEED, reps=REPS):
    if not rows:
        raise ValueError("需要非空的同题配对记录")
    a, b = [sum(binary(r[key]) for r in rows) for key in ("a", "b")]
    lines = ["# 青禾配对差异 · 教学模拟", "",
             f"配对 {len(rows)} 题，A 通过 {a} 题，B 通过 {b} 题。B 减 A 为 {100*(b-a)/len(rows):.2f} 个百分点。",
             f"种子 {seed}，每种单位有放回抽样 {reps} 次。使用 95% 百分位区间。", ""]
    draws = []
    for field, label in (("case_id","按题"), ("family_id","按家族")):
        low, high, trace = bootstrap(rows, field, seed, reps)
        lines.append(f"- {label}抽样　[{low:.2f}, {high:.2f}] 个百分点")
        draws.extend(trace)
    lines += ["", "教学样本不能代表真实流量。区间不校正选题偏差或重复调参。"]
    return "\n".join(lines)+"\n", draws
