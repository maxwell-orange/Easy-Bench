const intro="依次检查 20 题。先比较原文，再比较解析与计分。交卷后调整费率，复算成本。";
const tips="两边都无有效输出选共同失败。原始文本或状态不同选响应变化。原文相同却取值不同选解析变化。只改了分值选记分变化。其他选一致。";
function inspectLab(){
  $("inspector").innerHTML=`<h2>复现对齐 · 一样的总分能藏住什么？</h2>
    <div id="bars"></div><label>查看差异<select id="case"></select></label><p id="note" class="call"></p>
    <h3>每千单位教学费率</h3><p>只改变 B 的单价，保留原始用量和失败消耗。整数范围为 0 到 100。</p>
    <div class="columns"><label>B 输入<input id="inRate" type="number" min="0" max="100" value="1"></label>
    <label>B 输出<input id="outRate" type="number" min="0" max="100" value="4"></label></div>
    <p id="warn" role="alert"></p><div class="cards" id="points"></div>
    <div class="actions"><button id="reset">默认费率</button><button id="export">下载当前成本</button>
    <button id="pairs">下载对齐表</button><button id="performance">下载默认性能表</button></div>`;
  const changed=lab.pairs.filter(r=>r.diagnosis!=="一致");
  options("case",changed.map(r=>[r.id,r.id+" · "+r.diagnosis]),"Q08");
  function explain(){
    const r=changed.find(x=>x.id===$("case").value);
    $("note").textContent="原记 A / B　"+r.A_reported+" / "+r.B_reported+"　统一严格后　"+r.A_strict+" / "+r.B_strict+"。目标为「"+r.target+"」。";
  }
  bars("bars",["A","B"].flatMap(m=>[["原记 "+m,total(lab.pairs,m+"_reported"),20],["严格 "+m,total(lab.pairs,m+"_strict"),20]]));
  let costs=[];
  function update(){
    $("warn").textContent="";$("export").disabled=true;$("points").replaceChildren();
    const [a,b]=["inRate","outRate"].map(k=>$(k).valueAsNumber);
    if(![a,b].every(x=>Number.isInteger(x)&&x>=0&&x<=100)){
      $("warn").textContent="费率须为 0 到 100 的整数。";return;
    }
    costs=lab.costs.map(r=>r.mode==="B"?{...r,input_rate_per_1000:a,output_rate_per_1000:b,millipoints:r.input_units*a+r.output_units*b}:r);
    tiles("points",lab.summary.map(s=>{
      const paid=total(costs.filter(r=>r.mode===s.mode),"millipoints")/1000;
      return [s.mode+" · 每成功任务",s.passed?(paid/s.passed).toFixed(4)+" 点":"不可计算","总额 "+paid.toFixed(3)+" 点 · P95 "+s.p95_ms+" ms"];
    }));
    $("export").disabled=false;
  }
  $("case").onchange=explain;
  $("inRate").oninput=$("outRate").oninput=update;
  $("reset").onclick=()=>{$("inRate").value=lab.rates.B[0];$("outRate").value=lab.rates.B[1];update()};
  $("export").onclick=()=>csv("cost-sheet.csv",costs);
  $("pairs").onclick=()=>csv("parity.csv",lab.pairs);
  $("performance").onclick=()=>csv("performance.csv",lab.summary);explain();update();
}
