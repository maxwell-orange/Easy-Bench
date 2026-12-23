const intro="核对原图回答与可见摘录，选择最早出现偏差的环节。交卷后可切换等价文字、遮挡图与证据框。";
const tips="按题面判原图。数值、位置或单位读错选读取偏差，材料读对但运算或移动错误选推理偏差，意思正确却违反格式选格式偏差。";
function drawQuestion(i){
  const c=lab.cases[i],box=document.createElement("div");
  box.innerHTML=lab.art[c.asset].image;
  const svg=box.querySelector("svg");svg.setAttribute("role","img");svg.setAttribute("aria-label","图版 "+c.asset);
  $("body").prepend(box);
  const alt=append($("body"),"details","");
  append(alt,"summary","需要文字辅助时展开等价转写");
  append(alt,"p",lab.art[c.asset].text);
  $("rules").hidden=true;
}
function inspectLab(){
  $("inspector").innerHTML=`<h2>保持问题不变，切换可见证据</h2>
    <div id="bars"></div><label for="case">定位题号</label><select id="case"></select>
    <div class="actions"><button id="image">原图</button><button id="text">等价文字</button><button id="masked">去除证据</button></div>
    <label id="box"><input type="checkbox" id="highlight" checked> 标出需要核对的位置</label>
    <div id="visual"></div><p class="call" id="evidence"></p>
    <div class="actions"><button id="export">下载错误矩阵</button><button id="zones">下载证据框</button><button id="cases">下载三组回答</button></div>`;
  options("case",lab.cases.map(q=>[q.id,q.id+"　"+q.question]),"V02");
  const guesses=total(lab.rows,"unsupported_guess");
  bars("bars",[["原图通过",total(lab.rows,"image_ok"),9],["文字通过",total(lab.rows,"text_ok"),9],["遮挡后合理拒答",total(lab.rows,"masked_abstain"),9],["无依据仍猜",guesses,9],["猜测中碰巧答对",total(lab.rows,"lucky_guess"),guesses]]);
  let mode="image";
  function view(){
    const c=lab.cases[$("case").selectedIndex], art=lab.art[c.asset];
    for(const id of ["image","text","masked"])$(id).setAttribute("aria-pressed",String(id===mode));
    $("visual").replaceChildren();$("box").hidden=mode!=="image";
    if(mode==="text")append($("visual"),"p",art.text,"panel");
    else{
      $("visual").innerHTML=art[mode];
      const svg=$("visual").querySelector("svg");
      if(mode==="image"&&$("highlight").checked){
        for(const r of lab.boxes.filter(r=>r.asset===c.asset&&c.region.split(" ").includes(r.region))){
          const box=document.createElementNS("http://www.w3.org/2000/svg","rect");
          for(const k of ["x","y","w","h"])box.setAttribute(({w:"width",h:"height"})[k]||k,r[k]);
          box.setAttribute("fill","none");box.setAttribute("stroke","#bf4d12");box.setAttribute("stroke-width",6);
          box.setAttribute("rx",10);svg.append(box);
        }
      }
    }
    const note=mode==="masked"?(c.masked==="未知"?"缺证后停止回答。":"材料已缺失，具体结论没有可核实依据。"):
      (mode==="image"?"证据区 "+c.region+"。"+c.reason:"转写保留了相同题目需要的事实。");
    $("evidence").textContent="模拟回答　"+c[mode]+"　"+note;
  }
  for(const id of ["image","text","masked"])$(id).onclick=()=>{mode=id;view()};
  $("highlight").onchange=$("case").onchange=view;
  $("export").onclick=()=>csv("error-matrix.csv",lab.rows);
  $("zones").onclick=()=>csv("regions.csv",lab.boxes);
  $("cases").onclick=()=>csv("visual-cases.csv",lab.cases);view();
}
