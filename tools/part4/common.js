function options(id,items,selected){
  const select=$(id);select.replaceChildren();
  for(const [key,title] of items)select.add(new Option(title,key));
  select.value=selected;
}
function record(id,title,body){
  const el=append($(id),"div","","record");
  append(el,"strong",title);append(el,"span",body);
}
function total(rows,field){return rows.reduce((n,r)=>n+Number(r[field]),0)}
