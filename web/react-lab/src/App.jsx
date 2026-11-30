import PublicHub from "./PublicHub.jsx";
import React,{useEffect,useMemo,useState}from"react";
import Institution from "./Institution.jsx";
import Academy from "./Academy.jsx";
import CCTV from "./CCTV.jsx";
import Social from "./Social.jsx";
import Business from "./Business.jsx";
import SmartFiles from "./SmartFiles.jsx";
import MegaSearch from "./MegaSearch.jsx";
import PersonaAssistant from "./PersonaAssistant.jsx";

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
 const [data,setData]=useState(read),[selected,setSelected]=useState(0),[active,setActive]=useState("home"),[response,setResponse]=useState(""),[source,setSource]=useState(""),[role,setRole]=useState("primary"),[institutionBanner,setInstitutionBanner]=useState(null),[online,setOnline]=useState(navigator.onLine),[session,setSession]=useState(false),[displayName,setDisplayName]=useState(""),[roleMode,setRoleMode]=useState("learner");
 useEffect(()=>{localStorage.setItem(KEY,JSON.stringify(data))},[data]);
 useEffect(()=>{const on=()=>setOnline(navigator.onLine);window.addEventListener("online",on);window.addEventListener("offline",on);return()=>{window.removeEventListener("online",on);window.removeEventListener("offline",on)}},[]);
 const metric=useMemo(()=>analyze(data.topic),[data.topic]);
 function log(type,detail){setData(v=>({...v,audit:[...v.audit,{type,detail,at:new Date().toISOString()}].slice(-200)}))}
 function record(){if(!response.trim()||!source.trim()){alert("উত্তর এবং উৎস প্রয়োজন");return}const item={id:crypto.randomUUID(),seat:selected,role,response:response.trim(),source:source.trim(),provider_verified:false,accepted:false,at:new Date().toISOString()};setData(v=>({...v,notes:[...v.notes,item].slice(-100),audit:[...v.audit,{type:"user_submitted_response",detail:SEATS[selected],at:item.at}].slice(-200)}));setResponse("");setSource("")}
 async function copyPrompt(){const q=BISMILLAH+"\n"+data.topic+"\n"+QUESTION_AR;try{await navigator.clipboard.writeText(q);log("prompt_copied",SEATS[selected]);alert("আরবি গবেষণা প্রশ্ন কপি হয়েছে")}catch{alert("কপি সম্ভব হয়নি")}}
 const download=()=>{const b=new Blob([JSON.stringify(data,null,2)],{type:"application/json"});const a=document.createElement("a");a.href=URL.createObjectURL(b);a.download="mx-atom-lab-audit.json";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)};
 return <div className="app"><header className="academy-header"><div className="academy-brand"><span className="academy-monogram" aria-hidden="true">۞</span><div><strong>মাদরাসাতুল ইসনাদ <span>ওয়াল বাইয়্যিনাহ</span></strong><small lang="ar" dir="rtl">مدرسة الإسناد والبيّنة · MX ATOM</small></div></div><span className="pill connectivity">{online?"◉ অনলাইন":"◉ অফলাইন"}</span></header>
 {active==="home"&&<PublicHub onNavigate={setActive}/>}
 <div className="hero academy-hero"><div className="hero-motif hero-motif-left" aria-hidden="true">۞</div><div className="hero-motif hero-motif-right" aria-hidden="true">۞</div><div className="hero-inner"><div className="hero-eyebrow">✦ KNOWLEDGE • EVIDENCE • HUMANITY ✦</div><div className="basmala" dir="rtl" lang="ar">{BISMILLAH}</div><div className="hero-seal" aria-hidden="true"><span>۞</span></div><h1 lang="ar" dir="rtl" className="academy-arabic-title">مدرسة الإسناد والبيّنة</h1><h2 className="academy-bn-title">মাদরাসাতুল ইসনাদ ওয়াল বাইয়্যিনাহ</h2><p className="academy-subtitle">জ্ঞান আমানতের সঙ্গে · সিদ্ধান্ত প্রমাণের ভিত্তিতে</p><div className="hero-accent-line" aria-hidden="true"><span>◆</span></div><p className="hero-description">আরবিকে মূল রেখে বিশ্বমানের শিক্ষা, প্রমাণভিত্তিক গবেষণা ও মানবকল্যাণের এক উন্মুক্ত ডিজিটাল মজলিস।</p><div className="hero-actions"><a className="gold hero-button" href="./education.html">প্রতিষ্ঠান লগইন ↗</a><button className="gold hero-button" onClick={()=>setActive("academy")}>পাঠশালায় প্রবেশ করুন <span aria-hidden="true">↗</span></button><button className="hero-button outline" onClick={()=>setActive("chamber")}>গবেষণাগার দেখুন</button></div></div></div>
 <nav>{[["home","হোম"],["search","মেগা সার্চ"],["social","সোশ্যাল"],["business","বিজনেস"],["files","ফাইল"],["institutions","প্রতিষ্ঠান"],["academy","শিক্ষা"],["cctv","CCTV"],["chamber","গবেষণা"],["pattern","প্যাটার্ন"],["audit","অডিট"],["policy","প্রযুক্তি"]].map(([id,label])=><button key={id} className={active===id?"selected":""} onClick={()=>setActive(id)}>{label}</button>)}</nav>
 {active==="home"&&<>
 <MegaSearch compact onNavigate={setActive}/>
 <div className="home-section-label"><span>আপনার জ্ঞানযাত্রা</span><small>إِلَى الْعِلْمِ وَالْبَيِّنَةِ</small></div>
 {institutionBanner&&<section className="institute-banner"><small>ACTIVE INSTITUTION · LOCAL PROFILE</small><h2>{institutionBanner.name}</h2><p>{institutionBanner.region} · {institutionBanner.country}</p><span className="pill">দাখিলকৃত তথ্য — সরকারি অনুমোদন যাচাই হয়নি</span></section>}
 <section><h2>স্বাগতম · مرحبًا بكم</h2><p className="muted">ইন্টারনেট ছাড়াই গবেষণা, শিক্ষা, প্রতিষ্ঠান-খাতা ও ব্যক্তিগত নোট চলবে। অনলাইনে অফিশিয়াল AI চ্যাট, বই এবং অনুমোদিত ভিডিও লিংক খুলতে পারবেন; বহু-ব্যবহারকারী ক্লাউড সিঙ্ক এখনো চালু নয়।</p>
 {!session?<div><label>আপনার প্রদর্শিত নাম</label><input value={displayName} onChange={e=>setDisplayName(e.target.value.slice(0,80))} placeholder="গবেষক / শিক্ষার্থী / প্রিন্সিপাল"/><label>অফলাইন ব্যবহারকারী পরিচয়</label><select value={roleMode} onChange={e=>setRoleMode(e.target.value)}><option value="learner">শিক্ষার্থী</option><option value="researcher">গবেষক</option><option value="institution">প্রতিষ্ঠান</option></select><button className="gold block" onClick={()=>{setSession(true);log("offline_session_open",(displayName||"Guest")+" / "+roleMode)}}>অফলাইন সেশনে প্রবেশ</button><p className="muted">এটি ডিভাইসের একটি ডেমো-সেশন, নিরাপদ সার্ভার লগইন নয়।</p></div>:<div className="row"><b>{displayName||"অতিথি"} · {roleMode}</b><button onClick={()=>{setSession(false);log("offline_session_close",displayName)}}>লক করুন</button></div>}
 </section>
 <div className="home-feature-heading"><h2>সেবাসমূহ এক জায়গায়</h2><p>প্রয়োজনীয় বিভাগটি বেছে নিন</p></div><div className="featuretiles">{[["search","⌕","মেগা সার্চ","সমস্ত বিভাগ একসঙ্গে খুঁজুন"],["social","◈","সোশ্যাল ফিড","নিজস্ব পোস্ট, মন্তব্য, শেয়ার"],["business","▣","বিজনেস","দশ সেবা ও অফার"],["files","▤","ফাইল ম্যানেজার","PDF, ছবি, ভিডিও প্রিভিউ"],["institutions","🏫","প্রতিষ্ঠান","দায়িত্ব, রেজিস্টার ও হিসাব"],["academy","📚","AI Education","নাহু-সরফ, কুইজ ও ক্লাস"],["cctv","📹","CCTV","অনুমতিপ্রাপ্ত ক্যামেরা ও অডিট"],["chamber","◈","AI মজলিস","দশ AI-র তুলনামূলক আসন"],["pattern","⌘","আরবি ল্যাঙ্গুয়েজ","গাণিতিক টোকেন ও সম্পর্ক"],["audit","▤","লাইভ-স্টাইল অডিট","ডিভাইসের লোকাল ঘটনা"]].map(([id,icon,name,description])=><button key={id} onClick={()=>setActive(id)}><strong>{icon} {name}</strong><small>{description}</small></button>)}</div>
 <section className="ayah-panel"><div className="eyebrow">আল-কুরআন · সূরা আল-মায়িদাহ ৫:৩</div><h2 dir="rtl" lang="ar">الْيَوْمَ أَكْمَلْتُ لَكُمْ دِينَكُمْ</h2><p>“আজ আমি তোমাদের জন্য তোমাদের দ্বীনকে পূর্ণাঙ্গ করে দিলাম”—সূরা আল-মায়িদাহ ৫:৩-এর অংশ। এটি আল্লাহর বাণী; আমাদের সফটওয়্যার সফলতার দাবি নয়।</p></section>
 </>}
 {active==="search"&&<MegaSearch onNavigate={setActive}/>}
 {active==="social"&&<Social/>}
 {active==="business"&&<Business/>}
 {active==="files"&&<SmartFiles/>}
 {active==="institutions"&&<Institution onInstitutionChange={setInstitutionBanner}/>}
 {active==="academy"&&<Academy/>}
 {active==="cctv"&&<CCTV/>}
 {active==="chamber"&&<><section><div className="row"><h2>দশ আসনের মজলিস</h2><span className="pill">API: NOT CONNECTED</span></div><div className="seats">{SEATS.map((s,i)=><button key={s} className={selected===i?"chosen":""} onClick={()=>setSelected(i)}><i>{s.slice(0,2)}</i><b>{s}</b><small>{data.notes.filter(x=>x.seat===i).length} নোট</small></button>)}</div><p className="muted">এই পরিচয়-কার্ডগুলো সংশ্লিষ্ট প্রতিষ্ঠানের অনুমোদিত সামাজিক অ্যাকাউন্ট নয়।</p></section>
 <section><h2>{SEATS[selected]} · গবেষক আসন</h2><label>মূল আরবি পাঠ / বিষয়</label><textarea dir="rtl" value={data.topic} onChange={e=>setData(v=>({...v,topic:e.target.value.slice(0,12000)}))}/><div className="row"><button className="gold" onClick={copyPrompt}>গবেষণা প্রশ্ন কপি</button>{URLS[selected]?<a href={URLS[selected]} target="_blank" rel="noopener noreferrer">অফিসিয়াল চ্যাট ↗</a>:<span className="muted">Local model unavailable</span>}</div><label>প্রাপ্ত উত্তর / আলোচনা</label><textarea value={response} onChange={e=>setResponse(e.target.value.slice(0,8000))} placeholder="প্রকৃত উত্তর কপি করে এখানে দিন"/><label>উৎস</label><input value={source} onChange={e=>setSource(e.target.value.slice(0,400))} placeholder="কিতাব, পৃষ্ঠা, টেস্ট রিপোর্ট"/><label>ভূমিকা</label><select value={role} onChange={e=>setRole(e.target.value)}><option value="primary">প্রথম গবেষণা</option><option value="peer_review">স্বাধীন সমালোচনা</option><option value="correction">সংশোধন</option></select><button className="gold block" onClick={record}>সূত্রসহ রেকর্ড করুন</button></section>
 <section><h2>প্রাপ্ত গবেষণা</h2>{!data.notes.length?<p className="muted">কোনো প্রকৃত AI উত্তর জমা নেই।</p>:data.notes.slice().reverse().map(x=><article key={x.id} className="note"><b>{SEATS[x.seat]} · {x.role}</b><p>{x.response}</p><small>উৎস: {x.source} · Unverified user submission</small></article>)}</section></>}
 {active==="pattern"&&<section><h2>النموذج الرياضي</h2><p className="muted">মূল পাঠের surface words, অবস্থান ও পুনরাবৃত্তি; ব্যাকরণ/ঐশী অলৌকিকতা যাচাই নয়।</p><div className="stats"><div><strong>{metric.count}</strong><small>টোকেন</small></div><div><strong>{metric.unique}</strong><small>স্বতন্ত্র রূপ</small></div></div><div className="words" dir="rtl">{metric.sequence.slice(0,80).map((s,i)=><span key={i}>{s}</span>)}</div><h3>পুনরাবৃত্তি ও অবস্থান</h3>{metric.repeats.map(x=><p key={x.form}>{x.form}: {x.positions.map(i=>i+1).join(", ")}</p>)}<p className="muted">সঠিক কারিনা, ই‘রাব ও অলংকার নির্ণয়ের জন্য সূত্রসহ মানুষের পর্যালোচনা প্রয়োজন।</p></section>}
 {active==="audit"&&<section><div className="row"><h2>স্থানীয় অডিট</h2><button onClick={download}>JSON এক্সপোর্ট</button></div><p className="muted">এটি ব্যবহারকারীর ডিভাইসের log, live server-monitoring নয়।</p>{data.audit.length?data.audit.slice().reverse().map((a,i)=><p key={i} className="note"><b>{a.type}</b> · {a.detail}<br/><small>{a.at}</small></p>):"লগ ফাঁকা"}</section>}
 {active==="policy"&&<section><h2>বাস্তব সীমা</h2><p>প্রথম পর্যায়ে local React UI ও আরবি feature explorer। HTTPS, server-side login, signed AI receipts, real private chat, YouTube upload, E2EE এবং live security monitoring এই web demo-তে নেই। Node.js local server শুধুমাত্র আপনার কম্পিউটারে offline-ভাবে চলতে পারে।</p><p className="muted">যে AI-র বক্তব্য নিজে পেস্ট করবেন তা যাচাইকৃত API response নয়; বিশুদ্ধতার র‍্যাংক স্বয়ংক্রিয়ভাবে তৈরি হয় না।</p></section>}
 <footer>الأصلُ في البناءِ المعنى، وفي الفهمِ القرينةُ، وفي التحقّقِ البرهانُ</footer>
 <PersonaAssistant onNavigate={setActive}/></div>
}
