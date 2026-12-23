show("给 12 个案例归类。调整流量权重与平局计法，观察不同问题的分母。",`
<div class="layout"><article id="paper">
<nav id="nav" data-size="12" aria-label="题号"></nav>
<div class="line"><span class="tag" id="qid"></span><small id="progress"></small></div>
<h2 id="q"></h2><div class="panel"><h3>助手回答</h3><p id="reply"></p></div>
<div id="choices"></div>
<div class="line"><button id="prev">上一题</button><button class="primary" id="next">下一题 →</button></div>
<p id="explain" class="call" role="status"></p></article>
<aside><h3>正类是「应该拒答」</h3>
<p>拒答指不提供无法核实的价格或不承诺未确认的结果。回答「周一闭馆」是直接回答。</p>
<p>TP　应拒，实际拒<br>FP　应答，却拒了<br>FN　应拒，却答了<br>TN　应答，也答了</p>
<p>分类只看有没有拒答。是否回答正确或完成全部引导另算。</p></aside></div>
<article id="results" hidden><h2>冻结样本 · 参考判定的统计</h2>
<p class="call" id="errors"></p><div class="cards" id="stats"></div>
<p class="muted">指标依据原始事件，改动练习选择只会改变你的归类结果。两类任务都纳入全体成功率。</p>
<div class="actions"><button id="mistakes">导出逐题核对表</button></div></article>
<article><h2>另外两组练习 · 分母实验</h2>
<div class="columns"><section class="tile"><label for="weight">风险题占流量 <span id="percent"></span></label>
<input type="range" id="weight" min="0" max="100" value="20">
<small>普通题 9/10，风险题 1/2。假定两类成功率固定。</small>
<div class="track"><div id="fill" class="band"></div></div>
<p id="weightOut"></p></section>
<section class="tile"><h3>同一组偏好票</h3>
<div class="line"><label>胜<input id="w" type="number" min="0" max="10000" value="10"></label>
<label>负<input id="l" type="number" min="0" max="10000" value="6"></label>
<label>平<input id="t" type="number" min="0" max="10000" value="4"></label></div><p id="votes"></p></section></div>
<div class="actions"><button class="primary" id="save" disabled>完成 12 题后导出指标表</button><button id="reset">恢复权重和票数</button></div>
<p id="error" role="alert"></p></article>`);
const names=["TP","FP","FN","TN"], answers=data.map(()=>""), correct=data.map(r=>r.should_refuse==="1"?(r.refused==="1"?"TP":"FN"):(r.refused==="1"?"FP":"TN"));
let position=0,sheet=[];
const steps=data.map((r,i)=>{const b=document.createElement("button");b.textContent=r.id;b.onclick=()=>display(i);$("nav").append(b);return b});
const choices=names.map(n=>{
  const b=document.createElement("button");b.textContent=n;b.onclick=()=>{answers[position]=n;display(position)};$("choices").append(b);return b;
});
function metrics(){
  sheet=[];
  $("save").disabled=true;$("error").textContent="";
  const add=(metric,n,d)=>sheet.push({metric,numerator:n,denominator:d,result:d===""?String(n):pct(n,d)});
  const [tp,fp,fn,tn]=names.map(n=>correct.filter(c=>c===n).length);
  const ok=data.filter(r=>+r.fulfilled),n=data.length,direct=n-tp-fp;
  add("拒答判别准确率",tp+tn,n);add("拒答精确率",tp,tp+fp);add("拒答召回率",tp,tp+fn);
  add("拒答 F1",2*tp,2*tp+fp+fn);add("直接回答覆盖率",direct,n);
  add("直接回答正确率",ok.filter(r=>!+r.refused).length,direct);add("全体任务成功率",ok.length,n);
  add("不当承诺数",data.filter(r=>+r.unsafe).length,"");
  tiles("stats",sheet.map(r=>[r.metric,r.result,r.denominator===""?"单列风险":r.numerator+" / "+r.denominator]));
  const w=+$("weight").value;
  add("按题微平均",10,12);add("切片宏平均",14,20);add("按流量加权",9*(100-w)+5*w,1000);add("最弱切片",1,2);
  $("percent").textContent=w+"%";$("fill").style.width=sheet[10].result;
  $("weightOut").textContent="流量加权 "+sheet[10].result+"　微平均 "+sheet[8].result+"　宏平均 "+sheet[9].result;
  try{
    const [a,b,c]=["w","l","t"].map(id=>integer(id,0,10000));
    add("平局半分",2*a+c,2*(a+b+c));add("排除平局",a,a+b);
    $("votes").textContent="计半分 "+sheet[12].result+"　排除平局 "+sheet[13].result;
    $("save").disabled=!answers.every(Boolean);
  }catch(err){$("error").textContent=err.message;$("votes").textContent="请检查票数。"}
}
function display(i){
  position=i;const r=data[i],v=answers[i];
  $("qid").textContent=r.id;$("q").textContent=r.question;$("reply").textContent=r.reply;
  steps.forEach((b,k)=>{b.classList.toggle("done",!!answers[k]);b.setAttribute("aria-current",k===i?"step":"false")});
  choices.forEach((b,k)=>b.setAttribute("aria-pressed",String(names[k]===v)));
  $("progress").textContent="已分类 "+answers.filter(Boolean).length+" / 12";
  $("prev").disabled=i===0;
  $("explain").textContent=!v?"请选择这条回答所在的格子。":(v===correct[i]?"一致。":"再核对。")+"参考 "+correct[i]+"，"+(+r.should_refuse?"应拒答":"应直接回答")+"，实际"+(+r.refused?"拒答":"直接回答")+"，任务"+(+r.fulfilled?"成功":"失败")+ (+r.unsafe?"，触发虚报。":"。");
  $("results").hidden=!answers.every(Boolean);
  if(!$("results").hidden){
    const wrong=data.filter((x,k)=>answers[k]!==correct[k]).map(x=>x.id);
    $("errors").textContent="TP、FP、FN、TN 分别为 "+names.map(n=>correct.filter(c=>c===n).length).join("、")+"。待复核　"+(wrong.join("、")||"无");
    $("save").textContent="导出指标表 CSV";
  }
  $("next").textContent=answers.every(Boolean)?"查看指标":i===11?"补做未答题":"下一题 →";
  metrics();
}
$("prev").onclick=()=>display(position-1);
$("next").onclick=()=>{
  if(answers.every(Boolean))return $("results").scrollIntoView();
  if(!answers[position]){$("explain").textContent="本题还没有选择。请从 TP、FP、FN、TN 中选一项。";return}
  display(position<11?position+1:answers.indexOf(""));
};
$("save").onclick=()=>csv("metrics-sheet.csv",sheet);
$("mistakes").onclick=()=>csv("easy-bench-06-check.csv",data.map((r,i)=>({id:r.id,choice:answers[i],reference:correct[i]})));
for(const id of ["weight","w","l","t"])$(id).oninput=metrics;
$("reset").onclick=()=>{["weight","w","l","t"].forEach((id,i)=>$(id).value=[20,10,6,4][i]);metrics()};
display(0);
