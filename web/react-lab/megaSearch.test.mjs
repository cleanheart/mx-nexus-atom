import test from "node:test";
import assert from "node:assert/strict";
import {normalizeSearch,buildSearchIndex,searchIndex,detectQueryIntent} from "./src/megaSearch.js";
const store={
 "mx-atom-school-local-v2":JSON.stringify({institutions:[{id:"sc1",name:"নূর মাদরাসা",country:"বাংলাদেশ",region:"চট্টগ্রাম",about:"আরবি নাহু সরফ",source:"https://example.org"}]}),
 "mx-atom-social-local-v1":JSON.stringify({posts:[{id:"p1",body:"قرينة এবং نحو নিয়ে আলোচনা",citation:"book-1",at:"2026-11-30T01:00:00Z"}]}),
 "mx-atom-business-local-v1":JSON.stringify({offerings:[{id:"b1",title:"আরবি বই",description:"সরফ বই",category:"books",price:0}]}),
 "mx-react-lab-local-v1":JSON.stringify({notes:[{id:"r1",response:"বিসমিল্লাহতে শব্দের সম্পর্ক",source:"study-1",at:"2026-11-30T02:00:00Z"}]}),
 "mx-atom-academy-v1":JSON.stringify({notes:[{id:"a1",model:"Qwen",lesson:"مبتدأ وخبر",source:"source-1"}]})
};
const local={getItem(k){return store[k]??null}};
test("Arabic search normalizes for discovery only",()=>{assert.equal(normalizeSearch("بِسْمِ اللّٰهِ"),normalizeSearch("بسم الله"));assert.equal(normalizeSearch("أَكْمَلْتُ"),normalizeSearch("اكملت"));assert.equal(normalizeSearch("শ্রেণি ১২"),"শ্রেণি 12")});
test("search index combines known models, institutions, course and user entries",()=>{const i=buildSearchIndex(local);assert.ok(i.some(x=>x.type==="institution"&&x.title==="নূর মাদরাসা"));for(const t of ["research","post","business","model","course"])assert.ok(i.some(x=>x.type===t),t)});
test("Bengali institution filter excludes other sources",()=>{const i=buildSearchIndex(local),r=searchIndex(i,"মাদরাসা",{type:"institution"});assert.equal(r.total,1);assert.equal(r.results[0].title,"নূর মাদরাসা");assert.ok(r.results[0].reason.length)});
test("Arabic tashkeel tolerant retrieval",()=>{const i=buildSearchIndex(local),r=searchIndex(i,"نَحْو",{type:"course"});assert.ok(r.total>0)});
test("strict evidence filter excludes unreviewed results",()=>{const i=buildSearchIndex(local),r=searchIndex(i,"মাদরাসা",{status:"verified"});assert.equal(r.total,0)});
test("no match and blank query do not invent AI results",()=>{const i=buildSearchIndex(local);assert.equal(searchIndex(i,"",{}).results.length,0);assert.equal(searchIndex(i,"_zxxyzz_unheard_token_1999",{}).total,0)});
test("query intent is an unverified guess, not authoritative classification",()=>{assert.equal(detectQueryIntent("আমাদের মাদরাসা"),"institution");assert.equal(detectQueryIntent("نحو"),"course");assert.equal(detectQueryIntent(""),null)});
test("corrupted local records are safely ignored",()=>{const broken={getItem(){return "{not-json"}};assert.ok(buildSearchIndex(broken).length>=11)});
test("stored claims remain unverified even if a UI field says accepted",()=>{const x=JSON.parse(store["mx-atom-school-local-v2"]);x.institutions[0].sourceStatus="verified";const copy={...store,"mx-atom-school-local-v2":JSON.stringify(x)};const i=buildSearchIndex({getItem:k=>copy[k]});assert.equal(i.find(x=>x.type==="institution").status,"unverified")});
