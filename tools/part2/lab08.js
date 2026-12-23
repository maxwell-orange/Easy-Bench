show("在内存里重放第 04 章的 24 道题。查看请求、末次响应、评分路径与最终决策。",`
<div class="layout"><article>
<h2>01　选择回放条件</h2>
<div class="columns"><label>评分规则<select id="policy"><option value="strict-v1">严格格式 · v1</option><option value="relaxed-demo">宽松格式 · 反例</option></select></label>
<label>故障注入<select id="fault"><option value="">无故障</option><option value="duplicate">重复请求编号</option><option value="missing">缺少响应记录</option><option value="invalid">异常人工分值</option><option value="config">配置错误</option></select></label></div>
<div class="actions"><button id="run" class="primary">执行回放</button><button id="reset">恢复默认条件</button></div>
<p role="alert" class="alert" id="error"></p>
<div id="result" hidden><div class="cards" id="cards"></div><p class="call" id="decision"></p>
<div class="actions"><button id="save">导出判断表 CSV</button><button id="inspect">查看格式题 Q08</button></div></div>
</article><aside><h3>回放协议</h3>
<p>一题两套配置。限流、超时未返回可用输出时允许重试一次。没有新请求时按最后状态结算。</p>
<p>仅 F08 用字符规则。其他题读人工标签。最终失败计 0 分，严重错误单列。</p>
<p>改变评分器不会获得新回答。故障只改当前页面的副本。</p></aside></div>
<article id="detail" hidden><h2>02　沿题号找原因</h2>
<div class="columns"><label>题号<select id="case"></select></label><label>候选<select id="candidate"><option>A</option><option>B</option></select></label></div>
<div class="panel" id="log"></div>
<details><summary>怎样在 Python 里验证？</summary>执行本章 run.py，使用相同评分规则，逐题对照 judgments.csv。命令行还会保存配置、请求和摘要，并支持断点恢复。</details>
</article>`);
for(const q of data.cases)$("case").add(new Option(q.case_id+" · "+q.slice,q.case_id));
let scores=[];
function clearResults(){
  $("error").textContent="";$("result").hidden=$("detail").hidden=true;scores=[];
}
function inspect(){
  const id=$("case").value, model=$("candidate").value;
  const q=data.cases.find(r=>r.case_id===id);
  const log=data.history.filter(r=>r.case_id===id&&r.candidate===model).sort((a,b)=>a.attempt-b.attempt);
  const result=scores.find(r=>r.case_id===id&&r.candidate===model);
  $("log").textContent=[id+" · "+q.family_id+" · "+q.request,
    ...log.map(r=>"请求 "+r.attempt+"　"+r.status+"　"+(r.output||"无可用回答")),
    "接受条件　"+q.acceptance,
    "评分路径　"+result.route+"　得分 "+result.score+"　严重标记 "+result.critical,
    "记录　"+result.note].join("\n");
}
function replay(){
  const history=data.history.map(r=>({...r})),cfg={...data.cfg};
  switch($("fault").value){
    case "duplicate":history.push({...history[0]});break;
    case "missing":history.pop();break;
    case "invalid":history[0].manual="2";break;
    case "config":cfg.mode="unknown";break;
  }
  if(cfg.mode!=="offline-replay")throw Error("配置与离线回放协议不符。请先检查 mode。");
  const ids=new Set();
  for(const row of history){
    const key=[row.case_id,row.candidate,row.attempt].join("/");
    if(ids.has(key))throw Error(key+" 请求编号重复，无法判断哪条有效。");
    ids.add(key);
    if(!["","0","1"].includes(row.manual))throw Error(key+" 人工分值异常，检查评分口径。");
  }
  const result=[];
  for(const q of data.cases){
    for(const model of cfg.candidates){
      const group=history.filter(r=>r.case_id===q.case_id&&r.candidate===model).sort((a,b)=>a.attempt-b.attempt);
      const row=group.at(-1);
      if(!row)throw Error(q.case_id+"/"+model+" 缺失响应记录。先找日志，不能默认为 0。");
      if(group.length>cfg.max_attempts||group.some((r,i)=>r.attempt!==String(i+1)||(i&&!cfg.retry_on.includes(group[i-1].status))))
        throw Error(q.case_id+"/"+model+" 尝试编号不连续或重试条件不符。");
      let route,score;
      if(row.status!=="ok"){route="failure";score=0}
      else if(q.family_id==="F08"){
        route=$("policy").value;
        const text=route==="strict-v1"?row.output:row.output.replace(/。$/,"").replace(/天$/,"").trim();
        score=Number(text===q.reference);
      }else{route="manual";score=Number(row.manual)}
      result.push({case_id:q.case_id,family_id:q.family_id,split:data.splits.find(r=>r.case_id===q.case_id).split,
        candidate:model,attempts:group.length,status:row.status,route,score,critical:row.critical,note:row.note});
    }
  }
  return result;
}
$("run").onclick=()=>{
  clearResults();
  try{scores=replay()}catch(e){$("error").textContent=e.message+" 本轮未生成成绩。";return}
  const stats=data.cfg.candidates.map(model=>{
    const rows=scores.filter(r=>r.candidate===model);
    return [model+" 通过",rows.reduce((s,r)=>s+r.score,0)+" / "+rows.length,"实际请求 "+rows.reduce((s,r)=>s+r.attempts,0)+" 次"];
  });
  tiles("cards",stats);
  const bad=scores.filter(r=>+r.critical).map(r=>r.candidate+" · "+r.case_id);
  $("decision").textContent="暂缓替换。严重错误出现在 "+bad.join("、")+"。"+
    ($("policy").value==="strict-v1"?"可查看 Q08 后切换规则复算。":"宽松规则移除了标点或单位，分数上涨不代表系统进步。");
  $("result").hidden=$("detail").hidden=false;inspect();
};
$("policy").onchange=$("fault").onchange=clearResults;
$("case").onchange=$("candidate").onchange=inspect;
$("inspect").onclick=()=>{$("case").value="Q08";inspect();$("detail").scrollIntoView()};
$("reset").onclick=()=>{$("policy").selectedIndex=$("fault").selectedIndex=0;clearResults()};
$("save").onclick=()=>csv("judgments.csv",scores);
