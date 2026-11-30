import React,{useEffect,useRef,useState} from "react";
import {ASSISTANT_MODES,greetPersona,respondPersona} from "./personaCore.js";
const KEY="mx-atom-persona-assistant-v1";
const DEFAULT={owner:"",name:"আমার সহকারী",mode:"muslim_brother",messages:[],enabled:true};
function read(){try{const d=JSON.parse(localStorage.getItem(KEY));return d&&typeof d==="object"?{...DEFAULT,...d,messages:Array.isArray(d.messages)?d.messages.slice(-40):[]}:DEFAULT}catch{return DEFAULT}}
export default function PersonaAssistant({onNavigate}){
 const [profile,setProfile]=useState(read),[open,setOpen]=useState(false),[editing,setEditing]=useState(false),[text,setText]=useState("");
 const end=useRef(null);
 useEffect(()=>{localStorage.setItem(KEY,JSON.stringify(profile))},[profile]);
 useEffect(()=>{if(open)end.current?.scrollIntoView({block:"end",behavior:"smooth"})},[profile.messages.length,open]);
 const name=profile.name.trim()||"আমার সহকারী";
 function say(value){const bridge=globalThis.MXAndroid;if(bridge)bridge.speak(value,"bn");else if("speechSynthesis" in globalThis){const u=new SpeechSynthesisUtterance(value);u.lang="bn-BD";speechSynthesis.speak(u)}}
 function submit(e){e.preventDefault();const input=text.trim().slice(0,400);if(!input)return;const out=respondPersona(input,profile);
  const now=new Date().toISOString();
  setProfile(p=>({...p,messages:[...p.messages,{role:"user",text:input,at:now},{role:"assistant",text:out.text,at:now,provenance:out.provider,route:out.route}].slice(-40)}));
  setText("");
 }
 function configure(e){e.preventDefault();setEditing(false);setProfile(p=>({...p,name:p.name.trim().slice(0,60)||"আমার সহকারী",owner:p.owner.trim().slice(0,60)}))}
 return <div className="persona-widget">
 <button className="persona-fab" aria-expanded={open} aria-label="আমার পার্সোনা সহকারী খুলুন" onClick={()=>setOpen(x=>!x)}><span aria-hidden="true">۞</span><small>{open?"বন্ধ":"সহকারী"}</small></button>
 {open&&<aside className="persona-panel" aria-label="ব্যক্তিগত পার্সোনা সহকারী">
  <div className="persona-head"><div><strong>✦ {name}</strong><small>Offline assistant · ব্যক্তিগত</small></div><div className="row"><button aria-label="সহকারী সেটিংস" onClick={()=>setEditing(x=>!x)}>⚙</button><button aria-label="সহকারী বন্ধ করুন" onClick={()=>setOpen(false)}>✕</button></div></div>
  {editing?<form className="persona-settings" onSubmit={configure}><label>আপনার প্রদর্শিত নাম</label><input maxLength={60} value={profile.owner} onChange={e=>setProfile(p=>({...p,owner:e.target.value}))} placeholder="আপনার নাম"/><label>সহকারীর নাম</label><input maxLength={60} value={profile.name} onChange={e=>setProfile(p=>({...p,name:e.target.value}))} placeholder="সহকারীর নাম"/><label>কথা বলার ধরন</label><select value={profile.mode} onChange={e=>setProfile(p=>({...p,mode:e.target.value}))}><option value="muslim_brother">ভদ্র মুসলিম ভাইয়ের মতো</option><option value="teacher">শিক্ষকের মতো</option><option value="neutral">নিরপেক্ষ সহকারী</option></select><p className="muted">এটি ব্যক্তিগত সম্বোধনের ধরন; সহকারী মানুষ, আলেম বা স্বাধীন ধর্মীয় কর্তৃপক্ষ নয়।</p><button className="gold block" type="submit">সেটিংস সংরক্ষণ</button><button type="button" onClick={()=>{if(confirm("ব্যক্তিগত সহকারীর স্থানীয় বার্তা মুছবেন?"))setProfile(p=>({...p,messages:[]}))}}>বার্তা মুছুন</button></form>:
  <><div className="persona-body"><p className="persona-bubble assistant">{greetPersona(profile.owner,profile.name,profile.mode)}</p>{profile.messages.map((m,i)=><div className={"persona-bubble "+(m.role==="user"?"user":"assistant")} key={i}><span>{m.text}</span>{m.route&&<button className="persona-route" onClick={()=>{onNavigate?.(m.route);setOpen(false)}}>এই বিভাগ খুলুন ↗</button>}{m.provenance&&<small>নিয়মভিত্তিক অফলাইন উত্তর</small>}</div>)}<div ref={end}/></div>
  <form className="persona-compose" onSubmit={submit}><input aria-label="পার্সোনা সহকারীকে লিখুন" placeholder="যেমন: নাহু শিখতে চাই…" value={text} maxLength={400} onChange={e=>setText(e.target.value)}/><button className="gold" type="submit">পাঠান</button></form><div className="persona-tools"><button onClick={()=>say(greetPersona(profile.owner,profile.name,profile.mode))}>🔊 শুনুন</button><button onClick={()=>setEditing(true)}>আমার নামে সহকারী সাজান</button></div><p className="persona-disclosure">কোনো API কল বা গোপন রেকর্ডিং নয়। অনুমোদিত ফ্রি AI provider সংযুক্ত না হওয়া পর্যন্ত এটি স্থানীয় কমান্ড-সহকারী।</p></>}
 </aside>}
 </div>
}
