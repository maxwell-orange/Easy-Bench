const intro="先回答 6 道逆序选择题，再按协议归类 6 个数学回答。交卷后可以检查选项换位、单位与容差。";
const tips="K 题可查馆规。N 题只自动接收单个非负数与单位，允许小时和分钟换算。N4 的容差为绝对 0.005 小时与目标值的 0.1% 中较大者，其他题精确。多值送审。";
function inspectLab(){
  $("inspector").innerHTML=`<h2>先追踪内容，再追踪字母</h2>
   <label for="case">选项换位</label><select id="case"></select>
   <div class="columns"><div class="panel code" id="before"></div><div class="panel code" id="after"></div></div>
   <div id="bars"></div><h2>数值任务的误差预算</h2>
   <label for="tol">N4 绝对容差（小时），相对容差固定为 0.1%</label>
   <select id="tol"><option>0</option><option>0.003</option><option selected>0.005</option><option>0.01</option></select>
   <p id="math" class="call"></p><table class="matrix" id="sheet"></table>
   <p class="note">待解析暂不计入自动通过，仍在计划分母内。改变容差只更新实验，原判依据保留。</p>
   <button id="export">下载逐题切片</button>`;
  for(const r of lab.options)$("case").add(new Option(r.id+"　"+r.question,r.id));
  const labels=["A","B","C","D"];
  function compare(){
    const i=$("case").selectedIndex,r=lab.options[i], rec=lab.rows[i];
    for(const side of ["before","after"]){
      const rev=side==="after";
      $(side).textContent=(rev?"逆序":"原序")+"\n"+labels.map((l,j)=>l+"　"+r[labels[rev?3-j:j]]).join("\n")+
        "\n答案键 "+(rev?rec.key_after:rec.key)+"　回答 "+(rev?r.reversed:r.original);
    }
  }
  const rows=lab.rows.map(x=>({...x}));
  function update(){
    const r=rows.find(x=>x.id==="N4"), atol=$("tol").value;
    const allowed=Math.max(+atol,0.000333333);
    r.tolerance=allowed===0.000333333?"0.000333333":atol;
    r.checked=Number(allowed>=0.003333);r.status=r.checked?"通过":"超出容差";
    const count=(g,k)=>g.filter(x=>x[k]).length;
    const a=rows.slice(0,6),b=rows.slice(6);
    bars("bars",[["原序",count(a,"strict"),6],["逆序",count(a,"checked"),6]]);
    $("math").textContent="N4 误差 0.003333 小时，允许 "+r.tolerance+"，"+r.status+"。数学原文通过 "+count(b,"strict")+"/6，换算后 "+count(b,"checked")+"/6。";
    matrix("sheet",["题号","原文","换算后","处理"],b.map(x=>[x.id,x.strict,x.checked,x.status]));
  }
  $("case").value="K2";$("case").onchange=compare;$("tol").onchange=update;
  $("export").onclick=()=>csv("reasoning-slices.csv",rows); compare();update();
}
