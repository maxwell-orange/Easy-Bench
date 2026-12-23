(() => {
  "use strict";
  const $ = (s) => document.querySelector(s);
  const all = (s) => [...document.querySelectorAll(s)];
  const root = document.body.dataset.root;
  const chapter = Number(document.body.dataset.chapter);
  const key = "easy-bench:";
  const valid = n => Number.isInteger(n) && n >= 0 && n <= 20;
  function unavailable() {
    const note = $("#save-note");
    if (note) note.textContent = "浏览器未允许持久保存。关闭页面前，请自行记下章节，导出练习结果。";
  }
  function read(name) {
    try { return localStorage.getItem(key + name); }
    catch { unavailable(); return null; }
  }
  function write(name, value) {
    try { localStorage.setItem(key + name, value); }
    catch { unavailable(); }
  }
  $("#theme").onclick = () => {
    const page = document.documentElement;
    page.dataset.theme = page.dataset.theme === "dark" ? "light" : "dark";
    write("theme", page.dataset.theme);
  };

  const done = new Set();
  function refresh() {
    all("[data-id]").forEach(row => row.classList.toggle("done", done.has(+row.dataset.id)));
    all("progress").forEach(el => el.value = done.size);
    all("[data-count]").forEach(el => el.textContent = done.size);
    if ($("#mark")) {
      $("#mark").setAttribute("aria-pressed", done.has(chapter));
      $("#mark span").textContent = done.has(chapter) ? "已完成" : "标记完成";
    }
    const last = Number(read("last") ?? -1);
    if ($("#begin") && valid(last)) {
      const item = $('.lesson[data-id="' + last + '"]');
      $("#begin").href = item.querySelector(".read").href;
      $("#begin span").textContent = "继续第 " + String(last).padStart(2, "0") + " 章";
      $("#demo").href = item.querySelector(".try").href;
    }
  }
  function load() {
    done.clear();
    for (let n=0; n<=20; n++) if (read("done:" + n)==="1") done.add(n);
    refresh();
  }
  if (valid(chapter)) write("last", chapter);
  load();
  window.addEventListener("pageshow", load);
  window.addEventListener("storage", load);
  if ($("#mark")) $("#mark").onclick = () => {
    if (done.has(chapter)) done.delete(chapter); else done.add(chapter);
    write("done:" + chapter, done.has(chapter) ? "1" : "0");
    refresh();
  };

  const filters = all("[data-filter]");
  filters.forEach(btn => btn.onclick = () => {
    filters.forEach(item => item.setAttribute("aria-pressed", item===btn));
    all(".lesson").forEach(el => el.hidden = btn.dataset.filter !== "-1" && btn.dataset.filter !== el.dataset.part);
    btn.scrollIntoView({block:"nearest",inline:"nearest"});
    if ($("#catalog").getBoundingClientRect().top < 0) $("#catalog").scrollIntoView();
  });

  const drawer = $("#outline");
  function revealCurrent() {
    const current = $("#outline a[aria-current]");
    if (current) {
      const nav = current.closest("nav");
      nav.scrollTop += current.getBoundingClientRect().top - nav.getBoundingClientRect().top - nav.clientHeight/2;
    }
  }
  function closeList() {
    if (drawer?.classList.contains("visible")) {
      drawer.classList.remove("visible");
      document.querySelectorAll("body > header, #main, footer").forEach(el => el.inert = false);
      $("#show-list").focus({preventScroll:true});
    }
  }
  if (drawer) {
    revealCurrent();
    $("#show-list").onclick = () => {
      drawer.classList.add("visible");
      document.querySelectorAll("body > header, #main, footer").forEach(el => el.inert = true);
      revealCurrent();
      $("#hide-list").focus();
    };
    $("#hide-list").onclick = closeList;
    matchMedia("(min-width:941px)").addEventListener("change", closeList);
    document.addEventListener("click", e => {
      if (!drawer.contains(e.target) && !e.target.closest("#show-list")) closeList();
    });
    const headings = all("article h2[id]");
    function scrollSection() {
      const current = headings.filter(el => el.getBoundingClientRect().top <= 180).pop() || headings[0];
      all(".toc a").forEach(link => link.toggleAttribute("aria-current", link.hash === "#" + current?.id));
    }
    window.addEventListener("scroll", scrollSection, {passive:true});
    scrollSection();
  }
  $("#mobile-nav").onclick = () => $("#mobile").showModal();
  all("dialog").forEach(dialog => {
    dialog.onclick = e => {
      if (e.target === dialog || e.target.closest("[data-close],a")) dialog.close();
    };
  });

  const finder = $("#finder"), field = $("#finder input"), results = $("#matches");
  let catalog;
  function display() {
    if (!catalog) return;
    results.replaceChildren();
    const q = field.value.trim().toLowerCase();
    const candidates = [];
    for (const [num,title,url,body] of catalog) {
      const label = (num === null ? "" : String(num).padStart(2, "0") + "　") + title;
      const at = body.toLowerCase().indexOf(q);
      const direct = label.toLowerCase().includes(q);
      if (!direct && at < 0) continue;
      candidates.push({label, url, direct, desc: body.slice(Math.max(0,at-16),Math.max(at,0)+48)});
    }
    candidates.sort((a,b) => Number(b.direct)-Number(a.direct));
    for (const hit of candidates) {
      const link = document.createElement("a");
      link.href = root + hit.url;
      link.textContent = hit.label;
      if (q && !hit.direct) {
        const context = document.createElement("small");
        context.textContent = hit.desc;
        link.append(context);
      }
      results.append(link);
    }
    if (!candidates.length) results.innerHTML = "<p>没有找到相关内容，试试章节编号或更短的关键词。</p>";
    results.scrollTop = 0;
  }
  async function search() {
    finder.showModal();
    field.focus();
    field.select();
    if (!catalog) {
      results.innerHTML = "<p>正在加载课程索引…</p>";
      try {
        const res = await fetch(root + "assets/search.json");
        if (!res.ok) throw new Error("index");
        catalog = await res.json();
      } catch {
        results.innerHTML = "<p>搜索索引未能加载。请检查连接后重试，或直接浏览课程目录。</p>";
        return;
      }
    }
    display();
  }
  $(".open-search").onclick = search;
  field.oninput = display;
  finder.addEventListener("keydown", e => {
    const links = [...results.querySelectorAll("a")];
    if (!links.length) return;
    const i = links.indexOf(document.activeElement);
    if (e.key === "Enter" && document.activeElement === field) links[0].click();
    if (["ArrowUp","ArrowDown"].includes(e.key)) {
      e.preventDefault();
      (links[i+(e.key==="ArrowDown"?1:-1)] || field).focus();
    }
  });
  document.addEventListener("keydown", e => {
    if (e.key === "Escape") closeList();
    if (e.key === "/" && !$("dialog[open]") && !e.ctrlKey && !e.metaKey && !e.altKey) {
      e.preventDefault();
      closeList();
      search();
    }
  });
})();
