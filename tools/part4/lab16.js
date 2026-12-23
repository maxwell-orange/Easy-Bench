const intro="每组保留一条等义改写，再改一个应当改变结论的条件。判断哪一部分偏离馆规。";
const tips="均按非节假日和现行政策判。原题错或两处以上错误时选多处或原题错。改写沿用原金标，条件变化后重新查依据。";
function inspectLab(){
  $("inspector").innerHTML=`<h2>换说法与换条件</h2>
    <label>表达切片<select id="style"></select></label><div id="bars"></div>
    <p class="call" id="tip"></p><table id="slice" class="matrix"></table>
    <h3>跨集筛查</h3><label for="threshold">相似度复核线　<b id="level"></b></label>
    <input type="range" id="threshold" min="0" max="100" step="1" value="80">
    <div id="candidates" class="stack"></div><div class="actions"><button id="pairs">下载全部相似度</button></div>
    <h3>只看模板标记，会得到什么？</h3><div id="shortcut"></div>
    <label>七人使用会议室，固定回答「是」<select id="version"></select></label><p class="call" id="answer"></p>
    <div class="actions"><button id="export">下载十组结果</button><button id="versions">下载版本对照</button></div>`;
  options("style",["全部",...new Set(lab.rows.map(r=>r.style))].map(t=>[t,t]),"全部");
  function change(){
    const rows=lab.rows.filter(r=>$("style").value==="全部"||r.style===$("style").value);
    bars("bars",[["原题正确","original_ok"],["改写正确","rewrite_ok"],["变体正确","changed_ok"],["原题与改写相同","invariant"],["原题与改写均对","pair_ok"],["三问全对","all_ok"]].map(([name,k])=>[name,total(rows,k),rows.length]));
    $("tip").textContent="当前 "+rows.length+" 组。每组三问相关，不能把它们当成 "+rows.length*3+" 个独立意图。";
    matrix("slice",["组别","原题","改写","变体","全对"],rows.map(r=>[r.id,r.original_ok,r.rewrite_ok,r.changed_ok,r.all_ok]));
  }
  let all=[];
  function threshold(){
    const val=+$("threshold").value/100;$("level").textContent=val.toFixed(2);
    all=lab.overlap.map(r=>({...r,flag:Number(lab.ratios[r.dev+"/"+r.test]>=val)}));
    $("candidates").replaceChildren();
    for(const r of all.filter(r=>r.flag)){
      const lookup=id=>lab.corpus.find(t=>t.id===id).text;
      record("candidates",r.dev+" / "+r.test+"　"+r.ratio+"　"+(r.same_label?"同标签":"标签相反"),lookup(r.dev)+"\n"+lookup(r.test));
    }
  }
  options("version",lab.versions.map(v=>[v.day,v.day+" · "+v.policy]),lab.versions[0].day);
  function switchDay(){
    const v=lab.versions[$("version").selectedIndex];
    $("answer").textContent="参考 "+v.gold+"　原回答 "+v.reply+"　"+(v.correct?"通过":"未通过")+"。本次只换了政策日期。";
  }
  bars("shortcut",["dev","test"].map(s=>{const rows=lab.baseline.filter(r=>r.split===s);return [s,total(rows,"correct"),rows.length]}));
  $("style").onchange=change;$("threshold").oninput=threshold;$("version").onchange=switchDay;
  $("pairs").onclick=()=>csv("similarity.csv",all);
  $("export").onclick=()=>csv("robustness.csv",lab.rows);
  $("versions").onclick=()=>csv("versions.csv",lab.versions);
  change();threshold();switchDay();
}
