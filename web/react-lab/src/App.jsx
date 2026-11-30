import React,{useEffect,useMemo,useState}from"react";

const BISMILLAH="بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ";
const SEATS=["ChatGPT","Claude","Gemini","DeepSeek","Grok","Kimi","Qwen","Perplexity","Qwen Local","Granite Local"];
const URLS=["https://chatgpt.com","https://claude.ai","https://gemini.google.com","https://chat.deepseek.com","https://grok.com","https://www.kimi.com","https://chat.qwen.ai","https://www.perplexity.ai",null,null];
const QUESTION_AR="حلّل النص من جهة النحو والصرف والبلاغة والفصاحة والمنطق والقرينة، مع أدلة قابلة للتحقق، ثم اذكر أقوى اعتراض.";
const KEY="mx-react-lab-local-v1";
const blank={topic:BISMILLAH,notes:[],audit:[]};
const read=()=>{try{const x=JSON.parse(localStorage.getItem(KEY));return x&&Array.isArray(x.notes)&&Array.isArray(x.audit)?x:blank}catch{return blank}};
function analyze(source){
  const words=source.match(/[\u0621-\u064A\u0671-\u06D3]+/g)||[];
  const by=new Map();
  words.forEach((w,i)=>by.set(w,[...(by.get(w)||[]),i]));
  return{count:words.length,unique:by.size,sequence:words,repeats:[...by].filter(([,p])=>p.length>1).map(([form,positions])=>({form,positions})),linguistic_validated:false};
}
export default function App(){
 const [data,setData]=useState(read),[selected,setSelected]=useState(0),[active,setActive]=useState("chamber"),[response,setResponse]=useState(""),[source,setSource]=useState(""),[role,setRole]=useState("primary");
 useEffect(()=>{localStorage.setItem(KEY,JSON.stringify(data))},[data]);
 const metric=useMemo(()=>analyze(data.topic),[data.topic]);
 function log(type,detail){setData(v=>({...v,audit:[...v.audit,{type,detail,at:new Date().toISOString()}].slice(-200)}))}
 function record(){if(!response.trim()||!source.trim()){alert("উত্তর এবং উৎস প্রয়োজন");return}const item={id:crypto.randomUUID(),seat:selected,role,response:response.trim(),source:source.trim(),provider_verified:false,accepted:false,at:new Date().toISOString()};setData(v=>({...v,notes:[...v.notes,item].slice(-100),audit:[...v.audit,{type:"user_submitted_response",detail:SEATS[selected],at:item.at}].slice(-200)}));setResponse("");setSource("")}
 async function copyPrompt(){const q=BISMILLAH+"\n"+data.topic+"\n"+QUESTION_AR;try{await navigator.clipboard.writeText(q);log("prompt_copied",SEATS[selected]);alert("আরবি গবেষণা প্রশ্ন কপি হয়েছে")}catch{alert("কপি সম্ভব হয়নি")}}
 const download=()=>{const b=new Blob([JSON.stringify(data,null,2)],{type:"application/json"});const a=document.createElement("a");a.href=URL.createObjectURL(b);a.download="mx-atom-lab-audit.json";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)};
 return <div className="app"><header><div><strong>۞ MX ATOM <span>MAJLIS</span></strong><small>مجلس البحث والتحقيق · REACT LAB</small></div><span className="pill">OFFLINE DEMO</span></header>
 <div className="hero"><div className="basmala" dir="rtl">{BISMILLAH}</div><div className="orb">۞</div><h1>আরবি-প্রধান গবেষণাগার</h1><p>১০টি আসন • মূল উৎস • ভাষাগত গণনা • সত্যভিত্তিক সমালোচনা</p></div>
 <nav>{[["chamber","গবেষণা"],["pattern","প্যাটার্ন"],["audit","অডিট"],["policy","প্রযুক্তি"]].map(([id,label])=><button key={id} className={active===id?"selected":""} onClick={()=>setActive(id)}>{label}</button>)}</nav>
 {active==="chamber"&&<><section><div className="row"><h2>দশ আসনের মজলিস</h2><span className="pill">API: NOT CONNECTED</span></div><div className="seats">{SEATS.map((s,i)=><button key={s} className={selected===i?"chosen":""} onClick={()=>setSelected(i)}><i>{s.slice(0,2)}</i><b>{s}</b><small>{data.notes.filter(x=>x.seat===i).length} নোট</small></button>)}</div><p className="muted">এই পরিচয়-কার্ডগুলো সংশ্লিষ্ট প্রতিষ্ঠানের অনুমোদিত সামাজিক অ্যাকাউন্ট নয়।</p></section>
 <section><h2>{SEATS[selected]} · গবেষক আসন</h2><label>মূল আরবি পাঠ / বিষয়</label><textarea dir="rtl" value={data.topic} onChange={e=>setData(v=>({...v,topic:e.target.value.slice(0,12000)}))}/><div className="row"><button className="gold" onClick={copyPrompt}>গবেষণা প্রশ্ন কপি</button>{URLS[selected]?<a href={URLS[selected]} target="_blank" rel="noopener noreferrer">অফিসিয়াল চ্যাট ↗</a>:<span className="muted">Local model unavailable</span>}</div><label>প্রাপ্ত উত্তর / আলোচনা</label><textarea value={response} onChange={e=>setResponse(e.target.value.slice(0,8000))} placeholder="প্রকৃত উত্তর কপি করে এখানে দিন"/><label>উৎস</label><input value={source} onChange={e=>setSource(e.target.value.slice(0,400))} placeholder="কিতাব, পৃষ্ঠা, টেস্ট রিপোর্ট"/><label>ভূমিকা</label><select value={role} onChange={e=>setRole(e.target.value)}><option value="primary">প্রথম গবেষণা</option><option value="peer_review">স্বাধীন সমালোচনা</option><option value="correction">সংশোধন</option></select><button className="gold block" onClick={record}>সূত্রসহ রেকর্ড করুন</button></section>
 <section><h2>প্রাপ্ত গবেষণা</h2>{!data.notes.length?<p className="muted">কোনো প্রকৃত AI উত্তর জমা নেই।</p>:data.notes.slice().reverse().map(x=><article key={x.id} className="note"><b>{SEATS[x.seat]} · {x.role}</b><p>{x.response}</p><small>উৎস: {x.source} · Unverified user submission</small></article>)}</section></>}
 {active==="pattern"&&<section><h2>النموذج الرياضي</h2><p className="muted">মূল পাঠের surface words, অবস্থান ও পুনরাবৃত্তি; ব্যাকরণ/ঐশী অলৌকিকতা যাচাই নয়।</p><div className="stats"><div><strong>{metric.count}</strong><small>টোকেন</small></div><div><strong>{metric.unique}</strong><small>স্বতন্ত্র রূপ</small></div></div><div className="words" dir="rtl">{metric.sequence.slice(0,80).map((s,i)=><span key={i}>{s}</span>)}</div><h3>পুনরাবৃত্তি ও অবস্থান</h3>{metric.repeats.map(x=><p key={x.form}>{x.form}: {x.positions.map(i=>i+1).join(", ")}</p>)}<p className="muted">সঠিক কারিনা, ই‘রাব ও অলংকার নির্ণয়ের জন্য সূত্রসহ মানুষের পর্যালোচনা প্রয়োজন।</p></section>}
 {active==="audit"&&<section><div className="row"><h2>স্থানীয় অডিট</h2><button onClick={download}>JSON এক্সপোর্ট</button></div><p className="muted">এটি ব্যবহারকারীর ডিভাইসের log, live server-monitoring নয়।</p>{data.audit.length?data.audit.slice().reverse().map((a,i)=><p key={i} className="note"><b>{a.type}</b> · {a.detail}<br/><small>{a.at}</small></p>):"লগ ফাঁকা"}</section>}
 {active==="policy"&&<section><h2>বাস্তব সীমা</h2><p>প্রথম পর্যায়ে local React UI ও আরবি feature explorer। HTTPS, server-side login, signed AI receipts, real private chat, YouTube upload, E2EE এবং live security monitoring এই web demo-তে নেই। Node.js local server শুধুমাত্র আপনার কম্পিউটারে offline-ভাবে চলতে পারে।</p><p className="muted">যে AI-র বক্তব্য নিজে পেস্ট করবেন তা যাচাইকৃত API response নয়; বিশুদ্ধতার র‍্যাংক স্বয়ংক্রিয়ভাবে তৈরি হয় না।</p></section>}
 <footer>الأصلُ في البناءِ المعنى، وفي الفهمِ القرينةُ، وفي التحقّقِ البرهانُ</footer></div>
}
