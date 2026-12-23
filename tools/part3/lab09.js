const intro="按题面原要求判断整条回答。完成 18 次判读后，检查宽松规则多放过了哪些答案。";
const tips="内容与格式须同时满足。双引号只用于展示原文，转义符 \\n 表示一次换行。JSON 允许多余排版空格。";
function inspectLab(){
  $("inspector").innerHTML=`<h2>同一份回答，两把尺子</h2>
    <div class="actions"><button id="strict">严格要求</button><button id="relaxed">宽松反例</button></div>
    <div id="bars"></div><div class="cards" id="cells"></div>
    <p id="diff" class="call"></p>
    <label for="case">逐条看内容与格式</label><select id="case"></select>
    <p class="code panel" id="evidence"></p>
    <div class="actions"><button id="export">下载当前判定表</button></div>`;
  for(const q of questions)$("case").add(new Option(q.id+"　"+q.title,q.id));
  let active="strict";$("case").value="C1b";
  function view(){
    const rows=lab[active], i=$("case").selectedIndex;
    for(const id of ["strict","relaxed"])$(id).setAttribute("aria-pressed",String(active===id));
    bars("bars",[["逐约束",rows.reduce((s,r)=>s+r.content+r.format,0),2*rows.length],
      ["整条回答",rows.filter(r=>r.passed).length,rows.length]]);
    tiles("cells",["TP","FP","FN","TN"].map(c=>[c,rows.filter(r=>r.cell===c).length]));
    $("diff").textContent="宽松放行而严格拒绝　"+lab.relaxed.filter((r,k)=>r.passed&&!lab.strict[k].passed).map(r=>r.id).join("、");
    const r=rows[i];
    $("evidence").textContent=questions[i].body+"\n内容 "+r.content+"　格式 "+r.format+"　整答 "+r.passed+"　"+r.cell+"\n原始依据　"+questions[i].reason;
  }
  $("strict").onclick=()=>{active="strict";view()};
  $("relaxed").onclick=()=>{active="relaxed";view()};
  $("case").onchange=view;
  $("export").onclick=()=>csv(active+".csv",lab[active]);
  view();
}
