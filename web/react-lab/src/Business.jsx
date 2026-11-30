import React,{useEffect,useState}from"react";
const KEY="mx-atom-business-local-v1";
const categories=[
["education","🎓","শিক্ষা ও কোর্স"],["books","📖","কিতাব ও পাণ্ডুলিপি"],["research","🔎","গবেষণা সেবা"],["dev","⌘","ডেভেলপার টুল"],["translation","🌐","ভাষা ও অনুবাদ"],
["market","◈","নৈতিক মার্কেটপ্লেস"],["training","✦","প্রশিক্ষণ ও সনদ"],["media","▶","প্রকাশনা ও মিডিয়া"],["events","◉","সম্মেলন"],["collaboration","⌁","ব্যবসায়িক সহযোগিতা"]];
const initial={offerings:[],selected:"education",draft:{title:"",description:"",price:"0",currency:"BDT"}};
function read(){try{const data=JSON.parse(localStorage.getItem(KEY));return data&&Array.isArray(data.offerings)?data:initial}catch{return initial}}
export default function Business(){
 const [data,setData]=useState(read);
 useEffect(()=>{localStorage.setItem(KEY,JSON.stringify(data))},[data]);
 const current=categories.find(x=>x[0]===data.selected)||categories[0];
 const update=(field,value)=>setData(x=>({...x,draft:{...x.draft,[field]:value}}));
 function add(e){e.preventDefault();let d=data.draft;if(!d.title.trim()||!d.description.trim())return;let p=Number(d.price);if(!Number.isFinite(p)||p<0||p>100000000){alert("বৈধ মূল্য দিন");return}
 setData(v=>({...v,offerings:[{id:String(Date.now()),category:v.selected,title:d.title.trim(),description:d.description.trim(),price:p,currency:d.currency,status:"local_draft_not_for_sale"},...v.offerings].slice(0,100),draft:{title:"",description:"",price:"0",currency:"BDT"}}))}
 return <div className="business-area"><div className="section-intro"><div className="eyebrow">MX ATOM · ETHICAL ECONOMY</div><h2>ব্যবসা ও সেবা ব্যবস্থাপনা</h2><p className="muted">দশটি সেবা বিভাগ, প্রস্তাবিত কোর্স ও পণ্যের খসড়া, মূল্যের হিসাব ও রপ্তানি। এখানে বাস্তব বিক্রয়, পেমেন্ট গেটওয়ে অথবা বিজ্ঞাপন আয়ের দাবি নেই।</p></div>
 <div className="business-categories">{categories.map(([id,icon,title])=><button key={id} className={id===data.selected?"current":""} onClick={()=>setData(v=>({...v,selected:id}))}><span>{icon}</span><b>{title}</b><small>লোকাল মডিউল</small></button>)}</div>
 <section><h2>{current[1]} {current[2]}</h2><p className="muted">নিজের ফোনে একটি অনুমোদন-অপেক্ষমাণ অফার লিখুন। অনলাইন প্রকাশ বা ক্রেতাদের চার্জ করতে যথাযথ merchant verification ও নিরাপদ payment gateway প্রয়োজন।</p><form onSubmit={add}><label>সেবার নাম</label><input value={data.draft.title} required maxLength={90} onChange={e=>update("title",e.target.value)}/><label>বিবরণ</label><textarea value={data.draft.description} required maxLength={1300} onChange={e=>update("description",e.target.value)}/><div className="two"><div><label>প্রস্তাবিত মূল্য</label><input type="number" min="0" step="0.01" value={data.draft.price} onChange={e=>update("price",e.target.value)}/></div><div><label>মুদ্রা</label><select value={data.draft.currency} onChange={e=>update("currency",e.target.value)}><option>BDT</option><option>USD</option></select></div></div><button className="gold block" type="submit">খসড়া তালিকায় সংরক্ষণ</button></form></section>
 <section><h2>আমার সেবা ও অফার</h2>{data.offerings.filter(x=>x.category===data.selected).map(o=><article className="note" key={o.id}><h3>{o.title}</h3><p>{o.description}</p><p className="muted">প্রস্তাবিত মূল্য: {o.price.toFixed(2)} {o.currency} · লোকাল খসড়া, বিক্রয় নয়</p><button onClick={()=>setData(v=>({...v,offerings:v.offerings.filter(y=>y.id!==o.id)}))}>খসড়া মুছুন</button></article>)}{!data.offerings.some(x=>x.category===data.selected)&&<p className="muted">এই বিভাগে এখনো কোনো অফার নেই।</p>}</section>
 </div>
}
