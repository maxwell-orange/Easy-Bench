const intro="先为六种输入写下预期，再选择测试集，观察五个教学候选的通过情况和 pass@k。";
const tips="根据 R2，已用一次或被他人预约就不能续借。另加一条程序约定，信息缺失时不自动放行。";
function inspectLab(){
  $("inspector").innerHTML=`<h2>哪些测试能区分实现？</h2>
    <p>表格记录函数的实际返回值，1 允许，0 不允许。橙色格与预期不同。</p>
    <div class="actions"><button id="normal">只测正常</button><button id="full">全选测试</button></div>
    <div id="checks" class="filters"></div><table class="matrix" id="sheet"></table>
    <label for="k">抽几个候选？　k = <span id="kv"></span></label><input type="range" id="k" min="1" max="5" value="2">
    <p id="warn" role="alert" class="alert"></p><div class="cards" id="totals"></div>
    <p id="formula" class="call"></p><div class="actions"><button id="export">下载测试矩阵</button><button id="report">下载计算说明</button></div>
    <details><summary>展开环境日志</summary><div id="logs"></div></details>`;
  const names=["P1","P2","P3","P4","P5"];
  for(const log of lab.logs)append($("logs"),"p",[log.trace,log.candidate,log.status,log.reason].join("　"));
  const inputs=lab.rows.map(r=>{
    const label=append($("checks"),"label","");
    const el=append(label,"input","");el.type="checkbox";el.checked=true;el.id=r.id;el.onchange=update;
    append(label,"span",r.id);return el;
  });
  function choose(n,k){if(k>n)return 0;let v=1;for(let i=1;i<=k;i++)v=v*(n-i+1)/i;return v}
  let rows=[],report="";
  function update(){
    rows=lab.rows.filter((r,i)=>inputs[i].checked);
    matrix("sheet",["题","预期",...names],rows.map(r=>[r.id,r.expected,...names.map(n=>r[n])]));
    rows.forEach((r,i)=>names.forEach((s,j)=>{
      const ok=r[s]===+r.expected,cell=$("sheet").tBodies[0].rows[i].cells[j+2];
      cell.className=ok?"good":"warn";cell.title=ok?"符合":"未通过";
    }));
    const k=+$("k").value;$("kv").textContent=k;
    $("warn").textContent=rows.length?"":"至少选择一项测试。";
    $("export").disabled=$("report").disabled=$("totals").hidden=$("formula").hidden=!rows.length;
    if(!rows.length)return;
    const passed=names.filter(n=>rows.every(r=>r[n]===+r.expected)), c=passed.length;
    const fail=choose(5-c,k),total=choose(5,k);
    const value=pct(total-fail,total);
    tiles("totals",[["完整通过",c+" / 5",passed.join("、")],["pass@"+k,value,"无放回抽取"],["全错组合",fail+" / "+total]]);
    const text="pass@"+k+" = 1 − C("+(5-c)+", "+k+") / C(5, "+k+") = "+value+"。";
    $("formula").textContent=text;
    report=["# 续借函数的测试报告","","有效候选 5 个，完整通过 "+c+" 个（"+passed.join("、")+"）。","纳入用例　"+rows.map(r=>r.id).join("、")+"。","",text,"环境启动失败单列。按相同条件重跑后，P4 仍然只计一个候选。",""].join("\n");
  }
  $("k").oninput=update;
  $("normal").onclick=()=>{inputs.forEach((e,i)=>e.checked=i===0);update()};
  $("full").onclick=()=>{inputs.forEach(e=>e.checked=true);update()};
  $("export").onclick=()=>csv("test-matrix.csv",rows);
  $("report").onclick=()=>download("pass-at-k.md",report);update();
}
