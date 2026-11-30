/**
 * بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ
 * MX ATOM Mega Search — offline, explainable lexical retrieval.
 * Query-time Arabic/Bangla normalization does not alter primary source text.
 * "AI-assisted" in this MVP means explainable intent and fuzzy ranking rules,
 * not a remote LLM call or a claim of semantic/scholarly truth.
 */
export const MODEL_CATALOG=[
 ["ChatGPT","OpenAI","research"],["Claude","Anthropic","research"],
 ["Gemini","Google","research"],["DeepSeek","DeepSeek","coding"],
 ["Grok","xAI","research"],["Kimi","Moonshot","research"],
 ["Qwen","Alibaba","coding"],["Perplexity","Perplexity","web research"],
 ["Google AI Studio","Google","developer interface"],
 ["Flow","Google","video creation"],["Suno","Suno","music creation"]
];
export const COURSES=[
 ["النحو","নাহু","ইসম, ফে'ল, হরফ, ই'রাব, আমিল ও মামুল"],
 ["الصرف","সরফ","ওজন, ধাতু, ماضي, مضارع, مصدر"],
 ["البلاغة","বালাগাত","معاني, بيان, بديع ও অর্থের প্রসঙ্গ"],
 ["الفصاحة","ফাসাহাত","শুদ্ধ প্রকাশ ও শব্দের প্রাঞ্জলতা"],
 ["المنطق","মানতেক","যুক্তি, القضية, القياس, التعريف"],
 ["القرينة","কারিনা","প্রাসঙ্গিক অর্থ নির্ণয় ও উৎস"],
 ["علوم الحديث","হাদিসশাস্ত্র","সনদ, মতন, রাবি ও মতভেদ"],
 ["ATOM","ইউনিভার্সাল ভাষা","typed semantics, test, grammar"]
];
export const TYPES=["all","institution","course","research","post","business","model"];
export const STATUSES=["all","verified","unverified","disputed","needs_review","refuted"];
const AR_DIACRITICS=/[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED]/g;
const BN_DIGITS="০১২৩৪৫৬৭৮৯",EN_DIGITS="0123456789";
export function normalizeSearch(value){
 return String(value??"").normalize("NFKC").toLocaleLowerCase()
   .replace(AR_DIACRITICS,"").replace(/[إأآٱ]/g,"ا").replace(/ى/g,"ي")
   .replace(/ة/g,"ه").replace(/ـ/g,"")
   .replace(/[০-৯]/g,c=>EN_DIGITS[BN_DIGITS.indexOf(c)])
   .replace(/[\p{P}\p{S}]+/gu," ").replace(/\s+/g," ").trim();
}
export function safeRead(storage,key,fallback){
 try{const raw=storage.getItem(key);if(!raw||raw.length>1_000_000)return fallback;return JSON.parse(raw)}catch{return fallback}
}
function record(id,type,title,description,keywords,status="unverified",date="",metadata={}){
 return{id,type,title:String(title||"").slice(0,220),description:String(description||"").slice(0,800),
 keywords:String(keywords||"").slice(0,500),status,date:String(date||""),metadata};
}
export function buildSearchIndex(storage){
 const entries=[];
 MODEL_CATALOG.forEach(([name,source,field])=>entries.push(record("model-"+name,"model",name,source+" · "+field,"AI model provider "+name,"unverified","","provider catalog only")));
 COURSES.forEach(([ar,bn,detail])=>entries.push(record("course-"+ar,"course",bn+" · "+ar,detail,ar+" "+bn+" শিক্ষা syllabus","needs_review")));
 const schools=safeRead(storage,"mx-atom-school-local-v2",{});
 for(const school of (Array.isArray(schools.institutions)?schools.institutions:[]).slice(0,200)){
  if(!school?.name)continue;
  entries.push(record("institution-"+school.id,"institution",school.name,[
   school.about,school.region,school.country,school.infrastructure,school.contact
  ].filter(Boolean).join(" · "),school.source||"", "unverified",school.createdAt||"",{institutionId:school.id}));
 }
 const social=safeRead(storage,"mx-atom-social-local-v1",{});
 for(const post of (Array.isArray(social.posts)?social.posts:[]).slice(0,150)){
  if(post?.body)entries.push(record("post-"+post.id,"post",post.body.slice(0,85),post.body,post.citation||"",
    "unverified",post.at||"",{postId:post.id}));
 }
 const business=safeRead(storage,"mx-atom-business-local-v1",{});
 for(const offer of (Array.isArray(business.offerings)?business.offerings:[]).slice(0,150)){
  if(offer?.title)entries.push(record("business-"+offer.id,"business",offer.title,offer.description,
    offer.category+" "+offer.currency,"unverified","",{offerId:offer.id}));
 }
 const lab=safeRead(storage,"mx-react-lab-local-v1",{});
 for(const item of (Array.isArray(lab.notes)?lab.notes:[]).slice(0,150)){
  if(item?.response)entries.push(record("research-"+item.id,"research",item.response.slice(0,85),
   item.response,item.source||"","needs_review",item.at||"",{modelSeat:item.seat}));
 }
 const academy=safeRead(storage,"mx-atom-academy-v1",{});
 for(const item of (Array.isArray(academy.notes)?academy.notes:[]).slice(0,100)){
  if(item?.lesson)entries.push(record("lesson-"+item.id,"course",(item.model||"AI")+" পাঠ",
   item.lesson+" "+(item.pre||"")+" "+(item.post||""),item.source||"",
   "needs_review",item.at||""));
 }
 return entries;
}
function tokenSimilarity(a,b){
 if(a===b)return 1;
 if(!a||!b)return 0;
 if(b.startsWith(a)||a.startsWith(b))return .8;
 // Edit-distance limited to length 24 to prevent an expensive untrusted query.
 if(a.length>24||b.length>24||Math.abs(a.length-b.length)>2)return 0;
 let previous=Array.from({length:b.length+1},(_,i)=>i);
 for(let i=1;i<=a.length;i++){
  const current=[i];
  for(let j=1;j<=b.length;j++)
   current[j]=Math.min(current[j-1]+1,previous[j]+1,previous[j-1]+(a[i-1]===b[j-1]?0:1));
  previous=current;
 }
 const d=previous[b.length];
 return d<=2?Math.max(0,.58-.13*d):0;
}
export function detectQueryIntent(q){
 const n=normalizeSearch(q);
 if(/(মাদরাসা|মাদ্রাসা|স্কুল|কলেজ|প্রতিষ্ঠান|school|madrasa)/.test(n))return"institution";
 if(/(নাহু|সরফ|ইরাব|ই রাব|بلاغة|نحو|صرف|ক্লাস|পাঠ|grammar)/.test(n))return"course";
 if(/(ai|এআই|মডেল|model|chatgpt|claude|gemini|deepseek)/.test(n))return"model";
 if(/(কেনা|সেবা|বিজনেস|business|কোর্সের দাম)/.test(n))return"business";
 return null;
}
export function searchIndex(index,query,options={}){
 const type=TYPES.includes(options.type)?options.type:"all";
 const status=STATUSES.includes(options.status)?options.status:"all";
 const sort=options.sort==="recent"?"recent":"relevant";
 const phrase=normalizeSearch(query).slice(0,200);
 const terms=phrase.split(" ").filter(Boolean).slice(0,12);
 const intent=detectQueryIntent(query);
 if(!terms.length)return {total:0,results:[],intent,explanation:"শব্দ লিখলে ফলাফল আসবে"};
 const hits=[];
 for(const item of index.slice(0,1500)){
  if(type!=="all"&&item.type!==type)continue;
  if(status!=="all"&&item.status!==status)continue;
  const title=normalizeSearch(item.title),description=normalizeSearch(item.description),keywords=normalizeSearch(item.keywords);
  const words=(title+" "+keywords).split(" ").filter(Boolean).slice(0,100);
  let score=0, matchedTerms=0;const explanations=[];
  if(title.includes(phrase)){score+=13;explanations.push("শিরোনামে সরাসরি মিল")}
  for(const term of terms){
   const scoreBefore=score;
   if(title===term){score+=8;explanations.push("পূর্ণ শব্দ-মিল")}
   else if(title.includes(term)){score+=5;explanations.push("শিরোনামে মিল")}
   else if(keywords.includes(term)){score+=3;explanations.push("ট্যাগ/উৎসে মিল")}
   else if(description.includes(term)){score+=1.5;explanations.push("বিবরণে মিল")}
   else {const close=words.reduce((best,w)=>Math.max(best,tokenSimilarity(term,w)),0);if(close>=.45){score+=close;explanations.push("বানানের কাছাকাছি মিল")}}
   if(score>scoreBefore)matchedTerms++;
  }
  // Long multi-word queries must match most meaningful words; one common term
  // must not turn an otherwise unrelated query into fabricated "relevant" results.
  if(!score||(terms.length>1&&matchedTerms<Math.ceil(terms.length*.6)))continue;
  if(intent===item.type){score+=.5;explanations.push("বিষয়ের সঙ্গে মিল")}
  hits.push({...item,score:+score.toFixed(2),reason:[...new Set(explanations)].slice(0,3)});
 }
 hits.sort((a,b)=>sort==="recent"?
   (String(b.date).localeCompare(String(a.date))||b.score-a.score||a.title.localeCompare(b.title)):
   (b.score-a.score||a.title.localeCompare(b.title)));
 return {total:hits.length,results:hits.slice(0,Math.min(100,options.limit||30)),intent,
 explanation:"মূল পাঠ পরিবর্তন না করে আরবি/বাংলা শব্দ, শিরোনাম, প্রসঙ্গ এবং টাইপ-ফিল্টারের নিয়মভিত্তিক মিল। AI সার্ভার কল নয়।"};
}
