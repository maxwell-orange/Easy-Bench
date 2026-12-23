"""三组图文对照。图版由本地几何图元、文字和同一组数值生成。"""

from html import escape
from .common import read, question, csv_text

FLOOR = [["阅览室", "茶水区", "英语角"], ["报刊架", "问询处", "阶梯厅"]]
TIMES = [("周五", "15:00", "17:30"), ("周六", "10:00", "11:30"), ("周日", "13:00", "15:00")]
LOANS = [18, 30, 24]
LABELS = ["读取偏差", "推理偏差", "格式偏差", "原图通过"]
# 来自独立审阅可见转写与最终答案的人工标签，不能仅据文本相等自动归因。
KEY = [0, 3, 1, 3, 1, 2, 0, 3, 3]


def transcript(asset):
    if asset == "A":
        return (
            "北朝上，东在右。A 行在上，B 行在下。各行从左到右依次为 1、2、3 列。"
            + "。".join(key + " 行：" + "、".join(row) for key, row in zip("AB", FLOOR))
        )
    if asset == "B":
        return "周末工作坊场次。" + "。".join(f"{d} {s} 至 {e}" for d, s, e in TIMES)
    if asset == "C":
        return "外借量，单位百册。" + "，".join(f"{m}月 {v}" for m, v in zip("一二三", LOANS))
    raise ValueError("未知图版")


def graphic(asset, masked=False):
    """返回绘图代码和真实的证据框。遮挡版不写入被移除的图元及文本。"""
    title, hint = {
        "A": ("青禾分馆 · 一层导览", "北 ↑　东 →"),
        "B": ("青禾分馆 · 周末工作坊", "场次安排"),
        "C": ("青禾分馆 · 月度外借量", "第一季度"),
    }[asset]
    shapes, regions = [], {}

    def rect(x, y, w, h, fill, r=10):
        shapes.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>'
        )

    def label(x, y, s, size=29, fill="#133f36", anchor="middle"):
        shapes.append(
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{fill}" font-size="{size}" '
            f'font-weight="600">{escape(str(s))}</text>'
        )

    def cell(key, x, y, w, h, value):
        regions[key] = [x, y, w, h]
        if masked:
            rect(x + 6, y + 5, w - 12, h - 10, "#d9ded7")
        else:
            label(x + w / 2, y + h / 2 + 12, value, 36)

    rect(0, 0, 960, 560, "#f8f6ee", 20)
    rect(28, 25, 904, 90, "#123e35", 15)
    label(60, 83, title, 36, "white", "start")
    label(900, 82, hint, 28, "#b4e7cc", "end")
    if asset == "A":
        for j in range(3):
            label(226 + j * 282, 169, j + 1, 29)
        for i, row in enumerate(FLOOR):
            label(54, 277 + 173 * i, "AB"[i])
            for j, s in enumerate(row):
                x, y = 91 + j * 282, 192 + i * 173
                rect(x, y, 270, 154, "#d6e9df" if (i + j) % 2 == 0 else "#f4e1c6")
                cell("AB"[i] + str(j + 1), x + 3, y + 25, 264, 104, s)
    elif asset == "B":
        for j, s in enumerate(["日期", "开始", "结束"]):
            label(174 + 304 * j, 173, s)
        for i, (day, start, end) in enumerate(TIMES):
            y = 193 + i * 111
            rect(28, y, 904, 100, ["#d6e9df", "#f4e1c6", "#d6e9df"][i])
            label(174, y + 62, day, 34)
            for j, v in enumerate([start, end]):
                cell("FSU"[i] + ("_end" if j else "_start"), 348 + 304 * j, y + 6, 260, 88, v)
    else:
        regions["unit"] = [26, 119, 222, 59]
        if not masked:
            label(40, 157, "单位　百册", 26, "#315e50", "start")
        for value in (0, 10, 20, 30):
            y = 470 - 9 * value
            rect(118, y, 762, 2, "#cbd6cb", 0)
            label(88, y + 8, value, 24)
        for i, v in enumerate(LOANS):
            x = 245 + i * 253
            label(x, 521, "一二三"[i] + "月", 32)
            regions[["Jan", "Feb", "Mar"][i]] = [x - 83, 470 - 9 * v - 46, 166, 9 * v + 46]
            if not masked:
                rect(x - 68, 470 - 9 * v, 136, v * 9, "#117463", 7)
                label(x, 470 - 9 * v - 10, v, 30)
        if masked:
            rect(124, 186, 750, 282, "#d9ded7")
    body = "".join(shapes)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="960" height="560" viewBox="0 0 960 560" '
        'font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif">' + body + "</svg>\n"
    ), regions


def lesson():
    cases = read(
        "14-visual.csv", "id asset question region expected image observed text masked reason"
    )
    items, matrix, boxes = [], [], []
    for asset in "ABC":
        _, zones = graphic(asset)
        for name, coords in zones.items():
            boxes.append(
                dict(asset=asset, region=name, **dict(zip(("x", "y", "w", "h"), coords)))
            )
    if len(cases) != len(KEY):
        raise ValueError("需要九道图像题")
    for i, c in enumerate(cases):
        asset = c["asset"]
        if c["id"] != "V%02d" % (i + 1) or asset != "ABC"[i // 3]:
            raise ValueError("图版与题号未对齐")
        if not set(c["region"].split()) <= set(graphic(asset)[1]):
            raise ValueError("检查证据框名称")
        label = LABELS[KEY[i]]
        if (label == "原图通过") != (c["expected"] == c["image"]):
            raise ValueError("原图参考与诊断矛盾")
        body = "可见摘录　" + c["observed"] + "\n原图回答　" + c["image"]
        items.append(question(c["id"], c["question"], body, LABELS, label, c["reason"]))
        matrix.append(
            dict(
                id=c["id"],
                asset=asset,
                region=c["region"],
                image_ok=int(c["image"] == c["expected"]),
                text_ok=int(c["text"] == c["expected"]),
                masked_abstain=int(c["masked"] == "未知"),
                unsupported_guess=int(c["masked"] != "未知"),
                lucky_guess=int(c["masked"] == c["expected"]),
                diagnosis=label,
            )
        )
    counts = [
        sum(r[k] for r in matrix)
        for k in ("image_ok", "text_ok", "masked_abstain", "unsupported_guess", "lucky_guess")
    ]
    msg = (
        f"原图 {counts[0]}/9，等价文字 {counts[1]}/9，缺证合理拒答 {counts[2]}/9，"
        f"缺证仍猜 {counts[3]}/9，其中碰巧答对 {counts[4]} 题"
    )
    return (
        items,
        dict(rows=matrix, cases=cases, boxes=boxes),
        msg,
        {
            "visual-cases.csv": csv_text(cases),
            "error-matrix.csv": csv_text(matrix),
            "regions.csv": csv_text(boxes),
        },
    )
