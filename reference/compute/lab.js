const el = id => document.getElementById(id);
let active, current, generation = 0;
const controls = ["backend","data","file"].map(el);

function reset() {
  generation++;
  active?.terminate();
  active = current = null;
  el("export").disabled = true;
  el("run").textContent = "Train model";
  el("pick").hidden = el("data").value!=="custom";
  el("status").removeAttribute("data-error");
  el("status").textContent = "Ready to train.";
  el("plot").replaceChildren();
  el("scores").replaceChildren();
  el("summary").textContent = "Mean log loss by epoch";
  el("sample").textContent = "Lower scores are better.";
  el("details").textContent = "";
}

function draw(loss) {
  const svg=el("plot");
  const lo=Math.min(...loss), hi=Math.max(...loss);
  const x=i=>74+520*i/(loss.length-1);
  const y=v=>hi===lo?104:184-160*(v-lo)/(hi-lo);
  function add(tag, attrs, label) {
    const element = document.createElementNS(svg.namespaceURI,tag);
    for (const [name,v] of Object.entries(attrs)) element.setAttribute(name,v);
    if (label!==undefined) element.textContent=label;
    svg.append(element);
  }
  for(let i=0;i<=(lo===hi?0:4);i++){
    const v=lo+i*(hi-lo)/4;
    add("path",{d:"M74 "+y(v)+"H594",stroke:"#d8e4eb"});
    add("text",{x:63,y:y(v)+6,"text-anchor":"end"},Number(v.toPrecision(3)));
  }
  const last=loss.length-1;
  const points=loss.map((v,i)=>x(i)+","+y(v)).join(" ");
  add("polygon",{points:"74,190 "+points+" 594,190",fill:"#007686","fill-opacity":.09});
  add("polyline",{points,stroke:"#007686",fill:"none","stroke-width":3});
  for (let i of new Set([0,Math.round(last/2),last])) {
    add("text",{x:x(i),y:222,"text-anchor":"middle"},i);
  }
  for (let i of [0,last]) add("circle",{cx:x(i),cy:y(loss[i]),r:5,fill:"#007686"});
  svg.setAttribute("aria-label",el("summary").textContent);
}

function render({report:r, elapsed}) {
  current = r;
  const e=r.execution;
  el("status").textContent=[e.api,e.adapter,e.precision,e.batches+" batches",Math.round(elapsed)+" ms"].join(" · ")+
    (r.fallback ? ". CPU fallback after accelerator check. "+r.fallback : "");
  el("summary").textContent=(r.loss.length-1)+" epochs · "+r.loss[0].toFixed(5)+" → "+r.loss.at(-1).toFixed(5);
  draw(r.loss);
  el("sample").textContent=r.raw.probabilities.length+" test cases · Temperature "+r.temperature+" · Lower scores are better";
  for(const [label,key] of [["Log loss","nll"],["Brier score","brier"],["Calibration error","ece"]]){
    const row=el("scores").insertRow();
    for (const value of [label,r.raw[key].toFixed(5),r.calibrated[key].toFixed(5)]) row.insertCell().textContent=value;
  }
  el("details").textContent=r.features.join(" · ")+" · "+r.hidden+" hidden units";
  el("export").disabled=false;
}

async function run(){
  if(active){reset();el("status").textContent="Training cancelled.";return;}
  reset();
  const id=generation;
  const finish=(error)=>{
    if(id!==generation)return;
    active?.terminate();
    active=null;
    el("run").textContent="Train model";
    if(error){
      el("status").setAttribute("data-error","");
      el("status").textContent=String(error);
    }
  };
  try{
    active=new Worker(new URL("./worker.js",import.meta.url),{type:"module"});
    el("run").textContent="Cancel training";
    el("status").textContent="Training locally…";
    active.onerror=()=>finish("Training failed. Check WebAssembly support and reload.");
    active.onmessage=({data})=>{
      if(id!==generation)return;
      finish(data.error);
      if(data.report)render(data);
    };
    const choice=el("data").value;
    let source;
    if(choice==="custom"){
      const file=el("file").files[0];
      if(!file)throw Error("Choose a network JSON file.");
      if(file.size>8388608)throw Error("Network input exceeds 8 MiB.");
      source=new TextDecoder("utf-8",{fatal:true}).decode(await file.arrayBuffer());
    }else{
      const response=await fetch(new URL("./input-"+choice+".json",import.meta.url));
      if(!response.ok)throw Error("Could not load the example.");
      source=await response.text();
    }
    if(id===generation)active?.postMessage({mode:el("backend").value,source});
  }catch(e){finish(e);}
}
controls.forEach(c=>c.addEventListener("change",reset));
el("run").onclick=run;
el("export").onclick=()=>{
  if(!current)return;
  const link=document.createElement("a");
  link.href=URL.createObjectURL(new Blob([JSON.stringify(current,null,2)],{type:"application/json"}));
  link.download="jmax-network-report.json";
  link.click();
  setTimeout(()=>URL.revokeObjectURL(link.href),3000);
};
run();
