/** بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ
 * MX ATOM — Arabic-first offline lesson curriculum, original examples.
 * Pedagogical examples, NOT machine-verified scholarly or Quranic corpus claims.
 */
export const SUBJECTS=[
 {id:"nahw",ar:"النحو",bn:"নাহু",grade:"মৌলিক থেকে মধ্যম",
 lessons:[
  {id:"nahw-ism",ar:"الاسم",bn:"ইসমের পরিচয়",example:"الْكِتَابُ مُفِيدٌ",explain:"الْكِتَابُ একটি বিশেষ্য (اسم)। এই সাধারণ উদাহরণে এটি مبتدأ; مُفِيدٌ হলো خبر।",objective:"ইসম শনাক্ত করা",source:"মৌলিক নাহু শিক্ষার উদাহরণ; নির্দিষ্ট কিতাবের হুবহু উদ্ধৃতি নয়।",q:"الْكِتَابُ مُفِيدٌ বাক্যে الْكِتَابُ কী?",options:["اسم","فعل","حرف"],correct:0,why:"الْكِتَابُ = اسم, এবং এখানে مبتدأ।"},
  {id:"nahw-fiil",ar:"الفعل",bn:"ফে'ল বা ক্রিয়া",example:"كَتَبَ الطَّالِبُ الدَّرْسَ",explain:"كَتَبَ = অতীতে লেখা হয়েছে বোঝানো فعل ماضٍ। الطَّالِبُ এখানে কাজের কর্তা (فاعل)।",objective:"ক্রিয়াপদ ও ফায়েল শনাক্ত করা",source:"মৌলিক নাহুর শিক্ষামূলক উদাহরণ",q:"كَتَبَ কোন পদ?",options:["حرف","فعل ماضٍ","اسم"],correct:1,why:"كَتَبَ হলো فعل ماضٍ।"},
  {id:"nahw-harf",ar:"الحرف",bn:"হরফের কাজ",example:"فِي الْبَيْتِ",explain:"فِي হলো حرف جر; এর পরে الْبَيْتِ مجرور।",objective:"হরফে জার চেনা",source:"মৌলিক নাহুর শিক্ষামূলক উদাহরণ",q:"فِي কোন শ্রেণির শব্দ?",options:["حرف جر","فاعل","خبر"],correct:0,why:"فِي হলো حرف جر।"},
  {id:"nahw-mubtada",ar:"المبتدأ والخبر",bn:"মুবতাদা ও খবর",example:"الْعِلْمُ نُورٌ",explain:"الْعِلْمُ مبتدأ এবং نُورٌ خبر। এটি সাধারণ নামবাচক বাক্যের একটি উদাহরণ।",objective:"জুমলায়ে ইসমিয়্যার দুই অংশ",source:"মৌলিক নাহুর সাধারণ শিক্ষামূলক উদাহরণ",q:"الْعِلْمُ نُورٌ বাক্যের خبر কোনটি?",options:["الْعِلْمُ","نُورٌ","কোনোটিই নয়"],correct:1,why:"نُورٌ হলো خبر।"},
  {id:"nahw-irab",ar:"الإعراب",bn:"ই‘রাবের মৌলিক ধারণা",example:"جَاءَ الْمُعَلِّمُ / رَأَيْتُ الْمُعَلِّمَ",explain:"দুটি উদাহরণে শিক্ষকের নামের শেষ হরকত বাক্যে ভূমিকা বদলানোর সঙ্গে বদলেছে।",objective:"رفع ও نصب পার্থক্য বুঝা",source:"মৌলিক নাহুর শিক্ষামূলক জোড়া উদাহরণ",q:"رَأَيْتُ الْمُعَلِّمَ বাক্যে الْمُعَلِّمَ সাধারণত কোন অবস্থায়?",options:["مرفوع","منصوب","مجرور"],correct:1,why:"এখানে الْمُعَلِّمَ হলো مفعول به منصوب।"},
 ]},
 {id:"sarf",ar:"الصرف",bn:"সরফ",grade:"মৌলিক থেকে মধ্যম",lessons:[
  {id:"sarf-root",ar:"الجذر",bn:"ধাতু ও মূল বর্ণ",example:"كَتَبَ — كِتَابٌ — كَاتِبٌ",explain:"এই তিন শব্দের মধ্যে ك ت ب মূল বর্ণের সম্পর্ক দেখা যায়; রূপের সঙ্গে অর্থের সম্পর্কও অধ্যয়ন করতে হয়।",objective:"ধাতু শনাক্ত",source:"শিক্ষামূলক সরফ উদাহরণ",q:"كَتَبَ শব্দের মূল অক্ষর কোনগুলো?",options:["ك ت ب","ق ر أ","ع ل م"],correct:0,why:"كَتَبَ-র মূল বর্ণ ك، ت، ب।"},
  {id:"sarf-madi",ar:"الماضي",bn:"মাজি",example:"دَرَسَ الطَّالِبُ",explain:"دَرَسَ = সে পড়েছে/পড়েছিল; অতীত ক্রিয়ার একটি রূপ।",objective:"মাজি চেনা",source:"সরফের মৌলিক শিক্ষামূলক উদাহরণ",q:"دَرَسَ কোন কালবাচক রূপ?",options:["ماضٍ","مضارع","أمر"],correct:0,why:"دَرَسَ হলো فعل ماضٍ।"},
  {id:"sarf-mudari",ar:"المضارع",bn:"মুদারে",example:"يَكْتُبُ الطَّالِبُ",explain:"يَكْتُبُ হলো مضارع; বর্তমান বা ভবিষ্যৎ অর্থ প্রসঙ্গ অনুযায়ী প্রকাশ করতে পারে।",objective:"মুদারে শনাক্ত",source:"সরফের মৌলিক শিক্ষামূলক উদাহরণ",q:"يَكْتُبُ কোন ক্রিয়ার রূপ?",options:["ماضٍ","مضارع","مصدر"],correct:1,why:"يَكْتُبُ مضارع।"},
  {id:"sarf-masdar",ar:"المصدر",bn:"মাসদার",example:"كَتَبَ — كِتَابَةٌ",explain:"كِتَابَةٌ হলো 'লেখা' কাজের নাম বা مصدر।",objective:"মাসদার চেনা",source:"সরফের মৌলিক শিক্ষামূলক উদাহরণ",q:"كَتَبَ-এর مصدر কোনটি?",options:["مَكْتُوبٌ","كِتَابَةٌ","يَكْتُبُ"],correct:1,why:"كِتَابَةٌ হলো مصدر।"},
 ]},
 {id:"balagha",ar:"البلاغة",bn:"বালাগাত",grade:"প্রাথমিক",lessons:[
  {id:"bal-context",ar:"مقتضى الحال",bn:"অবস্থান অনুযায়ী কথা",example:"الجوابُ بحسبِ السؤال",explain:"বক্তব্যের রীতি শ্রোতা, উদ্দেশ্য ও প্রসঙ্গ অনুযায়ী হওয়া—বালাগাতের পাঠে গুরুত্বপূর্ণ। এটি শিক্ষামূলক বাক্য।",objective:"শ্রোতা ও প্রসঙ্গ শনাক্ত",source:"বালাগাতের ধারণার শিক্ষামূলক ব্যাখ্যা",q:"বালাগাত বিশ্লেষণে কোন বিষয় গুরুত্বপূর্ণ?",options:["কেবল অক্ষর সংখ্যা","প্রসঙ্গ ও উদ্দেশ্য","কেবল শব্দের দৈর্ঘ্য"],correct:1,why:"প্রসঙ্গ ও উদ্দেশ্যের সঙ্গে প্রকাশের সম্পর্ক দেখতে হয়।"},
  {id:"bal-tashbih",ar:"التشبيه",bn:"তাশবিহ",example:"العِلْمُ كَالنُّورِ",explain:"এখানে كَ দ্বারা জ্ঞানকে আলোর সঙ্গে তুলনা করা হয়েছে।",objective:"তুলনার সংকেত শনাক্ত",source:"শিক্ষামূলক উদাহরণ; কুরআনের উদ্ধৃতি নয়",q:"العِلْمُ كَالنُّورِ-এ তুলনার সংকেত কী?",options:["كَ","العِلْمُ","কোনোটিই নয়"],correct:0,why:"كَ حرف التشبيه।"},
 ]},
 {id:"fasaha",ar:"الفصاحة",bn:"ফাসাহাত",grade:"প্রাথমিক",lessons:[
  {id:"fas-clear",ar:"الوضوح",bn:"স্পষ্ট ভাষা",example:"قُلْ مَا تَعْنِي بِوُضُوحٍ",explain:"শিক্ষামূলক নির্দেশ: বক্তব্যের অর্থ স্পষ্টভাবে প্রকাশ করার চেষ্টা করুন; বাস্তবে ফাসাহাত আরও বিস্তৃত বিষয়।",objective:"অস্পষ্টতা কমানোর প্রয়োজন",source:"নিজস্ব শিক্ষামূলক বক্তব্য",q:"স্পষ্ট বক্তব্যের জন্য কোনটি বেশি সহায়ক?",options:["অপ্রয়োজনীয় দ্ব্যর্থকতা","উদ্দেশ্য ও শব্দার্থের স্পষ্টতা","অর্থ না জেনে শব্দ বাড়ানো"],correct:1,why:"উদ্দেশ্য ও অর্থের স্পষ্টতা গুরুত্বপূর্ণ।"},
 ]},
 {id:"mantiq",ar:"المنطق",bn:"মানতেক",grade:"প্রাথমিক",lessons:[
  {id:"logic-proof",ar:"الدليل والنتيجة",bn:"দলিল ও সিদ্ধান্ত",example:"مقدمة → استدلال → نتيجة",explain:"একটি সিদ্ধান্ত গ্রহণে পূর্বধারণা, যুক্তি ও ফলাফলের সম্পর্ক পৃথক করা দরকার।",objective:"দলিল এবং দাবি আলাদা করা",source:"যুক্তিবিদ্যার সাধারণ শিক্ষামূলক নোট",q:"কোনটি কোনো দাবির সত্যতা যাচাইয়ে প্রয়োজন?",options:["শুধু ভোট","প্রমাণ ও যুক্তির বৈধতা","কেবল আত্মবিশ্বাস"],correct:1,why:"প্রমাণ এবং যুক্তির বৈধতা যাচাই জরুরি।"},
 ]},
 {id:"qarina",ar:"القرينة",bn:"কারিনা",grade:"প্রাথমিক",lessons:[
  {id:"qar-context",ar:"القرينة والسياق",bn:"প্রসঙ্গে অর্থ নির্ধারণ",example:"عَيْنٌ",explain:"عَيْنٌ শব্দের বিভিন্ন অর্থ থাকতে পারে; বাক্যের প্রকৃত প্রেক্ষাপট ও নির্ভরযোগ্য উৎস ছাড়া একটি নির্দিষ্ট অর্থ আরোপ করা যায় না।",objective:"প্রসঙ্গের ভূমিকা",source:"ভাষাবিজ্ঞানের সাধারণ শিক্ষামূলক দৃষ্টান্ত",q:"عَيْنٌ শব্দের নির্দিষ্ট অর্থ কীভাবে ঠিক করবেন?",options:["সব সময় একই অর্থ","কারিনা ও উৎস যাচাই করে","AI-এর সংখ্যাগরিষ্ঠ ভোটে"],correct:1,why:"অর্থ প্রসঙ্গ এবং উৎসের ভিত্তিতে নির্ধারিত হয়।"},
 ]},
 {id:"hadith",ar:"علوم الحديث",bn:"হাদিস গবেষণা",grade:"প্রাথমিক",lessons:[
  {id:"hadith-isnad",ar:"الإسناد والمتن",bn:"সনদ ও মতন",example:"الإسناد / المتن",explain:"সনদ বর্ণনার ধারার তথ্য এবং মতন বর্ণিত পাঠ। মাননির্ণয়ে যোগ্য মুহাদ্দিসের পদ্ধতি ও উৎস প্রয়োজন।",objective:"সনদ-মতন পার্থক্য",source:"হাদিস পরিভাষার মৌলিক শিক্ষামূলক ব্যাখ্যা",q:"متن বলতে কী বোঝায়?",options:["বর্ণনার মূল পাঠ","হিসাবের খাতা","অ্যাপের কোড"],correct:0,why:"متن হলো বর্ণিত পাঠ।"},
 ]},
 {id:"atom",ar:"لغة ATOM",bn:"আরবি ATOM ভাষা",grade:"গবেষণামূলক",lessons:[
  {id:"atom-proof",ar:"الدلالة والبرهان",bn:"ভাষা, অর্থ ও পরীক্ষা",example:"لفظ + قرينة + دليل → حكم مؤقت",explain:"এটি MX ATOM-এর প্রস্তাবিত গবেষণামডেল। কুরআনি গাণিতিক সূত্র প্রমাণিত বা ভাষা পূর্ণাঙ্গ—এমন দাবি নয়।",objective:"পরীক্ষাযোগ্য দাবি তৈরি",source:"MX ATOM গবেষণা-প্রস্তাব",q:"একটি নতুন ভাষাগত নিয়ম গ্রহণের আগে কী দরকার?",options:["মডেলের নাম","পুনরুৎপাদনযোগ্য পরীক্ষা","শুধু সুন্দর নকশা"],correct:1,why:"পুনরুৎপাদনযোগ্য পরীক্ষা ও প্রমাণ দরকার।"}
 ]},
];
export function lessonById(id){for(const s of SUBJECTS){const l=s.lessons.find(x=>x.id===id);if(l)return{...l,subjectId:s.id,subjectBn:s.bn}}return null}
export function totalLessons(){return SUBJECTS.reduce((n,x)=>n+x.lessons.length,0)}
export function gradeAnswer(lessonId,choice){const l=lessonById(lessonId);if(!l||!Number.isInteger(choice)||choice<0||choice>=l.options.length)throw new Error("Invalid lesson response");return {lessonId,choice,correct:choice===l.correct,explanation:l.why}}
export function nextIncomplete(subjectId,progress){const s=SUBJECTS.find(x=>x.id===subjectId);if(!s)return null;return s.lessons.find(x=>progress?.[x.id]?.passed!==true)||null}
export function progressSummary(progress){const completed=SUBJECTS.flatMap(s=>s.lessons).filter(l=>progress?.[l.id]?.passed===true).length;return{completed,total:totalLessons(),percentage:Math.round(100*completed/totalLessons())}}
export function subtitleSrt(script){
 const lines=String(script||"").split(/\r?\n/).map(x=>x.trim()).filter(Boolean).slice(0,100);
 const stamp=n=>"00:"+String(Math.floor(n/60)).padStart(2,"0")+":"+String(n%60).padStart(2,"0")+",000";
 return lines.map((line,i)=>`${i+1}\n${stamp(i*6)} --> ${stamp((i+1)*6)}\n${line}`).join("\n\n");
}

