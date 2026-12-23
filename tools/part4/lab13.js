const intro="按 2026 年 5 月 12 日有效的政策判断原始前三条检索结果。交卷后比较三种上下文和不同的检索深度。";
const tips="资料本来不足时分合理拒答与无据作答。其余题先查过期引用，再查有没有找全证据。找全却答错选有据未用，正确但引错选引用错位。";
function inspectLab(){
  $("inspector").innerHTML=`<h2>检索深度与证据日期</h2>
    <div class="control"><label for="k">取前 <b id="depth"></b> 篇</label><input type="range" min="1" max="8" value="3" id="k">
    <label><input type="checkbox" id="active"> 排除失效版本</label></div>
    <div id="cards" class="cards"></div><label for="case">查看某一道题</label><select id="case"></select>
    <p id="rank" class="call"></p><button id="export">保存当前检索结果</button>
    <h3>同题三种输入</h3><p class="note">下面是原始前三篇条件的固定回放。调整检索不会生成新回答。</p>
    <div class="trip" id="modes"></div><div id="claims" class="stack"></div>
    <div class="actions"><button id="trace">保存三组轨迹</button><button id="claim">保存断言表</button></div>
    <h3>移动关键段落</h3><p class="note">深绿区是阅读器能看到的首尾两段，橙色是预约条款。移动条款，观察是否看得到。</p>
    <label>总段数<select id="size"><option>5</option><option selected>9</option><option>17</option></select></label>
    <label for="pos">证据在第 <b id="slot"></b> 段</label><input type="range" min="1" max="9" value="5" id="pos">
    <div class="blocks" id="blocks"></div><p class="call" id="edge"></p>`;
  options("case",lab.queries.map(q=>[q.id,q.id+"　"+q.question]),"R09");
  let rankings=[];
  function update(){
    const k=+$("k").value,active=Number($("active").checked);
    $("depth").textContent=k;
    rankings=lab.queries.map(q=>{
      const top=lab.orders[active][q.id].slice(0,k),gold=q.gold?q.gold.split(" "):[];
      const hits=top.filter(d=>gold.includes(d));
      const f=v=>Number.isInteger(v)?v.toFixed(1):String(v);
      return {id:q.id,k,active,gold:q.gold,top:top.join(" "),hit:gold.length?Number(!!hits.length):"",
        recall:gold.length?f(hits.length/gold.length):"",rr:gold.length?f(hits.length?1/(1+top.indexOf(hits[0])):0):""};
    });
    const subset=rankings.filter(r=>r.gold),r=rankings[$("case").selectedIndex];
    tiles("cards",[["命中率",pct(total(subset,"hit"),subset.length)],["平均召回",pct(total(subset,"recall"),subset.length)],["平均倒数排名",pct(total(subset,"rr"),subset.length)]]);
    $("rank").textContent="取回　"+(r.top||"无")+"　需要　"+(r.gold||"资料不足")+(r.gold?"　该题召回 "+pct(+r.recall,1):"　检索指标不适用");
    $("modes").replaceChildren();$("claims").replaceChildren();
    for(const t of lab.trace.filter(t=>t.id===r.id)){
      const name={none:"无文档",retrieved:"原始检索",oracle:"人工证据"}[t.mode];
      record("modes",name+" · "+(t.correct?"任务通过":"未通过"),(t.context||"空上下文")+"\n"+t.answer);
    }
    for(const t of lab.claims.filter(t=>t.id===r.id&&t.mode==="retrieved")){
      record("claims",t.text,"对照现行条款 "+t.truth+"　可见上下文 "+t.context+"　引用 "+(t.cite||"未给出"));
    }
  }
  function moveClause(){
    const n=+$("size").value;$("pos").max=n;
    const slot=+$("pos").value;$("slot").textContent=slot;
    $("blocks").replaceChildren();
    const seen=i=>i<=2||i>n-2;
    for(let i=1;i<=n;i++)append($("blocks"),"span","",i===slot?"target":seen(i)?"edge":"");
    $("edge").textContent=seen(slot)?"看到编号条款。":"漏掉条款。整个输入仍然包含它。";
  }
  $("k").oninput=$("active").onchange=$("case").onchange=update;
  $("size").onchange=$("pos").oninput=moveClause;
  $("export").onclick=()=>csv("rankings.csv",rankings);
  $("trace").onclick=()=>csv("retrieval-trace.csv",lab.trace);
  $("claim").onclick=()=>csv("claim-evidence.csv",lab.claims);
  update();moveClause();
}
