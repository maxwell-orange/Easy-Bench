show("60 道题来自 30 个意图家族。观察同一份配对记录在两种抽样单位下的变化。",`
<article><h2>第一步　从第 00 章的八道题开始</h2>
<p class="muted">先填入四格数量。改善、退步都以 B 相对 A 为准。</p>
<div class="cards" id="inputs"></div>
<div class="actions"><button id="check">核对四格</button><span role="status" id="answer"></span></div>
<details><summary>查看八题逐题标签</summary><div id="pairs" class="code"></div></details>
</article>
<div class="layout"><article><h2>第二步　成对重采样</h2>
<div class="line"><label>种子<input type="number" id="seed" value="2026"></label>
<label>抽样次数<select id="reps"><option>500</option><option selected>2000</option><option>5000</option></select></label>
<button class="primary" id="run">运行实验</button></div>
<p class="alert" id="error" role="alert"></p>
<div id="output" hidden>
<div class="cards" id="cards"></div>
<div id="chart" aria-live="polite"></div>
<p class="muted">黑线是 0，粗线是观察值，色带为 95% 百分位区间。横轴单位为百分点。</p>
<p class="call" id="conclusion"></p>
<div class="actions"><button id="save">导出抽样索引</button><button id="report">导出差异报告</button></div>
</div></article>
<aside><h3>配对原则</h3><p>A 与 B 必须沿用同一题号。一次抽中同一家族几次，就整组带入几次。</p>
<p>两种抽法从同一种子分别起步，分开生成 60 个题号或 30 个家族号。</p>
<p>不要反复换种子挑选看起来最有利的区间。演示数据仅用于理解抽样。</p></aside></div>
<article id="trace" hidden><h2>第三步　逐次复核</h2><p class="muted">点开任一轮次，按顺序复算。重复编号不要去重。</p><div id="draws"></div></article>`);
const counts=[0,0,0,0];
data.slice(0,8).forEach(r=>counts[r.a==="1"?(r.b==="1"?0:2):(r.b==="1"?1:3)]++);
$("pairs").textContent=data.slice(0,8).map(r=>r.case_id+" A"+r.a+"/B"+r.b).join("　");
["共同通过","改善","退步","共同失败"].forEach((n,i)=>{
 const label=document.createElement("label");label.textContent=n;
 const input=document.createElement("input");input.type="number";input.id="c"+i;label.append(input);$("inputs").append(label);
});
$("check").onclick=()=>{
 try{
  const values=counts.map((_,i)=>integer("c"+i,0,8));
  $("answer").textContent=values.every((v,i)=>v===counts[i])?"四格正确，净增 1 题，差 12.5 个百分点。":"再看同一题的 A 和 B。参考顺序为 "+counts.join("、")+"。";
 }catch(e){$("answer").textContent=e.message}
};
function sample(unit,seed,reps){
 const map=new Map();
 for(const row of data){
   const id=row[unit];
   if(!map.has(id))map.set(id,{id,net:0,n:0});
   const item=map.get(id);item.net+=Number(row.b)-Number(row.a);item.n++;
 }
 const units=Array.from(map.values()).sort((a,b)=>a.id.localeCompare(b.id));
 const values=[],draws=[];
 for(let i=1;i<=reps;i++){
   let net=0,n=0;const ids=[];
   for(let j=0;j<units.length;j++){
    seed=seed*48271%2147483647;
    const u=units[Math.floor(seed*units.length/2147483647)];
    net+=u.net;n+=u.n;if(i<=3)ids.push(u.id);
   }
   const delta=100*net/n;
   if(i<=3)draws.push({unit,draw:i,ids:ids.join(" "),net,denominator:n,delta_pp:delta.toFixed(2)});
   values.push(delta);
 }
 values.sort((a,b)=>a-b);
 function quantile(q){
   const pos=(reps-1)*q,lo=Math.floor(pos);
   return values[lo]+(pos-lo)*(values[lo+1]-values[lo]);
 }
 return {lo:quantile(.025),hi:quantile(.975),draws};
}
let exportRows=[],report="";
function clearResults(){
 $("output").hidden=$("trace").hidden=true;$("error").textContent="";
}
$("seed").oninput=$("reps").onchange=clearResults;
$("run").onclick=()=>{
 clearResults();
 let seed;try{seed=integer("seed",1,2147483646)}catch(e){$("error").textContent=e.message;return}
 const reps=Number($("reps").value);
 const a=data.filter(r=>+r.a).length,b=data.filter(r=>+r.b).length,delta=100*(b-a)/data.length;
 const results=[sample("case_id",seed,reps),sample("family_id",seed,reps)];
 exportRows=results.flatMap(r=>r.draws);
 tiles("cards",[["A 通过",a+" / 60"],["B 通过",b+" / 60"],["B 减 A","+"+delta.toFixed(2),"百分点"]]);
 const lines=["# 青禾配对差异 · 教学模拟","","配对 60 题，A 通过 "+a+" 题，B 通过 "+b+" 题。B 减 A 为 "+delta.toFixed(2)+" 个百分点。","种子 "+seed+"，每种单位有放回抽样 "+reps+" 次。使用 95% 百分位区间。",""];
 $("chart").replaceChildren();
 const bound=Math.max(50,10*Math.ceil(Math.max(...results.flatMap(r=>[Math.abs(r.lo),Math.abs(r.hi)]))/10));
 const toPos=v=>50+50*v/bound;
 results.forEach((r,i)=>{
   const name=i?"按家族":"按题",range="["+r.lo.toFixed(2)+", "+r.hi.toFixed(2)+"]";
   lines.push("- "+name+"抽样　"+range+" 个百分点");
   const item=document.createElement("div");item.className="chart";
   item.innerHTML='<div class="line"><b>'+name+'</b><span class="code">'+range+'</span></div><div class="track"><div class="band '+(i?"alt":"")+'"></div><div class="zero"></div><div class="marker"></div></div><div class="tickline"><span>−'+bound+'</span><span>0</span><span>+'+bound+'</span></div>';
   const band=item.querySelector(".band");
   band.style.left=toPos(r.lo)+"%";band.style.width=(toPos(r.hi)-toPos(r.lo))+"%";
   item.querySelector(".zero").style.left="50%";item.querySelector(".marker").style.left=toPos(delta)+"%";
   $("chart").append(item);
 });
 const r=results[1];
 $("conclusion").textContent=r.lo<=0&&r.hi>=0?"家族区间包含 0。观察到的领先还不足以断言稳定提升，也没有证明两者等效。":"家族区间未含 0。仍需核对抽样前提、风险项和预先规定的业务门槛。";
 lines.push("","教学样本不能代表真实流量。区间不校正选题偏差或重复调参。");
 report=lines.join("\n")+"\n";
 $("draws").replaceChildren();
 exportRows.forEach(x=>{
  const el=document.createElement("details");
  el.innerHTML="<summary>"+(x.unit==="case_id"?"按题":"按家族")+" · 第 "+x.draw+" 次　("+x.net+" / "+x.denominator+") × 100 ≈ "+x.delta_pp+" 个百分点</summary>";
  const ids=document.createElement("p");ids.className="code";ids.textContent=x.ids;el.append(ids);$("draws").append(el);
 });
 $("output").hidden=$("trace").hidden=false;
};
$("save").onclick=()=>csv("draws.csv",exportRows);
$("report").onclick=()=>download("paired-diff.md",report);