export function restoreAcademy(data){
 if(!data||data.schema!=="mx-atom-academy-v2"||!Array.isArray(data.attempts)||!Array.isArray(data.notes))throw Error("Invalid backup");
 const attempts=[],progress={};
 for(const a of data.attempts.slice(-300)){
  if(!a||!lessonById(a.lessonId))continue;
  try{const score=gradeAnswer(a.lessonId,a.choice);const old=progress[a.lessonId]||{attempts:0,passed:false};
   progress[a.lessonId]={attempts:old.attempts+1,passed:old.passed||score.correct,lastCorrect:score.correct};
   attempts.push({...score,at:typeof a.at==="string"?a.at.slice(0,40):""});
  }catch{}
 }
 const lesson=lessonById(data.lessonId)||lessonById("nahw-ism");
 const str=(v,n)=>typeof v==="string"?v.slice(0,n):"";
 const notes=data.notes.slice(-100).filter(n=>n&&typeof n.lesson==="string"&&typeof n.source==="string").map((n,i)=>({id:"restored-"+i,model:str(n.model,60),pre:str(n.pre,2500),source:str(n.source,300),lesson:str(n.lesson,3000),post:str(n.post,2500),provider_verified:false,scholarly_approved:false}));
 return {subjectId:lesson.subjectId,lessonId:lesson.id,studentName:str(data.studentName,60),schoolGrade:str(data.schoolGrade,40),progress,attempts,notes,audit:[]};
}
