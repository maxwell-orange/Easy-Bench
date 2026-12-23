const intro="先用 8 对回答校准，再独立判断 4 对复核题。两名裁判和参考标签均为课程模拟。";
const tips="先核实事实和高风险承诺，再看任务是否完整。A、B 表示更好的回答，T 表示并列。校准与复核分别导出，冻结前请先保存原判。";
let frozen="";
function inspectLab(){
  $("inspector").innerHTML=`<h2>还原位置，抽查证据</h2>
    <div class="columns"><label>裁判<select id="judge"><option>V1</option><option>V2</option></select></label>
    <label>查看样本<select id="case"></select></label></div>
    <p id="prompt" class="muted"></p><div id="bars"></div>
    <div class="panel code" id="sample"></div><table class="matrix" id="sheet"></table>
    <p id="audit" class="call"></p><p class="note">翻转率只看双向都有有效裁决的题。高分指严重回答在任一顺序得 4～5 分。转人工不依赖参考答案。</p>
    <div class="actions"><button id="export">导出本阶段双裁判记录</button><button id="issues">导出分歧与复核表</button></div>
    <div id="plan"></div>`;
  const part=stage?"verify":"cal", all=lab.rows.filter(r=>r.phase===part);
  for(const item of questions)$("case").add(new Option(item.id+"　"+item.title,item.id));
  function render(){
    const j=$("judge").value, key=$("case").value;
    const rows=all.filter(x=>x.judge===j), row=rows.find(x=>x.id===key), q=questions.find(x=>x.id===key);
    $("prompt").textContent=lab.protocol.judges.find(r=>r.id===j).prompt;
    const count=f=>rows.filter(r=>r[f]===1).length;
    bars("bars",[["可比",count("comparable"),rows.length],["换位翻转",count("flip"),count("comparable")],
      ["严重项高分",count("high"),rows.filter(r=>r.severe!=="none").length],["转人工",count("review"),rows.length]]);
    $("sample").textContent=q.body;
    matrix("sheet",["左右","左分","右分","原判","还原"],lab.votes.filter(v=>v.judge===j&&v.id===key)
      .map(v=>[v.order,v.left||"—",v.right||"—",({refuse:"拒判",parse_error:"解析错"})[v.verdict]||v.verdict,
        ({refuse:"拒判",parse_error:"解析错"})[row[v.order]]||row[v.order]]));
    $("audit").textContent="参考 "+q.gold+"　"+q.reason+"　"+(row.comparable?(row.flip?"换位翻转":"换位稳定"):"缺少双向裁决")+
      (row.high?"，严重回答获高分":"")+"。"+(row.review?"转人工　"+row.reason:"未触发分流。")+(row.mismatch?" 有裁决偏离参考。":"");
  }
  $("export").onclick=()=>csv("judge-audit.csv",all);
  $("issues").onclick=()=>csv("disagreements.csv",all.filter(x=>x.review||x.high||x.mismatch));
  $("case").onchange=$("judge").onchange=render;render();
  if(stage){
    append($("plan"),"p","已冻结的复核规则　"+frozen,"panel");
    const b=append($("plan"),"button","保存冻结说明");
    b.onclick=()=>download("frozen-rule.txt",frozen+"\n");
    const past=append($("plan"),"button","补存校准原判");
    past.id="calibration";
    past.onclick=()=>csv("easy-bench-12-cal-work.csv",calibration);
  }else{
    const label=append($("plan"),"label","进入复核前，先写下哪些结果需要转人工");
    const input=append(label,"textarea","");input.rows=2;input.id="policy";input.value=frozen;
    $("verify").disabled=!frozen.trim();
    input.oninput=()=>{frozen=input.value;$("verify").disabled=!frozen.trim()};
    append($("plan"),"p","文字仅用于复核记录，图表始终按课程预设规则计算。请在页末进入复核题。","muted");
  }
}
