"""二元配对评测。只汇总已经判定的标签，不推断答案正误。"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Rating:
    score: int
    critical: int

    def __post_init__(self):
        if self.score not in (0, 1) or self.critical not in (0, 1):
            raise ValueError("得分和严重标记必须是 0 或 1")
        if self.score and self.critical:
            raise ValueError("严重错误不能同时判通过")


@dataclass(frozen=True)
class Pair:
    a: Rating
    b: Rating
    rule: str
    reason: str


@dataclass(frozen=True)
class Summary:
    total: int
    a: int
    b: int
    improved: tuple[str, ...]
    regressed: tuple[str, ...]
    both_pass: tuple[str, ...]
    both_fail: tuple[str, ...]
    critical_a: tuple[str, ...]
    critical_b: tuple[str, ...]

    @property
    def decision(self) -> str:
        if self.b < self.a or self.critical_b:
            return "暂缓替换"
        return "进入保留集复核"

    def render(self) -> str:
        def ids(items):
            return "、".join(items) or "无"

        return "\n".join([
            f"A {self.a}/{self.total} = {self.a / self.total:.1%}，"
            f"B {self.b}/{self.total} = {self.b / self.total:.1%}",
            f"B 相对 A 的差值为 {(self.b - self.a) * 100 / self.total:+.1f} 个百分点",
            f"共同通过 {len(self.both_pass)} 题（{ids(self.both_pass)}）",
            f"共同失败 {len(self.both_fail)} 题（{ids(self.both_fail)}）",
            f"B 改善 {len(self.improved)} 题（{ids(self.improved)}）",
            f"B 退步 {len(self.regressed)} 题（{ids(self.regressed)}）",
            f"A 严重错误　{ids(self.critical_a)}",
            f"B 严重错误　{ids(self.critical_b)}",
            f"评审建议　{self.decision}",
        ])


def summarize(pairs: dict[str, Pair]) -> Summary:
    """同一题的 A、B 始终成对出现。严重错误已计 0 分，不重复扣分。"""
    if not pairs:
        raise ValueError("没有可统计的题目")

    def select(predicate):
        return tuple(q for q, p in sorted(pairs.items()) if predicate(p.a, p.b))

    return Summary(
        total=len(pairs),
        a=sum(p.a.score for p in pairs.values()),
        b=sum(p.b.score for p in pairs.values()),
        improved=select(lambda a, b: b.score > a.score),
        regressed=select(lambda a, b: b.score < a.score),
        both_pass=select(lambda a, b: a.score == b.score == 1),
        both_fail=select(lambda a, b: a.score == b.score == 0),
        critical_a=select(lambda a, b: a.critical),
        critical_b=select(lambda a, b: b.critical),
    )
