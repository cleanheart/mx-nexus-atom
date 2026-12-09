const known=[
["qwen25","Qwen 2.5 0.5B","Syntax","local GGUF"],
["qwenCoder","Qwen 2.5 Coder","Types","local GGUF"],
["qwen3","Qwen 3 0.6B","Logic","local GGUF"],
["smollm","SmolLM2 360M","Evidence","local GGUF"],
["tinyllama","TinyLlama 1.1B","Runtime","local GGUF"],
["lfm2","LFM2 350M","Security","local GGUF"],
["lfm25","LFM2.5 1.2B","Interoperability","local GGUF"],
["gemma3","Gemma 3 270M","Counterexamples","local GGUF"],
["deepseekR1","DeepSeek R1 Distill","Semantics","local GGUF"],
["granite","Granite 3.3 2B","Verification","local GGUF"]
];
const seats=[...known.map((a,i)=>({id:a[0],name:a[1],role:a[2],provider:a[3],status:"not_connected",evidence:"No live worker receipt."})),...[
{id:"coordinator-agent",name:"Coordinator Agent",role:"Mission orchestration",provider:"Execution role",status:"unverified",evidence:"Architecture role is registered; independent runner identity and execution receipt still required."},
{id:"contract-architecture-agent",name:"Contract / Architecture Agent",role:"Independent specification review",provider:"Execution role",status:"unverified",evidence:"Architecture role is registered; independent runner identity and execution receipt still required."},
{id:"implementation-agent",name:"Implementation Agent",role:"Isolated patch preparation",provider:"Execution role",status:"unverified",evidence:"Architecture role is registered; independent runner identity and patch receipt still required."},
{id:"adversarial-verification-agent",name:"Adversarial Verification Agent",role:"Independent patch and test review",provider:"Execution role",status:"unverified",evidence:"Architecture role is registered; independent runner identity and verifier receipt still required."},
{id:"chatgpt-external-reviewer",name:"ChatGPT External Reviewer",role:"External review and gate assessment",provider:"External reviewer",status:"unverified",evidence:"External reviewer role; not counted as a GitHub runner or autonomous worker."}
]];
const $=id=>document.getElementById(id);let selected=seats[0].id;let apiBase=location.origin;let viewScale=1,panX=0,panY=0,drag=null;
function statusLabel(s){return ({active:"ACTIVE · HEARTBEAT",busy:"WORKING",completed:"COMPLETED · VERIFIED RECEIPT",not_connected:"NOT CONNECTED",unverified:"ROLE KNOWN · EXECUTION UNVERIFIED"})[s]||String(s||"UNKNOWN").toUpperCase()}
function render(){
 const root=$("nodes"),list=$("list");root.replaceChildren();list.replaceChildren();
 seats.forEach((a,i)=>{
  const angle=(Math.PI*2*i)/15-Math.PI/2,rx=innerWidth<650?155:270,ry=innerWidth<650?175:205;
  const x=Math.cos(angle)*rx,y=Math.sin(angle)*ry,z=Math.round(Math.sin(angle*2)*38);
  const b=document.createElement("button");b.className="node "+(a.status==="unverified"?"unverified ":"")+(a.status==="active"||a.status==="busy"?"active ":"")+(a.id===selected?"selected":"");
  b.style.setProperty("--x",x+"px");b.style.setProperty("--y",y+"px");b.style.setProperty("--z",z+"px");
  b.dataset.agentId=a.id;b.innerHTML="<strong></strong><small></small><em></em>";b.querySelector("strong").textContent=a.name;b.querySelector("small").textContent=a.role;b.querySelector("em").textContent=statusLabel(a.status);b.addEventListener("click",()=>select(a.id));root.append(b);
  const row=document.createElement("button");row.className=a.status==="unverified"?"unverified":"";row.innerHTML="<strong></strong><small></small>";row.querySelector("strong").textContent=a.name;row.querySelector("small").textContent=a.role+" · "+statusLabel(a.status);row.addEventListener("click",()=>select(a.id));list.append(row);
 });
 const active=seats.filter(x=>["active","busy","completed"].includes(x.status)).length;$("total").textContent=seats.length;$("active").textContent=active;$("busy").textContent=seats.filter(x=>x.status==="busy").length;$("unknown").textContent=seats.filter(x=>x.status==="unverified").length;select(selected,false);
}
function select(id,rerender=true){selected=id;const a=seats.find(x=>x.id===id)||seats[0];$("agentName").textContent=a.name;$("agentMeta").textContent=a.provider+" · "+a.role;$("agentStatus").textContent=statusLabel(a.status);$("agentEvidence").textContent=a.evidence||"No evidence attached.";if(rerender){document.querySelectorAll(".node").forEach(n=>n.classList.toggle("selected",n.dataset.agentId===id));}$("researchHistory").textContent="Owner Token দিয়ে গবেষণার ইতিহাস দেখুন চাপুন।";}
async function refresh(){
 try{
  const r=await fetch(apiBase+"/api/v1/agents",{headers:{Accept:"application/json"},cache:"no-store"});if(!r.ok)throw Error("HTTP "+r.status);const data=await r.json();const rows=Array.isArray(data.agents)?data.agents:[];
  rows.forEach(row=>{const a=seats.find(x=>x.id===row.id);if(a){a.status=row.status||a.status;a.evidence=row.evidence_url||row.last_heartbeat||a.evidence;a.task=row.current_task||"";}});
  $("connection").classList.add("online");$("connection").querySelector("span").textContent="API Connected · Live Registry";
 }catch(e){$("connection").classList.remove("online");$("connection").querySelector("span").textContent="API Not Connected · Local Preview";known.forEach(x=>{const a=seats.find(y=>y.id===x[0]);a.status="not_connected";a.evidence="Shared Backend unavailable; this is not an active worker."});}
 render();
}
function applyView(){const scene=$("scene");scene.style.transform="translate3d("+panX+"px,"+panY+"px,0) scale("+viewScale+")";$("zoom").value=String(viewScale);$("zoomValue").textContent=Math.round(viewScale*100)+"%";}
function changeZoom(next){viewScale=Math.max(.65,Math.min(2.4,next));applyView();}
$("zoom").addEventListener("input",e=>changeZoom(Number(e.target.value)));
$("resetView").addEventListener("click",()=>{viewScale=1;panX=0;panY=0;applyView();});
$("stage").addEventListener("wheel",e=>{e.preventDefault();changeZoom(viewScale+(e.deltaY<0?.1:-.1));},{passive:false});
$("stage").addEventListener("pointerdown",e=>{if(e.target.closest("button"))return;drag={x:e.clientX,y:e.clientY,px:panX,py:panY};$("stage").setPointerCapture(e.pointerId);});
$("stage").addEventListener("pointermove",e=>{if(!drag)return;panX=drag.px+e.clientX-drag.x;panY=drag.py+e.clientY-drag.y;applyView();});
$("stage").addEventListener("pointerup",()=>{drag=null;});$("stage").addEventListener("pointercancel",()=>{drag=null;});
function addLine(parent,label,value){const p=document.createElement("p");const b=document.createElement("b");b.textContent=label+": ";p.append(b,document.createTextNode(value??"—"));parent.append(p);}
async function loadResearch(){
 const token=$("ownerToken").value.trim(),out=$("researchHistory");
 if(!token){out.textContent="Owner Token প্রয়োজন। এটি শুধু এই পেজের বর্তমান মেমোরিতে ব্যবহার হবে; সংরক্ষণ করা হবে না।";return;}
 out.textContent="Shared Backend থেকে ইতিহাস আনা হচ্ছে…";
 try{const r=await fetch(apiBase+"/api/v1/agents/"+encodeURIComponent(selected)+"/research",{headers:{Accept:"application/json",Authorization:"Bearer "+token},cache:"no-store"});
 if(!r.ok)throw Error(r.status===401?"Owner Token ভুল বা অনুমোদিত নয়।":"API error "+r.status);
 const data=await r.json();out.replaceChildren();
 if(!data.research.length){out.textContent="এই এজেন্টের নামে এখনো কোনো Research Mission রেকর্ড নেই।";return;}
 data.research.forEach(item=>{const card=document.createElement("article");card.className="research-card";
 const h=document.createElement("h4");h.textContent=item.task||"Untitled Mission";card.append(h);
 addLine(card,"Mission ID",item.id);addLine(card,"Status",item.status);addLine(card,"Source Commit",item.source_sha);addLine(card,"Created",item.created?new Date(item.created*1000).toLocaleString():"—");
 if(item.result_sha256)addLine(card,"Result SHA-256",item.result_sha256);
 if(item.result_json){const pre=document.createElement("pre");pre.textContent=JSON.stringify(item.result_json,null,2);card.append(pre);}
 if(item.verification_json){const vh=document.createElement("h5");vh.textContent="Verification Report";card.append(vh);const pre=document.createElement("pre");pre.textContent=JSON.stringify(item.verification_json,null,2);card.append(pre);}out.append(card);});
 }catch(e){out.textContent="Research history পাওয়া যায়নি: "+e.message;}}
$("loadResearch").addEventListener("click",loadResearch);
$("refresh").addEventListener("click",refresh);window.addEventListener("resize",render);render();applyView();refresh();setInterval(refresh,10000);
