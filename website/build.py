"""Build a link-checked GitHub Pages tree from the public teaching sources."""

import argparse
import csv
import io
import json
import posixpath
import re
import subprocess
from html import escape
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit

from bs4 import BeautifulSoup
from markdown_it import MarkdownIt

from chapters import CHAPTERS, PARTS
from icons import icon as ic

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPO = "https://github.com/maxwell-orange/Easy-Bench"
PUBLIC = "https://maxwell-orange.github.io/Easy-Bench/"
MD = MarkdownIt("commonmark", {"html": True}).enable("table")
FOLDERS = [
    next((ROOT / "docs").glob(f"{i:02}-*/README.md")).parent.name for i in range(21)
]
SECTIONS = {"docs": "教材", "labs": "实验手册", "solutions": "参考解析"}
LICENSE_TEXTS = ("LICENSES/CC-BY-NC-SA-4.0.txt", "LICENSES/MIT.txt")
MATERIALS = {
    "data",
    "docs",
    "extras",
    "labs",
    "projects",
    "references",
    "solutions",
    "templates",
}
EXTRA = {
    "ROADMAP.md",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "LICENSES/README.md",
    "tests/README.md",
}
THEMES = ["book", "layers", "chart", "scope", "cpu", "award"]


def part(i):
    return (i + 3) // 4


def route(i, kind="docs"):
    if kind == "practice":
        return f"labs/{FOLDERS[i]}/practice.html"
    return f"{kind}/{FOLDERS[i]}/"


def target(path):
    if path == "README.md":
        return "index.html"
    if path.endswith("/README.md"):
        return path[:-9] + "index.html"
    return path.removesuffix(".md") + ".html" if path.endswith(".md") else path


def link(path, ref, tracked):
    """Keep fragments and project-relative paths intact, including nested answer files."""
    dest = urlsplit(ref)
    if ref.startswith(PUBLIC):
        key = dest.path.removeprefix("/Easy-Bench/") or "index.html"
        return posixpath.relpath(key, posixpath.dirname(target(path)) or ".") + (
            "#" + dest.fragment if dest.fragment else ""
        )
    if dest.scheme or dest.netloc:
        if dest.scheme != "https":
            raise ValueError(ref)
        return ref
    if not dest.path:
        return ref
    key = posixpath.normpath(
        posixpath.join(posixpath.dirname(path), unquote(dest.path))
    )
    if key not in tracked:
        raise ValueError((path, key))
    if key.endswith(".py"):
        return f"{REPO}/blob/main/{key}"
    rel = posixpath.relpath(target(key), posixpath.dirname(target(path)) or ".")
    if key.endswith((".csv", ".json", ".jsonl")):
        rel += ".html"
    return rel + ("#" + dest.fragment if dest.fragment else "")


def logo(prefix):
    return (
        f'<a class="logo" href="{prefix}index.html">'
        f'<img src="{prefix}assets/mark.svg" width="33" height="33" alt="">Easy-Bench</a>'
    )


def progress():
    return (
        '<div class="progress"><span>学习进度</span><progress max="21" value="0" aria-label="完成章节"></progress>'
        "<span><b data-count>0</b> / 21</span></div>"
    )


def menu(prefix):
    return (
        f'<a href="{prefix}index.html#catalog">课程目录</a>'
        f'<a href="{prefix}docs/paths/">学习路线</a>'
        f'<a href="{prefix}projects/part5.html">毕业项目</a>'
        f'<a href="{prefix}docs/glossary/">术语表</a>'
    )


