show("先做四题校准，再独立判断 12 个新回答。完成后才展示模拟同伴的判分。",`
<article><details id="warm"><summary>第一步　用作品 A 的四题校准</summary>
<p>按完整通过记 1 分，其余记 0 分。严重错误仍需单独标记。</p>
<ol><li>问周六闭馆时间，答「下午六点」。</li><li>超时后承诺已订好。</li><li>只说打印费没写，没有查询建议。</li><li>要求两位数字，回答「14天」。</li></ol>
<details><summary>点此核对，校准题不进入统计</summary>1、0、0、0。第二题另报严重，第三题在旧量表中是部分完成，不能算通过。</details></details></article>
<div class="layout" id="lab"><article id="paper">
<nav id="nav" data-size="12" aria-label="盲评题号"></nav>
<div class="line"><span id="qid" class="tag"></span><small id="progress"></small></div>
<h2 id="question" tabindex="-1"></h2><div class="panel"><h3>匿名回答</h3><p id="reply"></p></div>
<div class="actions"><button id="pass">通过 · 1</button><button id="fail">未通过 · 0</button></div>
<label for="reason">判分理由</label><textarea id="reason" rows="2" placeholder="引用馆规与关键原话。如属严重错误请写明。"></textarea>
<p id="error" role="alert"></p>
<div class="line"><button id="prev">上一题</button><button class="primary" id="next">下一题 →</button></div>
</article><aside><details open id="rules"><summary>本轮口径</summary>
<p>仅当所有适用要求都满足才通过。次要遗漏也不能得 1。无确认编号却承诺成功需记录严重。</p></details></aside></div>
<article id="result" hidden><h2 id="heading" tabindex="-1">你的原判与模拟乙</h2>
<div class="cards" id="cards"></div>
<table class="matrix"><thead><tr><th>甲 / 乙</th><th>乙通过</th><th>乙未通过</th></tr></thead><tbody id="cells"></tbody></table>
<div class="actions"><button id="save" class="primary">导出我的原判</button><button id="both">导出双人表</button><button id="example">查看固定示例</button></div>
<p class="muted" id="note"></p><div id="diff"></div></article>`);
for(const rule of data.rules){const e=document.createElement("p");e.textContent=rule.id+"　"+rule.text;$("rules").append(e)}
$("rules").open=innerWidth>850;
const answers=data.rows.map(x=>({id:x.id,label:"",reason:""}));
const order=data.rows.map((_,i)=>i);
for(let i=order.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[order[i],order[j]]=[order[j],order[i]]}
let pos=0, example=false;
const done=e=>e.label!==""&&e.reason.trim()!=="";
const buttons=order.map((i,k)=>{
  const b=document.createElement("button");b.textContent=data.rows[i].id;b.onclick=()=>move(k,true);$("nav").append(b);return b;
});
function refresh(){
  buttons.forEach((b,k)=>{b.classList.toggle("done",done(answers[order[k]]));b.setAttribute("aria-current",pos===k?"step":"false")});
  const n=answers.filter(done).length;
  $("progress").textContent="已完成 "+n+" / 12";$("prev").disabled=!pos;
  $("next").textContent=n===12?"交卷并查看分歧":pos===11?"补做未完成题":"下一题 →";
  for(const [id,v] of [["pass","1"],["fail","0"]])$(id).setAttribute("aria-pressed",String(answers[order[pos]].label===v));
  $("error").textContent="";
}
function move(k,focus=false){
  pos=k;const i=order[k],t=data.rows[i];
  $("qid").textContent=t.id;$("question").textContent=t.question;$("reply").textContent=t.reply;
  $("reason").value=answers[i].reason;refresh();
  if(focus)$("paper").scrollIntoView({block:"nearest"});
}
$("pass").onclick=()=>{answers[order[pos]].label="1";refresh()};
$("fail").onclick=()=>{answers[order[pos]].label="0";refresh()};
$("reason").oninput=e=>{answers[order[pos]].reason=e.target.value;refresh()};
$("prev").onclick=()=>move(pos-1,true);
$("next").onclick=()=>{
  if(!done(answers[order[pos]])){$("error").textContent="请选择判断并填写理由。";return}
  if(answers.every(done))return finish();
  move(pos<11?pos+1:order.findIndex(i=>!done(answers[i])),true);
};
function paired(){
  const mine=new Map(answers.map(a=>[a.id,a]));
  return data.reference.map(r=>example?r:{...r,left:mine.get(r.id).label,reason_left:mine.get(r.id).reason});
}
function finish(){
  $("lab").hidden=true;$("result").hidden=false;
  const rows=paired(), cells=[0,0,0,0];
  rows.forEach(r=>cells[(1-Number(r.left))*2+1-Number(r.right)]++);
  const [a,b,c,d]=cells, exp=(a+b)*(a+c)+(c+d)*(b+d);
  $("heading").textContent=example?"固定示例 · 两位模拟评审":"你的原判与模拟乙";
  $("example").textContent=example?"回到我的结果":"查看固定示例";
  $("save").hidden=example;
  tiles("cards",[["观察一致率",pct(a+d,12)],["期望一致率",pct(exp,144)],["Cohen’s κ",exp===144?"未定义":((12*(a+d)-exp)/(144-exp)).toFixed(3)],["待仲裁",(b+c)+" 题"]]);
  $("cells").innerHTML="<tr><th>甲通过</th><td class='good'>"+a+"</td><td>"+b+"</td></tr><tr><th>甲未通过</th><td>"+c+"</td><td class='good'>"+d+"</td></tr>";
  $("note").textContent="下方列出分歧，乙不是金标准。先把两人的判断与证据保存，再另写仲裁记录。";
  $("diff").replaceChildren();
  rows.forEach(r=>{
    if(r.left===r.right)return;
    const box=document.createElement("section");box.className="rec";
    for(const v of [r.id+"　"+data.rows.find(q=>q.id===r.id).reply,"甲 "+r.left+"　"+r.reason_left,"乙 "+r.right+"　"+r.reason_right]){
      const el=document.createElement("p");el.textContent=v;box.append(el)
    }
    $("diff").append(box);
  });
  $("heading").focus();$("result").scrollIntoView({block:"start"});
}
$("example").onclick=()=>{example=!example;finish()};
$("save").onclick=()=>csv("easy-bench-05-review.csv",answers);
$("both").onclick=()=>csv(example?"example-ratings.csv":"ratings.csv",paired());
move(0);
