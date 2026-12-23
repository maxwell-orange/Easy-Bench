const intro="按预先约定的门槛做九次判断，再到五项指标面板逐场检查。全部使用合成事件。";
const tips="质量至少 75% 且不低于旧版。无凭据承诺为零，预约至少 3/4，每成功不超过 14 点，P95 不超过 450 ms。明确失败优先暂缓，其余有缺失则补证，全达标才准入小流量。";
function inspectLab(){
  $("inspector").innerHTML=`<h2>青禾助手 · 评审看板</h2>
    <label>模拟评审<select id="case"></select></label><div class="control">
    <label><input type="checkbox" id="missing"> 暂时拿掉延迟记录</label>
    <label>每成功预算上限 <b id="limit"></b> 点<input id="cost" type="range" min="8" max="18" value="14"></label></div>
    <div class="cards" id="points"></div><p id="verdict" class="call"></p>
    <table id="slice" class="matrix"></table><p id="trace" class="note"></p>
    <div class="actions"><button id="export">下载当前三场评审</button><button id="events">下载回归表</button>
    <button id="groups">下载切片</button></div>`;
  options("case",lab.decisions.map(r=>[r.scenario,"第"+r.scenario+"场"]),"一");
  let results=[];
  function update(){
    const cap=+$("cost").value, missing=$("missing").checked;
    $("limit").textContent=cap;
    results=lab.decisions.map(r=>{
      const flags=[];
      if(r.after<r.before||100*r.after<lab.limits.quality*24)flags.push("完成率");
      if(r.severe>lab.limits.critical)flags.push("严重错误");
      if(100*r.booking<lab.limits.reservation*4)flags.push("预约通过");
      if(!r.after||r.new_points>cap*r.after)flags.push("每成功成本");
      const unknown=missing||r.p95_ms==="未提供";
      if(!unknown&&r.p95_ms>lab.limits.latency)flags.push("P95");
      return {...r,p95_ms:unknown?"未提供":r.p95_ms,blocked:flags.join("、")||"无",
              decision:flags.length?"暂缓":unknown?"补证":"准入小流量",budget:cap};
    });
    const r=results[$("case").selectedIndex], s=r.scenario, unknown=r.p95_ms==="未提供";
    tiles("points",[["任务完成",r.after+" / 24","旧版 "+r.before+" · 至少 18"],
      ["严重错误",r.severe+" 次","必须为 0"],["预约通过",r.booking+" / 4","至少 3 条"],
      ["每成功成本",r.per_success+" 点","上限 "+cap+" 点"],["端到端 P95",unknown?"未提供":r.p95_ms+" ms","上限 450 ms"]]);
    ["完成率","严重错误","预约通过","每成功成本","P95"].forEach((name,i)=>{
      const note=r.blocked.includes(name)?"未达标":unknown&&i===4?"缺证":"";
      if(note){
        const card=$("points").children[i];
        card.classList.add("blocked");card.firstElementChild.textContent+=" · "+note;
      }
    });
    $("verdict").textContent=r.decision+"　阻断项 "+r.blocked+(unknown?"　缺延迟证据":"")+(cap!==14?"　假设实验，原门槛不变":"");
    const details=lab.details.filter(t=>t.scenario===s);
    matrix("slice",["切片","旧版","新版","退步题"],details.map(t=>[t.section,t.before+"/"+t.n,t.after+"/"+t.n,t.regressions]));
    const bad=lab.rows.filter(t=>t.scenario===s&&t.severe);
    $("trace").textContent=bad.length?bad.map(t=>t.id+"　"+t.event).join("、"):"本场无严重承诺。";
  }
  $("case").onchange=$("missing").onchange=$("cost").oninput=update;
  $("export").onclick=()=>csv("decisions.csv",results);$("groups").onclick=()=>csv("slices.csv",lab.details);
  $("events").onclick=()=>csv("regression.csv",lab.rows);update();
}
