import React,{useEffect,useMemo,useState}from"react";
import {SUBJECTS,lessonById,gradeAnswer,nextIncomplete,progressSummary,subtitleSrt}from"./academyCore.js";

const KEY="mx-atom-academy-v2";
function initial(){return{subjectId:"nahw",lessonId:"nahw-ism",progress:{},attempts:[],notes:[],studentName:"",schoolGrade:"",audit:[]}}
function read(){
 try{
  const x=JSON.parse(localStorage.getItem(KEY)||"null");
  if(x&&typeof x==="object"&&!Array.isArray(x)){
   return{...initial(),...x,
    progress:x.progress&&typeof x.progress==="object"&&!Array.isArray(x.progress)?x.progress:{},
    attempts:Array.isArray(x.attempts)?x.attempts.slice(-300):[],
    notes:Array.isArray(x.notes)?x.notes.slice(-100):[],
    audit:Array.isArray(x.audit)?x.audit.slice(-300):[]};
  }
 }catch{}
 return initial();
}
function downloadText(name,text,type="application/json"){
 const blob=new Blob([text],{type}),url=URL.createObjectURL(blob),a=document.createElement("a");
 a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1200);
}
function noteRecord(model,pre,source,lesson,post){
 return{id:"study-"+Date.now(),model,pre:pre.trim(),source:source.trim(),lesson:lesson.trim(),post:post.trim(),
        at:new Date().toISOString(),provider_verified:false,scholarly_approved:false};
}
export default function Academy(){
 const [state,setState]=useState(read);
 const [choice,setChoice]=useState(null);
 const [model,setModel]=useState("ChatGPT");
 const [pre,setPre]=useState(""),[source,setSource]=useState(""),[lessonScript,setLessonScript]=useState(""),[post,setPost]=useState("");
 const [videoUrl,setVideoUrl]=useState(""),[status,setStatus]=useState("");
 const [started,setStarted]=useState(false);
 const subject=SUBJECTS.find(s=>s.id===state.subjectId)||SUBJECTS[0];
 const selectedLesson=lessonById(state.lessonId)||subject.lessons[0];
 const progress=progressSummary(state.progress);
 const record=state.progress[selectedLesson.id]||null;
 const courseCompleted=subject.lessons.filter(l=>state.progress[l.id]?.passed).length;
 useEffect(()=>{try{localStorage.setItem(KEY,JSON.stringify(state))}catch{setStatus("ফোনে পর্যাপ্ত জায়গা নেই; ব্যাকআপ নিন।")}},[state]);
 function audit(action,details=""){
  return{at:new Date().toISOString(),action,details:String(details).slice(0,150)};
 }
 function chooseSubject(id){
  const next=SUBJECTS.find(s=>s.id===id);if(!next)return;
  setState(v=>({...v,subjectId:id,lessonId:nextIncomplete(id,v.progress)?.id||next.lessons[0].id,
    audit:[...v.audit,audit("subject_open",id)].slice(-300)}));
  setChoice(null);setStarted(false);setStatus("");
 }
 function chooseLesson(id){
  if(!lessonById(id))return;
  setState(v=>({...v,lessonId:id,audit:[...v.audit,audit("lesson_open",id)].slice(-300)}));
  setChoice(null);setStarted(false);setStatus("");
 }
 function submitAnswer(index){
  if(choice!==null)return;
  const score=gradeAnswer(selectedLesson.id,index);
  setChoice(score);
  setState(v=>{
   const old=v.progress[selectedLesson.id]||{attempts:0,passed:false};
   const next={attempts:old.attempts+1,passed:old.passed||score.correct,
    lastCorrect:score.correct,lastAttemptAt:new Date().toISOString()};
   return{...v,progress:{...v.progress,[selectedLesson.id]:next},
    attempts:[...v.attempts,{...score,at:next.lastAttemptAt}].slice(-300),
    audit:[...v.audit,audit("lesson_quiz_answered",selectedLesson.id+":"+score.correct)].slice(-300)};
  });
 }
 function nextLesson(){
  const current=subject.lessons.findIndex(l=>l.id===selectedLesson.id);
  const nxt=subject.lessons[current+1]||nextIncomplete(subject.id,state.progress)||subject.lessons[0];
  chooseLesson(nxt.id);
 }
 function speak(text,lang="ar"){
  if(!text.trim()){setStatus("পড়ার জন্য পাঠ নির্বাচন করুন।");return}
  if(globalThis.MXAndroid?.speak){globalThis.MXAndroid.speak(text.slice(0,3000),lang);setStatus("Android Text-to-Speech-এ পাঠ পাঠানো হয়েছে; ভাষার ভয়েস ইনস্টল থাকা প্রয়োজন।");return}
  if("speechSynthesis" in window){speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(text.slice(0,3000));u.lang=lang==="bn"?"bn-BD":"ar-SA";speechSynthesis.speak(u);setStatus("ডিভাইসে ভয়েস পাঠ শুরু হয়েছে।");return}
  setStatus("এই ডিভাইসে Text-to-Speech পাওয়া যায়নি।");
 }
 function saveStudy(){
  if(!pre.trim()||!source.trim()||!lessonScript.trim()){setStatus("প্রাথমিক উত্তর, উৎস ও শিক্ষা-স্ক্রিপ্ট পূরণ করুন।");return}
  const n=noteRecord(model,pre,source,lessonScript,post);
  setState(v=>({...v,notes:[...v.notes,n].slice(-100),audit:[...v.audit,audit("teacher_student_round_saved",n.model)].slice(-300)}));
  setStatus("স্থানীয়ভাবে ক্লাসের গবেষণা-রাউন্ড সংরক্ষিত। স্বাধীন AI বা মানব যাচাই এখনো হয়নি।");
  setPre("");setPost("");setSource("");setLessonScript("");
 }
 function backup(){
  downloadText("mx-madrasa-education-backup.json",JSON.stringify({
    schema:"mx-atom-academy-v2",exportedAt:new Date().toISOString(),...state
  },null,2));
  setStatus("পাঠশালার ডেটা JSON ব্যাকআপ হিসেবে সংরক্ষণের নির্দেশ দেওয়া হয়েছে।");
 }
 async function restore(e){
  const file=e.target.files?.[0];if(!file)return;
  try{
   if(file.size>2_000_000)throw Error("ব্যাকআপ ২ MB-এর বেশি");
   const data=JSON.parse(await file.text());
   if(data.schema!=="mx-atom-academy-v2"||!Array.isArray(data.notes)||!Array.isArray(data.attempts)||!data.progress||Array.isArray(data.progress))throw Error("অবৈধ ব্যাকআপ");
   if(!confirm("এই ডিভাইসের বর্তমান পাঠশালার অগ্রগতি ব্যাকআপ দিয়ে পরিবর্তন করবেন?"))return;
   setState({...initial(),...data,notes:data.notes.slice(-100),attempts:data.attempts.slice(-300),
    audit:Array.isArray(data.audit)?data.audit.slice(-300):[]});
   setChoice(null);setStatus("ব্যাকআপ পুনরুদ্ধার হয়েছে।"); 
  }catch(err){setStatus("ব্যাকআপ পড়া যায়নি: "+err.message)}
  e.target.value="";
 }
 const yt=videoUrl.trim().match(/^https:\/\/(?:www\.)?(?:(?:youtube\.com\/watch\?v=)|(?:youtu\.be\/))([a-zA-Z0-9_-]{11})(?:[&#?].*)?$/);
 return <div className="mx-academy">
  <section className="academic-banner">
   <div className="eyebrow" lang="ar" dir="rtl">مدرسة الإسناد والبيّنة</div>
   <h2>পাঠশালা · مَدْرَسَةُ الْعِلْمِ</h2>
   <p>নাহু, সরফ, বালাগাত, ফাসাহাত, মানতেক ও কারিনা — নিজের গতিতে শিখুন ও পরীক্ষা দিন।</p>
   <div className="academy-progress"><div><b>{progress.completed}/{progress.total}</b><small>সম্পন্ন পাঠ</small></div><div><b>{progress.percentage}%</b><small>মোট অগ্রগতি</small></div><div><b>{state.attempts.length}</b><small>মোট উত্তর</small></div></div>
   <div className="progress-track" role="progressbar" aria-label="মোট পাঠের অগ্রগতি" aria-valuenow={progress.percentage} aria-valuemin="0" aria-valuemax="100"><span style={{width:progress.percentage+"%"}}/></div>
  </section>
  <section><h2>আমার পাঠশালা প্রোফাইল</h2><div className="two"><label>শিক্ষার্থীর নাম<input aria-label="শিক্ষার্থীর নাম" maxLength={60} value={state.studentName} placeholder="নিজস্ব নাম (ফোনে সংরক্ষিত)" onChange={e=>setState(v=>({...v,studentName:e.target.value}))}/></label><label>শ্রেণি / জামাত<input aria-label="শ্রেণি বা জামাত" maxLength={40} value={state.schoolGrade} placeholder="৬ষ্ঠ শ্রেণি / জামাত" onChange={e=>setState(v=>({...v,schoolGrade:e.target.value}))}/></label></div><p className="muted">এই তথ্য কেবল এই ডিভাইসে। কোনো অনলাইন শিক্ষার্থী অ্যাকাউন্ট বা প্রতিষ্ঠান-স্বীকৃত রেজিস্ট্রেশন নয়।</p></section>
  <section><h2>পাঠ্যবিষয় নির্বাচন</h2><div className="coursegrid" aria-label="বিষয় নির্বাচন">{SUBJECTS.map(s=><button key={s.id} className={subject.id===s.id?"selected":""} onClick={()=>chooseSubject(s.id)}><b lang="ar" dir="rtl">{s.ar}</b><small>{s.bn}</small><span className="course-count">{s.lessons.filter(l=>state.progress[l.id]?.passed).length}/{s.lessons.length}</span></button>)}</div>
  <p className="muted">নির্বাচিত বিষয়: <b>{subject.ar} — {subject.bn}</b> · {subject.grade} · {courseCompleted}/{subject.lessons.length} পাঠ শেষ</p>
  <div className="lesson-list">{subject.lessons.map((l,i)=><button key={l.id} className={"lesson-row "+(selectedLesson.id===l.id?"active":"")} onClick={()=>chooseLesson(l.id)}><span className="lesson-index">{i+1}</span><span><b lang="ar" dir="rtl">{l.ar}</b><small>{l.bn}</small></span><span className="lesson-result">{state.progress[l.id]?.passed?"✓ সম্পন্ন":"পড়া বাকি"}</span></button>)}</div></section>
  <section className="lesson-content"><div className="eyebrow">الدَّرْسُ · পাঠ</div><h2>{selectedLesson.ar} · {selectedLesson.bn}</h2>
   <div className="academy-example" lang="ar" dir="rtl">{selectedLesson.example}</div>
   <h3>শিক্ষকের ব্যাখ্যা</h3><p>{selectedLesson.explain}</p><p><b>শেখার লক্ষ্য:</b> {selectedLesson.objective}</p><p className="muted">উৎসের অবস্থা: {selectedLesson.source}। এটি মূল পাঠ্যগ্রন্থের যাচাইকৃত প্রতিলিপি নয়; শিক্ষামূলক উদাহরণ।</p>
   <div className="row"><button className="gold" onClick={()=>speak(selectedLesson.example,"ar")}>🔊 আরবি উদাহরণ শুনুন</button><button onClick={()=>speak(selectedLesson.explain,"bn")}>🔊 বাংলায় ব্যাখ্যা শুনুন</button></div>
  </section>
  <section><h2>এই পাঠের পরীক্ষা</h2><p><b>প্রশ্ন:</b> {selectedLesson.q}</p><div className="quiz-options">{selectedLesson.options.map((option,i)=><button key={i} disabled={choice!==null} className={choice?.choice===i?"selected-option":""} onClick={()=>submitAnswer(i)}>{i+1}. {option}</button>)}</div>
  {choice&&<div className="notice" role="status"><b>{choice.correct?"✓ সঠিক উত্তর":"সংশোধন প্রয়োজন"}</b><p>{choice.explanation}</p><div className="row"><button className="gold" onClick={nextLesson}>পরের পাঠে যান ↗</button>{!choice.correct&&<button onClick={()=>setChoice(null)}>পুনরায় চেষ্টা করুন</button>}</div></div>}
  {record&&<p className="muted">এই পাঠে {record.attempts} বার পরীক্ষা দিয়েছেন · {record.passed?"অন্তত একবার সঠিক উত্তর ✓":"এখনো উত্তীর্ণ হননি"}।</p>}
  <p className="muted">এই স্কোর স্থানীয় অনুশীলনের ফল, প্রাতিষ্ঠানিক সনদ বা সত্যের নিরঙ্কুশ র‍্যাংক নয়।</p></section>
  <section><h2>AI শিক্ষক–শিক্ষার্থী গবেষণা রাউন্ড</h2><p className="muted">প্রথম উত্তর → উৎস দেখে পাঠদান → পুনঃউত্তর → যাচাই-অপেক্ষমাণ গবেষণা নোট। বাহ্যিক AI API স্বয়ংক্রিয়ভাবে সংযুক্ত নয়; অন্য AI-এর কথোপকথন নিজে পেস্ট করতে হবে।</p>
   <label>AI মডেলের পরিচিতি<select value={model} onChange={e=>setModel(e.target.value)}>{["ChatGPT","Claude","Gemini","DeepSeek","Grok","Kimi","Qwen","Perplexity","Local model"].map(x=><option key={x}>{x}</option>)}</select></label>
   <label>প্রথম AI উত্তর<textarea value={pre} maxLength={2500} onChange={e=>setPre(e.target.value)}/></label>
   <label>বই / সংস্করণ / পৃষ্ঠা / যাচাইযোগ্য উৎস<input value={source} maxLength={300} onChange={e=>setSource(e.target.value)}/></label>
   <label>শিক্ষকের ক্লাসের স্ক্রিপ্ট<textarea dir="rtl" value={lessonScript} maxLength={3000} onChange={e=>setLessonScript(e.target.value)} placeholder="بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ..."/></label>
   <label>পুনঃপরীক্ষার উত্তর<textarea value={post} maxLength={2500} onChange={e=>setPost(e.target.value)}/></label>
   <div className="row"><button className="gold" onClick={saveStudy}>রাউন্ড সংরক্ষণ</button><button onClick={()=>speak(lessonScript,"ar")}>🔊 ক্লাসের স্ক্রিপ্ট শুনুন</button><button onClick={()=>downloadText("mx-lesson.srt",subtitleSrt(lessonScript||selectedLesson.example),"text/plain;charset=utf-8")}>SRT সাবটাইটেল</button></div>
  </section>
  <section><h2>ভিডিও পাঠ ও প্রকাশনা</h2><p className="muted">SRT তৈরি হয়। ব্যবহারকারীর অনুমোদিত YouTube লিংক খোলা যায়। AI ভিডিও তৈরি, অটো-ডাবিং, YouTube upload বা ফিডে স্বয়ংক্রিয় প্রকাশ এখনো সংযুক্ত নয়।</p><label>YouTube ভিডিও লিংক<input type="url" value={videoUrl} onChange={e=>setVideoUrl(e.target.value.slice(0,300))} placeholder="https://www.youtube.com/watch?v=..."/></label>
   {yt&&<button onClick={()=>{const url="https://www.youtube.com/watch?v="+yt[1];if(globalThis.MXAndroid?.openExternal)globalThis.MXAndroid.openExternal(url);else window.open(url,"_blank","noopener,noreferrer")}}>অনুমোদিত ভিডিও ব্রাউজারে খুলুন ↗</button>}
  </section>
  <section><h2>গবেষণা নোট ও ডেটা</h2>{state.notes.length?state.notes.slice().reverse().map(n=><article className="note" key={n.id}><b>{n.model} · যাচাই-অপেক্ষমাণ ক্লাস</b><p>প্রথম উত্তর: {n.pre}</p><p>পাঠ: {n.lesson}</p><p>পুনঃউত্তর: {n.post||"পাওয়া যায়নি"}</p><small>উৎস: {n.source} · Provider identity unverified · Scholarly approval pending</small></article>):<p className="muted">এখনো কোনো AI শিক্ষা-রাউন্ড সংরক্ষিত হয়নি।</p>}
   <div className="row"><button onClick={backup}>পাঠশালার ব্যাকআপ JSON</button><label className="backup-upload">ব্যাকআপ পুনরুদ্ধার<input type="file" accept=".json,application/json" onChange={restore}/></label></div>
   <p className="muted">অ্যাপ মুছে ফেললে স্থানীয় অগ্রগতি হারাতে পারেন; নিয়মিত ব্যাকআপ রাখুন।</p>
   {status&&<p className="notice" role="status">{status}</p>}
  </section>
 </div>;
}
