// 一次只揭示已完成的分区。只有核对时才显示示范判断。
const lab=data.lab, chapter=data.ch;
let stage=0, index=0, questions=[], answers=[];
let original=null, calibration=null;
function append(parent,tag,value,cls=""){
  const el=document.createElement(tag); el.textContent=value;el.className=cls;
  parent.append(el);return el;
}
function complete(a){return a.choice && a.reason.trim()}
function start(){
  original=null;
  questions=chapter===12 ? (stage===0 ? data.items.slice(0,8):data.items.slice(8)):data.items;
  answers=questions.map(q=>({id:q.id,choice:"",reason:""}));
  index=0;
  show(intro,`<div class="layout" id="lab"><article id="paper">
    <div class="line"><b id="phase"></b><span class="muted" id="progress"></span></div>
    <progress id="progressBar"></progress><nav id="nav" aria-label="选择题号"></nav>
    <div class="qid tag" id="qid"></div><h2 id="title"></h2><div id="body"></div>
    <div id="choices"></div><label for="reason">判定依据</label>
    <textarea rows="2" id="reason" placeholder="用一句话写下依据，保留你自己的判断。"></textarea>
    <p id="error" role="alert"></p>
    <div class="line"><button id="prev">上一题</button><button class="primary" id="next">下一题 →</button></div>
    </article><aside><details id="guide"><summary>如何判断</summary><p id="tips"></p></details>
    <details id="rules"><summary>查看青禾馆规</summary></details></aside></div>
    <div hidden id="review"><article><div class="step"><h2 id="summary"></h2><button id="save">保存我的原判 CSV</button></div>
    <button id="revision" hidden>另存订正 CSV</button>
    <p id="recordNote" class="muted">仅对照选择，理由仍需人工核对。下方实验使用固定材料。</p>
    <div id="inspector"></div></article><article><h2>逐题复核</h2><div id="details"></div>
    <div class="actions"><button id="back">返回作答</button><button id="verify" class="primary" hidden>冻结校准，进入复核题 →</button></div></article></div>`);
  $("phase").textContent=chapter===12?(stage?"复核 · 4 对":"校准 · 8 对"):"第一步　独立判读";
  $("tips").textContent=tips;$("guide").open=true;
  for(const r of data.rules)append($("rules"),"p",r.id+"　"+r.text);
  questions.forEach((q,i)=>{const b=append($("nav"),"button",q.id);b.onclick=()=>move(i)});
  $("prev").onclick=()=>move(index-1);
  $("reason").oninput=()=>{answers[index].reason=$("reason").value;refresh()};
  $("next").onclick=()=>{
    if(!complete(answers[index])){$("error").textContent="请先选择并写下依据。";return}
    if(answers.every(complete)){finish();return}
    move(index+1<answers.length?index+1:answers.findIndex(a=>!complete(a)));
  };
  const stem="easy-bench-"+String(chapter).padStart(2,"0")+(chapter===12?(stage?"-verify":"-cal"):"");
  $("save").onclick=()=>csv(stem+"-work.csv",original);
  $("revision").onclick=()=>csv(stem+"-revision.csv",answers);
  $("back").onclick=()=>{$("review").hidden=true;$("lab").hidden=false;move(0)};
  $("verify").hidden=chapter!==12||stage!==0;
  $("verify").onclick=()=>{calibration=original;stage=1;start();$("paper").scrollIntoView()};
  move(0,false);
}
function refresh(){
  const n=answers.filter(complete).length;
  $("progressBar").max=answers.length;$("progressBar").value=n;
  $("progress").textContent=n+" / "+answers.length;
  Array.from($("nav").children).forEach((b,i)=>{
    b.classList.toggle("done",!!complete(answers[i])); b.setAttribute("aria-current",i===index?"step":"false")});
  for(const b of $("choices").children)b.setAttribute("aria-pressed",String(answers[index].choice===b.textContent));
  $("prev").disabled=index===0;
  $("next").textContent=n===answers.length?"交卷与实验":index+1===answers.length?"补做未答题":"下一题 →";
  $("error").textContent="";
}
function move(i,focus=true){
  index=i; const q=questions[i];
  $("qid").textContent=q.id;$("title").textContent=q.title;
  $("body").replaceChildren();
  for(const p of chapter===12?q.body.split("\n"):[q.body]) append($("body"),"div",p,"panel");
  $("choices").replaceChildren();
  for(const name of q.choices){
    const el=append($("choices"),"button",name);
    el.onclick=()=>{answers[i].choice=name;refresh()};
  }
  $("reason").value=answers[i].reason;refresh();
  if(focus)$("paper").scrollIntoView({block:"start"});
}
function finish(){
  if(!original)original=answers.map(a=>({...a}));
  const changed=answers.some((a,i)=>a.choice!==original[i].choice||a.reason!==original[i].reason);
  $("revision").hidden=!changed;
  $("recordNote").textContent=(changed?"现在显示订正结果。原判仍是首次交卷时的版本，可分别下载。":"已保留本阶段首次交卷的原判。")+"理由请人工核对。下方实验使用固定材料。";
  $("lab").hidden=true;$("review").hidden=false;$("details").replaceChildren();
  let n=0;
  questions.forEach((q,i)=>{
    const a=answers[i], good=a.choice===q.gold; n+=Number(good);
    const box=append($("details"),"details","","rec");
    append(box,"summary",q.id+"　我的判断 "+a.choice+"　参考 "+q.gold+"　"+(good?"一致":"待复核"));
    append(box,"p",q.title+"\n"+q.body);append(box,"p","原判依据　"+a.reason);append(box,"p",q.reason);
  });
  $("summary").textContent="与参考一致 "+n+" / "+questions.length;
  $("back").textContent=chapter===12&&!stage?"返回校准题":"返回作答";
  inspectLab();$("review").scrollIntoView({block:"start"});
}
function bars(id,stats){
  const root=$(id);root.replaceChildren();
  for(const [name,n,d] of stats){
    const row=append(root,"div","","chart"),line=append(row,"div","","line");
    append(line,"b",name);append(line,"span",n+" / "+d+"　"+pct(n,d),"code");
    const band=append(append(row,"div","","track"),"div","","band");
    band.style.width=(d?100*n/d:0)+"%";
  }
}
function matrix(id,headers,lines){
  const el=$(id);el.replaceChildren();
  const head=el.createTHead().insertRow();
  for(const title of headers)append(head,"th",title);
  const body=el.createTBody();
  for(const line of lines){
    const row=body.insertRow();
    line.forEach((v,i)=>append(row,i?"td":"th",v));
  }
}
