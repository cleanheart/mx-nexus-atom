import React,{useEffect,useRef,useState}from"react";
const KEY="mx-atom-cctv-device-register-v1";
const load=()=>{try{const x=JSON.parse(localStorage.getItem(KEY)||"[]");return Array.isArray(x)?x:[]}catch{return []}};
export default function CCTV(){
 const video=useRef(null),stream=useRef(null);
 const [active,setActive]=useState(false),[error,setError]=useState(""),[cameras,setCameras]=useState(load),[label,setLabel]=useState("প্রধান প্রবেশপথ"),[location,setLocation]=useState(""),[notice,setNotice]=useState("লাইভ পর্যবেক্ষণ চলাকালে সংশ্লিষ্ট ব্যক্তিদের জানাতে হবে।");
 const [events,setEvents]=useState([]);
 function audit(action,detail){setEvents(x=>[...x,{at:new Date().toISOString(),action,detail}].slice(-70))}
 useEffect(()=>{localStorage.setItem(KEY,JSON.stringify(cameras))},[cameras]);
 async function start(){
  setError("");
  if(!window.isSecureContext||!navigator.mediaDevices?.getUserMedia){setError("HTTPS/Android ক্যামেরা অনুমতি প্রয়োজন। এই ডিভাইসে camera API পাওয়া যায়নি।");return}
  try{
   const found=await navigator.mediaDevices.getUserMedia({video:{facingMode:{ideal:"environment"}},audio:false});
   stream.current=found;
   if(video.current){video.current.srcObject=found;await video.current.play()}
   setActive(true);audit("camera_preview_on","permission_approved_local_preview");
  }catch(e){setError("ক্যামেরার অনুমতি বা উপলব্ধতা যাচাই করুন ("+(e?.name||"error")+")");audit("camera_preview_failed",e?.name||"unknown")}
 }
 function stop(){
  if(stream.current){stream.current.getTracks().forEach(x=>x.stop());stream.current=null}
  if(video.current){video.current.pause();video.current.srcObject=null}
  setActive(false);audit("camera_preview_off","tracks_stopped");
 }
 useEffect(()=>()=>{if(stream.current)stream.current.getTracks().forEach(x=>x.stop())},[]);
 function addCamera(e){e.preventDefault();if(!label.trim()||!location.trim())return;setCameras(x=>[...x,{id:Date.now().toString(),label:label.trim(),location:location.trim(),kind:"registry_only",verified:false}].slice(-30));audit("camera_location_registered",label+" / "+location);setLabel("");setLocation("")}
 function exportEvents(){const s=JSON.stringify({cameras,events},null,2);const b=new Blob([s],{type:"application/json"});const u=URL.createObjectURL(b);const a=document.createElement("a");a.href=u;a.download="mx-atom-cctv-audit.json";a.click();setTimeout(()=>URL.revokeObjectURL(u),2000)}
 return <section><h2>📹 CCTV · নিরাপত্তা ব্যবস্থাপনা</h2>
 <p className="muted">**কার্যকর স্থানীয় প্রিভিউ:** Android/Browser অনুমতি দিলে ফোনের ক্যামেরা সরাসরি দেখা যায়। অন্য IP CCTV/NVR-কে প্রকৃত লাইভ সংযোগের জন্য অনুমোদিত নির্মাতার API, সুরক্ষিত ভিডিও gateway এবং প্রতিষ্ঠান-ভিত্তিক authentication প্রয়োজন।</p>
 <div className="notice">ক্যামেরা শুধু বোতাম চাপলে চালু হবে; কখনো গোপন preview বা রেকর্ডিং নয়। শ্রেণিকক্ষ, শিশু, শিক্ষক ও অতিথিদের গোপনীয়তা, নোটিশ ও নিয়ম মেনে ব্যবহার করুন।</div>
 <div style={{borderRadius:16,overflow:"hidden",background:"#030c09",border:"1px solid #446b54",minHeight:160,position:"relative"}}>
 <video ref={video} muted playsInline autoPlay style={{display:active?"block":"none",width:"100%",maxHeight:320,objectFit:"contain"}}/>
 {!active&&<div style={{textAlign:"center",padding:50,color:"#d6c89c"}}>◉ CAMERA OFF — আপনার অনুমতি ছাড়া ভিডিও চালু হবে না</div>}
 </div>
 {error&&<p role="alert" style={{color:"#ffb6a6"}}>{error}</p>}
 <div className="row" style={{marginTop:12}}><button className="gold" onClick={start} disabled={active}>ক্যামেরা লাইভ প্রিভিউ চালু</button><button onClick={stop} disabled={!active}>প্রিভিউ বন্ধ</button></div>
 <h3 style={{marginTop:25}}>প্রতিষ্ঠানের CCTV অবস্থান তালিকা</h3>
 {cameras.map(x=><div key={x.id} className="note"><b>{x.label}</b> · {x.location}<br/><small>নথিভুক্ত; CCTV stream সংযুক্ত নয়</small><button onClick={()=>{setCameras(c=>c.filter(y=>y.id!==x.id));audit("camera_location_deleted",x.label)}}>তালিকা থেকে সরান</button></div>)}
 <form onSubmit={addCamera}><label>ক্যামেরার নাম</label><input required value={label} onChange={e=>setLabel(e.target.value.slice(0,80))} placeholder="প্রধান প্রবেশপথ"/><label>স্থাপনার অবস্থান</label><input required value={location} onChange={e=>setLocation(e.target.value.slice(0,100))} placeholder="গেট / অফিস / করিডোর"/><button className="gold block" type="submit">স্থানীয় CCTV রেজিস্টারে যোগ</button></form>
 <h3>পর্যবেক্ষণ অডিট</h3><p className="muted">এই অ্যাপের সেশন চলাকালে তৈরি স্থানীয় ঘটনা লগ; কেন্দ্রীয় tamper-proof ২৪/৭ নিরাপত্তা নজরদারি নয়।</p>
 <button onClick={exportEvents}>অডিট ও ক্যামেরা তালিকা এক্সপোর্ট</button>
 {events.slice(-8).reverse().map((x,i)=><p key={i} className="muted">{x.at}: {x.action} · {x.detail}</p>)}
 <label>নিরাপত্তা-নোটিশ (ডেমো)</label><textarea value={notice} onChange={e=>setNotice(e.target.value.slice(0,600))}/></section>
}
