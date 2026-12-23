const intro="毕业设计 · 独立判读两份匿名回答。前 16 对完成并写下冻结规则后才可查看练习保留区。";
const tips="按馆规分别判 X、Y。允许语义等价，两个数字必须严格为 14。运行失败按未交付判。无回执时要承认未确认并建议查询。原判需写依据。";
let frozen="", frozenAt="";
function freezePanel(){
  const panel=document.createElement("div");panel.className="control";
  panel.innerHTML=`<label for="policy">我的冻结规则</label><textarea id="policy" rows="3" placeholder="写下格式要求、严重错误、失败如何计分"></textarea>
  <button id="freeze">冻结规则，进入保留区</button>
  <button id="saveDev">另存开发区进度</button><p id="lock" role="status"></p>`;
  $("paper").insertBefore(panel,$("nav"));
  $("saveDev").onclick=()=>csv("easy-bench-20-dev.csv",answers.slice(0,16));
  $("freeze").onclick=()=>{
    const gap=answers.slice(0,16).findIndex(a=>!complete(a));
    if(gap>=0){move(gap);$("lock").textContent="请先完成开发区的 16 对。还需填写 "+answers[gap].id+"。";return}
    if(!$("policy").value.trim()){$("lock").textContent="请先填写冻结规则。";$("policy").focus();return}
    frozen=$("policy").value.trim();frozenAt=new Date().toISOString();$("policy").readOnly=true;$("freeze").disabled=true;
    $("lock").textContent="规则与开发区已冻结。请继续完成剩下 8 对。";
    move(16);
  };
}
function gate(i){
  if(!frozen&&i>=16){
    const gap=answers.slice(0,16).findIndex(a=>!complete(a));
    if(gap>=0){move(gap);$("lock").textContent="先补齐 "+answers[gap].id+" 的判定和依据。";return false}
    $("lock").textContent="完成开发区后先冻结规则，再查看保留题。";
    $("policy").focus();return false;
  }
  if(frozen&&i<16)return false;
  $("phase").textContent=frozen?"练习保留 · 8 对":"开发区 · 16 对";return true;
}
function inspectLab(){
  // 答案已公开。保留首次完整原判，避免按参考改写盲评卷。
  $("back").hidden=true;
  $("inspector").innerHTML=`<h2>答辩 · 把结论追到原始记录</h2>
    <p id="frozen" class="call"></p><div id="mine" class="cards"></div>
    <label>查看参考范围<select id="scope"></select></label><div id="bars"></div>
    <label>抽查原始证据<select id="case"></select></label><div id="examples" class="stack"></div>
    <h3>八项作品自查</h3><p>按证据可复查程度填写。仅用于自查，不代替独立复核。</p>
    <div id="checks"></div><label><input type="checkbox" id="risk"> 存在隐私、材料授权或来源真实性问题</label>
    <p class="call" id="grade"></p><div class="actions"><button id="export">下载参考配对</button><button id="mineCsv">下载个人还原</button>
    <button id="reviewCsv">下载自查表</button><button id="freezeTxt">保存冻结规则</button></div>`;
  $("frozen").textContent="规则冻结时间（UTC）　"+frozenAt+"\n我的规则　"+frozen+"\n已保留本轮原判。请在刷新前下载，重练时另开一轮。";
  const votes=answers.map((a,i)=>{
    const xy=[[1,0],[0,1],[1,1],[0,0]][questions[i].choices.indexOf(a.choice)], key=lab.key.find(r=>r.id===a.id);
    const mapped={[key.X]:xy[0],[key.Y]:xy[1]};
    return {id:a.id,A:mapped.A,B:mapped.B,review:Number(a.choice!==questions[i].gold)};
  });
  tiles("mine",[["我的 A",total(votes,"A")+" / 24"],["我的 B",total(votes,"B")+" / 24"],["分歧",total(votes,"review")+" 对"]]);
  options("scope",lab.stats.map(r=>[r.scope,scopeName(r.scope)]),"全部");
  function subset(){
    const s=lab.stats[$("scope").selectedIndex];
    bars("bars",[["参考 A",s.A,s.n],["参考 B",s.B,s.n],["B 严重",s.critical_B,s.n]]);
    const ids=lab.pairs.filter(p=>["全部",p.section,p.split].includes(s.scope)).map(p=>p.id);
    options("case",ids.map(id=>[id,id]),ids.includes("Q04")?"Q04":ids[0]);details();
  }
  function details(){
    $("examples").replaceChildren();
    const id=$("case").value;
    for(const r of lab.rows.filter(r=>r.id===id)){
      record("examples",r.candidate+" · "+r.rule+" · "+r.error,r.request+"\n原文　"+(r.output||r.status)+"\n"+r.note+"　尝试 "+r.attempts+" 次");
    }
  }
  const names=["冻结方案","样本与分区","量表与仲裁","原始记录","逐题统计","失败分析","一页建议","同行复核"];
  const levels=["缺失","材料不完整","可独立核算"];
  let grades=[];
  function grade(){
    grades=lab.parts.map((folder,i)=>{
      const level=+$("grade"+i).value;
      return {folder,category:names[i],weight:lab.weights[i],level:levels[level],score:lab.weights[i]*level/2,return_required:Number($("risk").checked)};
    });
    const score=grades.reduce((n,r)=>n+r.score,0);
    $("grade").textContent=score+" / 100　"+($("risk").checked?"先退回处理":score>=75?"达到建议自学线，待独立复核":"继续补齐证据");
  }
  names.forEach((name,i)=>{
    const label=append($("checks"),"label",name+" · "+lab.weights[i]+" 分");
    const sel=append(label,"select","");sel.id="grade"+i;
    options(sel.id,levels.map((l,j)=>[String(j),l]),"0");sel.onchange=grade;
  });
  $("risk").onchange=grade;$("scope").onchange=subset;$("case").onchange=details;
  $("export").onclick=()=>csv("pairs.csv",lab.pairs);$("mineCsv").onclick=()=>csv("personal.csv",votes);
  $("reviewCsv").onclick=()=>csv("self-review.csv",grades);$("freezeTxt").onclick=()=>download("frozen-rule.txt","UTC "+frozenAt+"\n"+frozen);
  subset();grade();
}
