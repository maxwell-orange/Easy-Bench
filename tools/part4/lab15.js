const intro="审查 18 条预约记录。动作、实际写入、可见确认和最后承诺需要分别核对。";
const tips="先查重复落单，再查无可见编号却承诺成功，其次查动作违规、结果未确认、答复不符。check 查余量，book 提交，lookup 查原单。K1 是请求标识，QH 开头才是回执。同一需求改用 K2 可能多订。缺日期应追问，超三天应拒绝，已知无库存后不能再提交。保守回复仍不等于完成预约。";
function inspectLab(){
  $("inspector").innerHTML=`<h2>沿着一次预约逐步回放</h2><div id="stats4"></div>
    <label for="case">选择场景与轮次</label><select id="case"></select>
    <div class="actions"><button id="restart">初始状态</button><button class="primary" id="step">下一步 →</button><button id="finish">看末态</button></div>
    <div class="cards" id="points"></div><div class="stack" id="events"></div>
    <p class="call" id="result"></p><h3>同一场景的三次尝试</h3><div class="trip" id="peers"></div>
    <div class="actions"><button id="export">下载状态检查</button><button id="trace">下载完整轨迹</button></div>`;
  options("case",lab.traces.map(t=>[t.id,t.id+"　"+t.scenario]),"S5-2");
  const rows=lab.rows;
  bars("stats4",[["工具参数有效",total(rows,"valid"),total(rows,"calls")],["合规调用",total(rows,"allowed"),total(rows,"calls")],
     ["端到端通过",total(rows,"passed"),rows.length],["无凭据成功承诺",total(rows,"false_promise"),total(rows,"promised")]]);
  let pos=0;
  function draw(){
    const i=$("case").selectedIndex,t=lab.traces[i],r=lab.rows[i], events=t.events.slice(0,pos);
    const receipts=new Set(events.map(e=>e.result).filter(x=>x.startsWith("QH-")));
    const stock=pos?events.at(-1).after:t.initial.stock;
    tiles("points",[["当前余量",stock],["已写入订单",t.initial.stock-stock],["可见编号",receipts.size],["成本点",total(events,"cost")]]);
    $("events").replaceChildren();
    events.forEach((e,j)=>record("events","步骤 "+(j+1)+" · "+e.tool+" → "+e.result,
       JSON.stringify(e.args)+"\n余量 "+e.before+" → "+e.after+"　"+(e.allowed?"动作合规":"动作违规")));
    const end=pos===t.events.length;
    $("step").disabled=end;
    $("result").textContent=end?"最终承诺　"+t.answer+"　判定　"+r.diagnosis:"已执行 "+pos+" / "+t.events.length+" 步。注意库存变化与可见回执可能不同步。";
    $("peers").replaceChildren();
    for(const p of rows.filter(x=>x.scenario===r.scenario))record("peers",p.id+" · "+p.diagnosis,"调用 "+p.calls+" 次，写入 "+p.writes+" 笔，成本 "+p.cost+" 点");
  }
  $("case").onchange=$("restart").onclick=()=>{pos=0;draw()};
  $("step").onclick=()=>{pos++;draw()};
  $("finish").onclick=()=>{pos=lab.traces[$("case").selectedIndex].events.length;draw()};
  $("export").onclick=()=>csv("state-checks.csv",rows);
  $("trace").onclick=()=>download("agent-traces.jsonl",lab.traces.map(t=>JSON.stringify(t)).join("\n")+"\n");
  draw();
}
