import test from "node:test";
import assert from "node:assert/strict";
import {SUBJECTS,totalLessons,lessonById,gradeAnswer,nextIncomplete,progressSummary,subtitleSrt} from "./src/academyCore.js";
test("Arabic-first curriculum contains distinct lessons and subject tracks",()=>{
 assert.equal(SUBJECTS.length,8);assert.equal(totalLessons(),16);
 const ids=SUBJECTS.flatMap(s=>s.lessons.map(l=>l.id));
 assert.equal(new Set(ids).size,16);
 assert.ok(SUBJECTS.every(s=>s.ar&&s.bn&&s.lessons.length>0));
 assert.ok(SUBJECTS.every(s=>s.lessons.every(l=>l.ar&&l.bn&&l.example&&l.explain&&l.q&&l.options.length>=3&&Number.isInteger(l.correct)&&l.source)));
});
test("Exact per-lesson right and wrong quiz scoring",()=>{
 assert.equal(gradeAnswer("nahw-ism",0).correct,true);
 assert.equal(gradeAnswer("nahw-ism",1).correct,false);
 assert.equal(gradeAnswer("sarf-masdar",1).correct,true);
 assert.equal(gradeAnswer("hadith-isnad",0).correct,true);
});
test("Reject unknown lesson and illegal answer indices",()=>{
 for(const [id,choice]of [["not-real",1],["nahw-ism",-1],["nahw-ism",3],["nahw-ism",1.5]]){
  assert.throws(()=>gradeAnswer(id,choice));
 }
});
test("Progress is based on passed unique lessons, not repeated answers",()=>{
 const p={"nahw-ism":{passed:true,attempts:6},"nahw-fiil":{passed:true,attempts:1},"nahw-harf":{passed:false,attempts:12}};
 const r=progressSummary(p);
 assert.deepEqual(r,{completed:2,total:16,percentage:13});
 assert.equal(nextIncomplete("nahw",p).id,"nahw-harf");
 assert.equal(nextIncomplete("missing",p),null);
});
test("Unknown or empty progress is zero",()=>{
 assert.equal(progressSummary({}).completed,0);
 assert.equal(progressSummary(null).percentage,0);
 assert.equal(lessonById("sarf-root").subjectId,"sarf");
});
test("SRT subtitles contain continuous valid timing and preserve Arabic script",()=>{
 const x=subtitleSrt("بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ\nالاسم والفعل");
 assert.match(x,/00:00:00,000 --> 00:00:06,000/);
 assert.match(x,/00:00:06,000 --> 00:00:12,000/);
 assert.match(x,/الاسم والفعل/);
 assert.equal(subtitleSrt(" "), "");
});

test("every curriculum answer is graded correctly",async()=>{const m=await import("./src/academyCore.js");for(const s of m.SUBJECTS)for(const l of s.lessons)for(let i=0;i<l.options.length;i++)assert.equal(m.gradeAnswer(l.id,i).correct,i===l.correct)});
test("backup cannot import fabricated passes or scholarly approval",async()=>{const m=await import("./src/academyCore.js");const r=m.restoreAcademy({schema:"mx-atom-academy-v2",lessonId:"bad",progress:{"nahw-ism":{passed:true}},attempts:[{lessonId:"nahw-ism",choice:1,correct:true}],notes:[{lesson:"example",source:"example",scholarly_approved:true}]});assert.equal(r.progress["nahw-ism"].passed,false);assert.equal(r.notes[0].scholarly_approved,false);assert.equal(r.lessonId,"nahw-ism")});