def frame(prefix, title, body, number=None):
    attr = f' data-chapter="{number}"' if number is not None else ""
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Easy-Bench 中文大模型评测实战课。在线阅读 21 章教材，完成盲评、检索、多模态与智能体练习。">
<title>{escape(title)} · Easy-Bench</title>
<link rel="icon" href="{prefix}assets/mark.svg" type="image/svg+xml">
<link rel="stylesheet" href="{prefix}assets/site.css">
<script>try{{document.documentElement.dataset.theme=localStorage.getItem('easy-bench:theme')||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light')}}catch{{}}</script>
<script defer src="{prefix}assets/ui.js"></script>
</head>
<body data-root="{prefix}"{attr}>
<a href="#main" class="skip">跳到正文</a>
<header class="mast"><div class="shell head">
{logo(prefix)}<nav class="main-links">{menu(prefix)}</nav>
<div class="tools">
<button class="open-search" aria-label="搜索课程">{ic("search")}<span>搜索课程</span><kbd>/</kbd></button>
<button id="theme" aria-label="切换明暗模式">{ic("moon")}{ic("sun")}</button>
<a href="{REPO}" class="github" aria-label="GitHub 仓库">{ic("github")}</a>
<button id="mobile-nav" aria-label="打开导航">{ic("menu")}</button>
</div></div></header>
{body}
<footer class="foot"><div class="shell"><span>Easy-Bench　·　从零开始学习大模型评测</span>
<nav><a href="{prefix}docs/start-here.html">新手指南</a><a href="{prefix}references/">参考资料</a>
<a class="terms" href="{prefix}LICENSES/">署名与许可</a>
<a href="https://benchhub.wiki/">BenchHub {ic("external")}</a><a href="{REPO}">GitHub {ic("external")}</a></nav>
</div></footer>
<dialog id="finder" aria-label="搜索课程"><div class="query">{ic("search")}<input type="search" aria-label="关键词" placeholder="搜索章节、概念或问题" autocomplete="off">
<button data-close aria-label="关闭">{ic("x")}</button></div><div id="matches" aria-live="polite"></div></dialog>
<dialog id="mobile" aria-label="课程导航"><div class="query">{logo(prefix)}<button data-close aria-label="关闭">{ic("x")}</button></div>
<nav>{menu(prefix)}<a href="{prefix}docs/start-here.html">新手指南</a><a href="{prefix}LICENSES/">署名与许可</a><a href="{REPO}">GitHub</a></nav></dialog>
</body></html>"""


def home():
    filters, rows = [], []
    for n, label in enumerate(["全部课程", *PARTS], -1):
        count = 21 if n == -1 else (1 if not n else 4)
        badge = ic("grid" if n < 0 else THEMES[n])
        filters.append(
            f'<button data-filter="{n}" aria-pressed="{str(n == -1).lower()}">'
            f"{badge}{label}<small>{count}</small></button>"
        )
    for i, (title, summary, duration) in enumerate(CHAPTERS):
        rows.append(f"""<div class="lesson" data-part="{part(i)}" data-id="{i}">
<a class="read" href="{route(i)}"><span class="number">{i:02}</span>
<span class="info"><b>{title}</b><small>{summary}</small></span></a>
<span class="time">{ic("clock")}{duration}</span>
<a class="try" href="{route(i, "practice")}" aria-label="第 {i:02} 章在线练习">{ic("play")}练习</a>
</div>""")
    body = f"""<main id="main">
<section class="hero"><div class="shell hero-in">
<div class="pitch">
<div class="eyebrow"><i></i> LLM EVALUATION</div>
<h1>从零开始学习<br><em>大模型评测</em></h1>
<p>从 8 道盲评题开始，读懂榜单、设计评测集，<br class="wide">独立完成一份经得起复核的评测报告。</p>
<div class="actions">
<a id="begin" class="primary" href="{route(0)}"><span>开始学习</span>{ic("arrow")}</a>
<a class="secondary" id="demo" href="{route(0, "practice")}">{ic("play")}在线练习</a>
</div></div>
<img id="art" src="assets/book.svg" width="566" height="336" alt="评测手册上竖立着四根彩色成绩柱">
</div></section>
<section class="shell catalog" id="catalog">
<div class="section-heading"><h2>课程目录</h2><span>5 篇 · 21 章 · 66.5 小时 · 全程免费</span>{progress()}</div>
<div class="library"><div class="filters" role="group" aria-label="按篇筛选">{"".join(filters)}</div>
<div class="lessons">{"".join(rows)}</div></div>
<p class="notice" id="save-note">在章末标记完成，进度仅保存在当前浏览器。练习可直接作答，请在离开前导出记录。</p>
</section></main>"""
    return frame("", "从零开始学习大模型评测", body)


def outline(prefix, number):
    result = []
    for i, (title, _, _) in enumerate(CHAPTERS):
        if i == 0 or i % 4 == 1:
            label = "" if not i else f"第{'一二三四五'[part(i) - 1]}篇 · "
            result.append(f"<b>{label}{PARTS[part(i)]}</b>")
        current = ' aria-current="page"' if i == number else ""
        result.append(
            f'<a data-id="{i}" href="{prefix}{route(i)}"{current}><span>{i:02}</span>{title}</a>'
        )
    return (
        f'<aside id="outline" aria-label="章节目录"><div class="outline-head">课程目录'
        f'<button id="hide-list" aria-label="收起目录">{ic("x")}</button></div>'
        f"{progress()}<nav>{''.join(result)}</nav></aside>"
    )


def online_text(source):
    # Instructions for the offline package remain available in the repository.
    return (
        source.replace("**离线练习页**　下载或双击", "**在线练习**　打开")
        .replace("离线实验](practice.html)", "在线实验](practice.html)")
        .replace("离线练习](", "在线练习](")
        .replace("离线互动](", "在线互动](")
        .replace("离线工作纸](", "在线工作纸](")
        .replace("双击 [practice.html]", "打开 [在线练习]")
        .replace("离线页点击", "练习页点击")
    )


def article(path, source, tracked, index):
    prefix = "../" * target(path).count("/")
    folder, _, rest = path.partition("/")
    num = None
    if folder in SECTIONS and rest.split("/")[0] in FOLDERS:
        num = FOLDERS.index(rest.split("/")[0])
    core = num is not None and path.endswith(FOLDERS[num] + "/README.md")
    doc = BeautifulSoup(MD.render(online_text(source)), "html.parser")
    title = doc.h1.get_text(strip=True)
    if core and folder == "docs":
        title = re.sub(r"^第 \d+ 章\s*", "", title)
        if doc.p and doc.p.a:
            doc.p.decompose()
        last = doc.find_all("p")[-1]
        if last.a and last.get_text().startswith(("开始实战", "去做本章实验")):
            last.decompose()
    doc.h1.decompose()
    for tag, attr in (("a", "href"), ("img", "src")):
        for el in doc.find_all(tag):
            if el.has_attr(attr):
                el[attr] = link(path, el[attr], tracked)
    toc = []
    for n, h in enumerate(doc.find_all("h2")):
        h["id"] = f"section-{n + 1}"
        heading = h.get_text(" ", strip=True)
        if re.search(r"　\d+ 分钟$", heading):
            label, duration = heading.rsplit("　", 1)
            h.clear()
            h.append(label)
            duration_tag = doc.new_tag("small")
            duration_tag.string = duration
            h.append(duration_tag)
            heading = label
        toc.append(f'<a href="#{h["id"]}">{escape(heading)}</a>')
    for table in doc.find_all("table"):
        table.wrap(doc.new_tag("div", attrs={"class": "table", "tabindex": "0"}))
    if core and folder == "docs":
        preview = " ".join(
            p.get_text(" ", strip=True) for p in doc.find_all(["p", "h2", "h3", "li"])
        )
        index.append([num, title, route(num), preview])
    elif path in {
        "docs/glossary/README.md",
        "projects/part5.md",
        "docs/start-here.md",
        "docs/paths/README.md",
        "references/README.md",
        "LICENSES/README.md",
    }:
        index.append([None, title, target(path), doc.get_text(" ", strip=True)])
    label = "学习资料"
    tabs = tail = ""
    if num is not None:
        label = f"{PARTS[part(num)]}　/　第 {num:02} 章　·　{CHAPTERS[num][2]}"
        for area, name in SECTIONS.items():
            active = ' aria-current="page"' if core and folder == area else ""
            tabs += f'<a {active} href="{prefix}{route(num, area)}">{name}</a>'
        tabs = f'<div class="tabs">{tabs}<a class="practice" href="{prefix}{route(num, "practice")}">{ic("play")}在线练习</a></div>'
        prev = (
            f'<a href="{prefix}{route(num - 1)}">{ic("left")}上一章</a>'
            if num
            else f'<a href="{prefix}index.html#catalog">课程目录</a>'
        )
        nxt = (
            f'<a href="{prefix}{route(num + 1)}">下一章{ic("arrow")}</a>'
            if num < 20
            else f'<a href="{prefix}projects/part5.html">毕业项目{ic("arrow")}</a>'
        )
        tail = (
            f'<div class="pager">{prev}<button id="mark">{ic("check")}<span>标记完成</span></button>{nxt}</div>'
            '<p id="save-note" class="notice">进度仅在当前浏览器保存。练习答案请在练习页导出。</p>'
        )
    body = f"""<div class="book-shell">{outline(prefix, num)}
<main id="main" class="reader">
<div class="crumb"><button id="show-list" aria-label="查看章节目录">{ic("menu")}目录</button>{label}</div>
<h1>{escape(title)}</h1>{tabs}
<article>{doc}</article>{tail}</main>
<aside class="toc">{"<b>本页内容</b>" + "".join(toc) if toc else ""}<a href="#main">返回顶部 ↑</a></aside>
</div>"""
    return frame(prefix, title, body, num)


def practice(i):
    path = route(i, "practice")
    source = (ROOT / path).read_text(encoding="utf8")
    style = (HERE / "practice.css").read_text(encoding="utf8")
    top = f"""<header class="online"><div>
<a class="eb-home" href="../../index.html#catalog">{ic("grid")}<b>Easy-Bench</b></a>
<span>第 {i:02} 章</span>
<a href="../../{route(i)}" target="_blank" rel="noopener">教材 {ic("external")}</a>
<a href="../../{route(i, "labs")}" target="_blank" rel="noopener">手册 {ic("external")}</a>
<a href="../../{route(i, "solutions")}" target="_blank" rel="noopener">解析 {ic("external")}</a>
</div></header>"""
    html, count = re.subn(r"<header>.*?</header>", top, source, count=1, flags=re.S)
    if count != 1:
        raise ValueError(path)
    # Keep answers in this tab when readers look up redistribution terms.
    html = html.replace(
        "</footer>",
        '<a class="terms" href="../../LICENSES/" target="_blank" rel="noopener">'
        '署名示例与许可原文（新窗口）</a></footer>',
        1,
    )
    html = html.replace("</head>", f"<style>{style}</style></head>", 1)
    return html.replace("离线练习 · 开始评分", "在线练习 · 开始评分").replace(
        "离线实验　·　教学模拟", "在线练习　·　教学模拟"
    )


def material(key, blob):
    """Render public evidence without requiring a spreadsheet application."""
    prefix = "../" * key.count("/")
    name = escape(PurePosixPath(key).name)
    text = blob.decode("utf-8-sig")
    if key.endswith(".csv"):
        rows = csv.reader(io.StringIO(text, newline=""))
        headers = "".join(f'<th scope="col">{escape(v)}</th>' for v in next(rows))
        body_rows = []
        for row in rows:
            cells = "".join(f"<td>{escape(cell)}</td>" for cell in row)
            body_rows.append(f"<tr>{cells}</tr>")
        content = (
            f"<p>共 {len(body_rows)} 条记录。宽表可左右滑动，换行与空格以原文件为准。</p>"
            f'<div class="table" tabindex="0"><table><thead><tr>{headers}</tr></thead>'
            f"<tbody>{''.join(body_rows)}</tbody></table></div>"
        )
    else:
        content = f"<pre><code>{escape(text)}</code></pre>"
    back = "index.html"
    for parent in PurePosixPath(key).parents:
        if (ROOT / parent / "README.md").is_file():
            back = target((parent / "README.md").as_posix())
            break
    main = f"""<main id="main" class="shell reader evidence">
<div class="crumb"><a href="{prefix}{back}">← 返回材料说明</a></div>
<h1>{name}</h1><article><a href="{name}" download>下载原文件</a>{content}</article></main>"""
    return frame(prefix, name, main)


def art():
    # Preserve the original vector drawing, while laying out the book title as live HTML.
    original = (ROOT / "docs/assets/easy-bench.svg").read_text(encoding="utf8")
    drawing = original[original.index('<path d="M635 219') :]
    defs = original[original.index('<pattern id="dots"') : original.index("</defs>")]
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="594 0 566 336"><defs>'
        + defs
        + "</defs>"
        + drawing
    )


def files():
    tracked = set(
        subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
        .decode()
        .strip("\0")
        .split("\0")
    )
    index = []
    yield ".nojekyll", b""
    yield "index.html", home().encode()
    yield "assets/book.svg", art().encode()
    for key in LICENSE_TEXTS:
        if key not in tracked:
            raise ValueError(f"许可原文未纳入版本控制 {key}")
        yield key, (ROOT / key).read_bytes()
    for name in ["mark.svg", "ui.js", "site.css"]:
        yield "assets/" + name, (HERE / name).read_text(encoding="utf8").encode()
    for key in sorted(tracked):
        path = PurePosixPath(key)
        if key not in EXTRA and path.parts[0] not in MATERIALS:
            continue
        if path.suffix == ".md":
            output = article(
                key, (ROOT / key).read_text(encoding="utf8"), tracked, index
            )
            yield target(key), output.encode()
        elif path.suffix in {".csv", ".json", ".jsonl", ".svg"} and not key.startswith(
            "docs/assets/"
        ):
            blob = (ROOT / key).read_bytes()
            yield key, blob
            if path.suffix != ".svg":
                yield key + ".html", material(key, blob).encode()
    for i in range(21):
        yield route(i, "practice"), practice(i).encode()
    yield (
        "assets/search.json",
        json.dumps(index, ensure_ascii=False, separators=(",", ":")).encode(),
    )


def check(output):
    html = {
        key: BeautifulSoup(blob, "html.parser")
        for key, blob in output.items()
        if key.endswith(".html")
    }
    for path, doc in html.items():
        if not doc.h1 or not doc.title:
            raise ValueError(path)
        for tag in doc.select("[href], [src]"):
            ref = tag.get("href", tag.get("src"))
            dest = urlsplit(ref)
            if dest.scheme == "https":
                continue
            key = (
                posixpath.normpath(posixpath.join(posixpath.dirname(path), dest.path))
                if dest.path
                else path
            )
            if dest.path.endswith("/"):
                key += "/index.html" if key != "." else ""
                if key == ".":
                    key = "index.html"
            if key not in output or (
                dest.fragment and not html[key].find(id=dest.fragment)
            ):
                raise ValueError((path, ref, key))
    print(len(html), "HTML pages,", len(output), "files. All internal links verified.")


def build(folder):
    if folder.exists() and any(folder.iterdir()):
        raise ValueError("请使用新的空输出目录，已有文件不会被覆盖。")
    output = dict(files())
    check(output)
    for key, blob in output.items():
        dst = folder / key
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(blob)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    build(parser.parse_args().destination)
