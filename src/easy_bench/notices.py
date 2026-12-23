"""Keep the license notices with a practice page even when copied on its own."""

from html import escape
from pathlib import Path


def with_licenses(page: str) -> str:
    if page.count("</footer>") != 1 or 'class="eb-rights"' in page:
        raise ValueError("练习页需要一个未添加许可说明的页脚")
    path = Path(__file__).resolve().parents[2] / "LICENSES/MIT.txt"
    mit = escape(path.read_text(encoding="utf-8").strip())
    notice = f"""
<details class="eb-rights" style="margin-top:8px;overflow-wrap:anywhere">
<summary style="font:inherit;cursor:pointer">使用许可 · 教材与数据 CC BY-NC-SA 4.0 · 代码 MIT</summary>
<p>Easy-Bench《从零开始学习大模型评测》 © 2026 maxwell-orange and Easy-Bench contributors</p>
<p>来源　https://github.com/maxwell-orange/Easy-Bench</p>
<p>原创题目、教学数据与解析适用 CC BY-NC-SA 4.0，使用时请署名、注明改动，限非商业用途，改编后按相同方式共享。</p>
<p>许可　https://creativecommons.org/licenses/by-nc-sa/4.0/</p>
<div lang="en" style="white-space:pre-wrap;margin-top:10px">{mit}</div>
</details>
"""
    return page.replace("</footer>", notice + "</footer>")
