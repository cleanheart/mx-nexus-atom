import {chromium} from "playwright";
import {spawn} from "node:child_process";
import {setTimeout as sleep} from "node:timers/promises";
const PORT=4277;
const server=spawn("npm",["run","preview","--","--host","127.0.0.1","--port",String(PORT)],{stdio:"pipe"});
let browser;
async function ready(){for(let i=0;i<70;i++){try{const r=await fetch("http://127.0.0.1:"+PORT+"/");if(r.ok)return}catch{}await sleep(250)}throw Error("React app not serving")}
try{
 await ready();browser=await chromium.launch({headless:true,args:["--no-sandbox"]});
 const page=await browser.newPage({viewport:{width:390,height:844}});
 const jsErrors=[];page.on("pageerror",error=>jsErrors.push(error.message));
 await page.goto("http://127.0.0.1:"+PORT+"/",{waitUntil:"domcontentloaded"});
 await page.getByRole("button",{name:"শিক্ষা",exact:true}).click();
 await page.getByRole("heading",{name:/পাঠশালা/}).first().waitFor();
 await page.getByRole("button",{name:/الاسم.*ইসমের পরিচয়/}).first().click();
 await page.getByText("الْكِتَابُ مُفِيدٌ").first().waitFor();
 await page.getByRole("button",{name:"1. اسم"}).click();
 await page.getByText("✓ সঠিক উত্তর").waitFor();
 await page.getByText("1/16").first().waitFor();
 await page.reload();
 await page.getByRole("button",{name:"শিক্ষা",exact:true}).click();
 await page.getByText("1/16").first().waitFor();
 await page.getByRole("button",{name:/الصرف.*সরফ/}).first().click();
 await page.getByRole("button",{name:/الجذر.*ধাতু ও মূল বর্ণ/}).first().click();
 await page.getByText("كَتَبَ — كِتَابٌ — كَاتِبٌ").first().waitFor();
 await page.getByRole("button",{name:"1. ك ت ب"}).click();
 await page.getByText("2/16").first().waitFor();
 if(jsErrors.length)throw Error(jsErrors.join("; "));
 console.log(JSON.stringify({academy_chromium_e2e:true,lesson_answer:true,progress_persisted:true,subject_switch:true,lessons_completed:2,js_errors:0}));
}catch(e){console.error(e.stack);process.exitCode=1}
finally{if(browser)await browser.close();server.kill("SIGTERM")}
