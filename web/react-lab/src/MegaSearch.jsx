import React,{useEffect,useMemo,useState}from"react";
import {buildSearchIndex,searchIndex,detectQueryIntent,TYPES,STATUSES}from"./megaSearch.js";

const labels={
 all:"সব বিভাগ",institution:"🏫 প্রতিষ্ঠান",course:"📚 শিক্ষা ও কোর্স",
 research:"◈ গবেষণা",post:"✎ সোশ্যাল পোস্ট",
 business:"▣ ব্যবসা",model:"◇ AI মডেল",
 verified:"দলিলসহ অনুমোদিত",unverified:"যাচাই হয়নি",disputed:"মতভেদ রয়েছে",
 needs_review:"যাচাই প্রয়োজন",refuted:"প্রমাণে খণ্ডিত"};
const empty={term:"",type:"all",status:"all",sort:"relevant"};
export default function MegaSearch({onNavigate,compact=false}){
 const [term,setTerm]=useState(""),[type,setType]=useState("all"),[status,setStatus]=useState("all"),
 [sort,setSort]=useState("relevant"),[advanced,setAdvanced]=useState(false),[index,setIndex]=useState([]),
 [active,setActive]=useState(null),[refresh,setRefresh]=useState(0),[history,setHistory]=useState([]);
 const refreshIndex=()=>{try{setIndex(buildSearchIndex(localStorage))}catch{setIndex([])}};
 useEffect(()=>{refreshIndex();const fn=()=>refreshIndex();window.addEventListener("storage",fn);window.addEventListener("focus",fn);return()=>{window.removeEventListener("storage",fn);window.removeEventListener("focus",fn)}},[refresh]);
 const result=useMemo(()=>searchIndex(index,term,{type,status,sort,limit:50}),[index,term,type,status,sort]);
 const suggested=detectQueryIntent(term);
 function open(entry){setActive(entry);setHistory(h=>[entry.title,...h.filter(x=>x!==entry.title)].slice(0,5))}
 function navigate(entry){
  const routes={institution:"institutions",course:"academy",research:"chamber",post:"social",business:"business",model:"chamber"};
  if(onNavigate&&routes[entry.type])onNavigate(routes[entry.type]);
 }
 return <div className={"mega-search "+(compact?"compact":"")}>
 <div className="mega-shell">
  <div className="mega-topline"><span>⌕ MEGA SEARCH</span><span>Arabic-first · Offline index</span></div>
  {!compact&&<><h2>এক অনুসন্ধানে জ্ঞানের জগৎ</h2><p>প্রতিষ্ঠান, পাঠ, গবেষণা, পোস্ট, AI ও ব্যবসা—সব এক জায়গায়।</p></>}
  <div className="mega-entry"><span aria-hidden="true" className="mega-icon">⌕</span><input type="search" aria-label="মেগা সার্চ" placeholder="নাহু, সরফ, মাদরাসা, البحث, AI..." value={term} maxLength={200} onChange={e=>setTerm(e.target.value)}/>{term&&<button aria-label="অনুসন্ধান মুছুন" onClick={()=>{setTerm("");setActive(null)}}>✕</button>}<button className="mega-filter-trigger" aria-expanded={advanced} onClick={()=>setAdvanced(v=>!v)}>⚙ <span>ফিল্টার</span></button></div>
  <div className="mega-fastfilters" role="group" aria-label="দ্রুত অনুসন্ধান বিভাগ">{TYPES.map(t=><button key={t} className={t===type?"on":""} onClick={()=>setType(t)}>{labels[t]}</button>)}</div>
  {advanced&&<div className="mega-advanced"><label>যাচাইয়ের অবস্থা<select aria-label="যাচাইয়ের অবস্থা" value={status} onChange={e=>setStatus(e.target.value)}>{STATUSES.map(s=><option value={s} key={s}>{labels[s]||"সব অবস্থা"}</option>)}</select></label><label>ফলাফলের ক্রম<select aria-label="ফলাফলের ক্রম" value={sort} onChange={e=>setSort(e.target.value)}><option value="relevant">প্রাসঙ্গিকতা</option><option value="recent">সাম্প্রতিক</option></select></label><button onClick={()=>{setType("all");setStatus("all");setSort("relevant")}}>ফিল্টার রিসেট</button><button onClick={()=>setRefresh(x=>x+1)}>স্থানীয় তথ্য পুনঃসূচিকরণ</button></div>}
  <div className="mega-meta"><span>{term.trim()?result.total+" টি মিল পাওয়া গেছে":"লিখুন, ফলাফল খুঁজে দেখুন"}</span><span>◎ কোনো পেইড API নেই</span></div>
  {suggested&&term.trim()&&<div className="mega-suggestion">অনুসন্ধানের সম্ভাব্য বিভাগ: <b>{labels[suggested]}</b> · অনুমান, নিশ্চিত শ্রেণিবিন্যাস নয়</div>}
  {term.trim()&&<div className="mega-results" aria-live="polite">
   {result.results.map(x=><article key={x.id} className="mega-hit"><button className="mega-hit-main" onClick={()=>open(x)}><div className="mega-hit-row"><b>{x.title}</b><span className="mega-kind">{labels[x.type]}</span></div><p>{x.description||"সংক্ষিপ্ত বিবরণ নেই"}</p><div className="mega-reasons">{x.reason.map(r=><span key={r}>{r}</span>)}</div><small>{labels[x.status]||"যাচাই প্রয়োজন"} · প্রাসঙ্গিকতা {x.score}</small></button>{active?.id===x.id&&<div className="mega-detail"><p><b>উৎসের অবস্থা:</b> {labels[x.status]||"যাচাই বাকি"} — ফলাফলে আসা মানেই তথ্য সত্য নয়।</p><p><b>উদ্ধৃতির প্রসঙ্গ:</b> {x.keywords||"নেই"}</p><button className="gold" onClick={()=>navigate(x)}>এই বিভাগে যান ↗</button></div>}</article>)}
   {!result.results.length&&<div className="mega-nohit">এই ফোনের তালিকায় মিল পাওয়া যায়নি। অন্য বানান বা বিভাগ দিয়ে চেষ্টা করুন।</div>}
   {result.total>result.results.length&&<small className="muted">প্রথম {result.results.length}টি ফল দেখানো হয়েছে। অনুসন্ধান আরও নির্দিষ্ট করুন।</small>}
  </div>}
  {!term.trim()&&<div className="mega-empty"><div className="mega-topics">{["النحو","الصرف","البلاغة","মাদরাসা","AI","গবেষণা"].map(s=><button key={s} onClick={()=>setTerm(s)}>{s}</button>)}</div><small>এই ডিভাইসের রেকর্ড ও অ্যাপের অন্তর্নির্মিত পাঠ খোঁজা হবে। বিশ্বব্যাপী ওয়েব সার্চ বা সত্য যাচাই এখনো সংযুক্ত নয়।</small></div>}
 </div>
 </div>
}
