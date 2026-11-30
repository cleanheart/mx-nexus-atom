import test from "node:test";
import assert from "node:assert/strict";
import {ASSISTANT_MODES,routePersonaCommand,greetPersona,respondPersona} from "./src/personaCore.js";
test("User controls the personal assistant style",()=>{
 assert.deepEqual(ASSISTANT_MODES,["muslim_brother","teacher","neutral"]);
 assert.match(greetPersona("মাহদি","আল-আমিন","muslim_brother"),/আসসালামু আলাইকুম/);
 assert.match(greetPersona("User","Teacher","teacher"),/অধ্যয়ন-সহকারী/);
});
test("Routes real app sections, never imaginary API response",()=>{
 assert.equal(routePersonaCommand("নাহু শিখতে চাই").route,"academy");
 assert.equal(routePersonaCommand("প্রতিষ্ঠানের হিসাব দেখাও").route,"institutions");
 assert.equal(routePersonaCommand("মেগা সার্চ খুলুন").route,"search");
 assert.equal(routePersonaCommand("ক্যামেরা খুলুন").route,"cctv");
 assert.equal(routePersonaCommand("ব্যবসা সেবা").route,"business");
 const response=respondPersona("নাহু শিখতে চাই",{mode:"muslim_brother"});
 assert.equal(response.provider,"offline_rule_engine");
 assert.equal(response.route,"academy");
});
test("Unknown question discloses lack of answer",()=>{
 const x=respondPersona("astronomy 4321 experimental observation",{mode:"muslim_brother"});
 assert.equal(x.route,null);assert.match(x.text,/নির্ভরযোগ্য উত্তর/);
});
test("Blank inputs never invoke external provider",()=>{
 assert.equal(routePersonaCommand("").route,null);
 assert.equal(respondPersona("",{mode:"neutral"}).provider,"offline_rule_engine");
});
