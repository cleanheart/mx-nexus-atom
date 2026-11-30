/** بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ
 * User-named, culturally respectful, offline persona assistant command router.
 * This is deterministic software, not remote AI inference or a religious authority.
 */
export const ASSISTANT_MODES=["muslim_brother","teacher","neutral"];
const COMMANDS=[
 {id:"search",path:"search",names:["সার্চ","খুঁজ","অনুসন্ধান","search","بحث"],label:"মেগা সার্চ"},
 {id:"academy",path:"academy",names:["পড়","শেখ","পাঠ","শিক্ষা","নাহু","সরফ","learn","lesson","درس"],label:"AI Education"},
 {id:"institutions",path:"institutions",names:["স্কুল","মাদরাসা","মাদ্রাসা","প্রতিষ্ঠান","principal","institution"],label:"প্রতিষ্ঠান ব্যবস্থাপনা"},
 {id:"chamber",path:"chamber",names:["গবেষণা","ল্যাব","প্রমাণ","রিভিউ","research","audit","بحث"],label:"গবেষণাগার"},
 {id:"social",path:"social",names:["ফিড","পোস্ট","সোশ্যাল","social","post"],label:"সোশ্যাল ফিড"},
 {id:"business",path:"business",names:["বিজনেস","ব্যবসা","সেবা","business","offer"],label:"বিজনেস"},
 {id:"files",path:"files",names:["ফাইল","পিডিএফ","pdf","file","বই"],label:"ফাইল ম্যানেজার"},
 {id:"cctv",path:"cctv",names:["cctv","সিসি","ক্যামেরা","camera"],label:"CCTV"}
];
export function routePersonaCommand(text){
 const input=String(text??"").toLocaleLowerCase().trim().slice(0,400);
 if(!input)return {route:null,reason:"empty"};
 for(const item of COMMANDS)if(item.names.some(k=>{
   const word=k.toLocaleLowerCase();
   if(/^[a-z]+$/.test(word)){
     const escaped=word.replace(/[.*+?^${}()|[\\]\\]/g,"\\ for(const item of COMMANDS)if(item.names.some(k=>input.includes(k.toLocaleLowerCase())))return {route:item.path,reason:"explicit_keyword",label:item.label};");
     return new RegExp("(^|[^a-z])"+escaped+"(?=$|[^a-z])").test(input);
   }
   return input.includes(word);
 }))return {route:item.path,reason:"explicit_keyword",label:item.label};
 return {route:null,reason:"no_supported_command"};
}
export function greetPersona(ownerName,assistantName,mode){
 const who=String(ownerName||"বন্ধু").trim().slice(0,60);
 const name=String(assistantName||"আমার সহকারী").trim().slice(0,60);
 if(mode==="muslim_brother")return `আসসালামু আলাইকুম ${who}। আমি ${name}। আপনার শিক্ষা, অনুসন্ধান ও গবেষণার কাজে সহযোগিতার জন্য আছি। কোনো বিষয়ে নিশ্চিত না হলে তা জানাব।`;
 if(mode==="teacher")return `স্বাগতম ${who}। আমি ${name}, আপনার অধ্যয়ন-সহকারী। কোন বিষয়টি শিখবেন?`;
 return `স্বাগতম ${who}। আমি ${name}। এই অ্যাপের কোন বিভাগে যেতে চান?`;
}
export function respondPersona(text,profile){
 const intent=routePersonaCommand(text);
 if(intent.route)return {text:`${intent.label} বিভাগটি খুলতে পারি। এটি অ্যাপের স্থানীয় কমান্ড, বাহ্যিক AI উত্তর নয়।`,route:intent.route,provider:"offline_rule_engine"};
 const prefix=profile?.mode==="muslim_brother"?"ভাই, ":"";
 return {text:prefix+"এই প্রশ্নের নির্ভরযোগ্য উত্তর আমার অফলাইন নিয়মে নেই। মেগা সার্চে উৎস দেখুন অথবা অনুমোদিত AI সেবা থেকে উত্তর এনে যাচাই করুন।",route:null,provider:"offline_rule_engine"};
}
