const intro="审核八条题库维护意见，交卷后试跑三种固定规则，找出它们共同漏掉的请求。";
const tips="题面与证据都清楚就保留。关键信息缺失时退回修题。已用来调试的题转为回归，明确过期的政策退役旧版。";
function inspectLab(){
  $("inspector").innerHTML=`<h2>Qinghe-Eval v0.1 · 三条基线</h2>
    <label>查看范围<select id="scope"></select></label><div id="bars"></div>
    <p class="call" id="scopeNote"></p>
    <label>抽查题号<select id="case"></select></label><div class="stack" id="examples"></div>
    <div class="actions"><button id="export">下载 72 条结果</button><button id="stats">下载逐题分析</button>
    <button id="summaryTable">下载汇总表</button></div>`;
  const scopes=Array.from(new Set(lab.summary.map(r=>r.scope)));
  options("scope",scopes.map(k=>[k,scopeName(k)]),"全部");
  function showCase(){
    const id=$("case").value, s=lab.samples.find(r=>r.case_id===id);
    $("examples").replaceChildren();
    record("examples",s.request,s.family_id+" · "+s.section+" · "+s.evidence_id+"　规范短答　"+s.reference);
    for(const r of lab.logs.filter(r=>r.id===id))record("examples",r.baseline+" · "+(r.correct?"通过":"未通过"),r.output);
  }
  function update(){
    const t=$("scope").value;
    bars("bars",lab.summary.filter(r=>r.scope===t).map(r=>[r.baseline,r.passed,r.n]));
    const ids=lab.samples.filter(r=>["全部",r.section,r.split].includes(t)).map(r=>r.case_id);
    options("case",ids.map(k=>[k,k]),ids.includes("Q05")?"Q05":ids[0]);
    const same=lab.stats.filter(r=>ids.includes(r.id)&&!r.passed);
    $("scopeNote").textContent="三条基线都没通过　"+(same.map(r=>r.id).join("、")||"无")+"。本次只匹配规范短答。";
    showCase();
  }
  $("scope").onchange=update;$("case").onchange=showCase;
  $("export").onclick=()=>csv("baseline-results.csv",lab.logs);
  $("stats").onclick=()=>csv("item-analysis.csv",lab.stats);
  $("summaryTable").onclick=()=>csv("summary.csv",lab.summary);update();
}
