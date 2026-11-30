import {chromium} from "playwright";
import {spawn} from "node:child_process";
import {setTimeout as sleep} from "node:timers/promises";

const PORT=4275;
const server=spawn("npm",["run","preview","--","--host","127.0.0.1","--port",String(PORT)],{stdio:"pipe"});
let browser, failed=false;
function assert(ok,msg){if(!ok)throw Error(msg)}
async function ready(){for(let n=0;n<50;n++){try{const r=await fetch("http://127.0.0.1:"+PORT+"/");if(r.ok)return}catch{}await sleep(200)}throw Error("Preview server did not start")}
try{
 await ready();
 browser=await chromium.launch({headless:true,args:["--no-sandbox"]});
 const page=await browser.newPage({viewport:{width:390,height:844}});
 const errors=[];page.on("pageerror",e=>errors.push(e.message));
 await page.goto("http://127.0.0.1:"+PORT+"/",{waitUntil:"domcontentloaded"});
 await page.getByText("স্বাগতম").first().waitFor({timeout:12000});
 assert(await page.getByRole("button",{name:"প্রতিষ্ঠান",exact:true}).count()===1,"Missing institution navigation");
 await page.getByRole("button",{name:"প্রতিষ্ঠান",exact:true}).click();
 await page.getByRole("heading",{name:"শিক্ষা-প্রতিষ্ঠান ব্যবস্থাপনা"}).waitFor();
 // Create an offline institution and verify its banner and shortcuts.
 const registration=page.locator("section").filter({has:page.getByRole("heading",{name:"নতুন প্রতিষ্ঠান নথিভুক্তি"})});
 await registration.locator("form input").nth(0).fill("MX Demo Madrasa");
 await registration.locator("form input").nth(1).fill("চট্টগ্রাম");
 await registration.locator("form input").nth(3).fill("https://example.edu.bd");
 await page.getByRole("button",{name:"প্রতিষ্ঠান ডেমো-রেজিস্টারে যোগ"}).click();
 await page.getByText("MX Demo Madrasa").first().waitFor();
 assert(await page.getByRole("button",{name:"হিসাব"}).count()===1,"No institutional finance shortcut");
 await page.getByRole("button",{name:"হিসাব"}).click();
 await page.getByText("হিসাব ও পেমেন্ট রেজিস্টার").waitFor();
 // Switch identity to principal demo and test a real local ledger entry.
 await page.getByLabel("ডেমো ভূমিকা").selectOption("principal_demo");
 await page.getByRole("button",{name:"স্থানীয় ডেমোতে প্রবেশ"}).click();
 const finance=page.locator("section").filter({has:page.getByRole("heading",{name:"হিসাব ও পেমেন্ট রেজিস্টার"})});
 await finance.locator("form input").nth(0).fill("Test receipt");
 await finance.locator("form input").nth(1).fill("125");
 await page.getByRole("button",{name:"হিসাব রেকর্ড করুন"}).click();
 await page.getByText("Test receipt").waitFor();
 await page.getByRole("button",{name:"শিক্ষা",exact:true}).click();
 await page.getByText("AI Education").first().waitFor();
 await page.getByRole("button",{name:"CCTV",exact:true}).click();
 await page.getByText("CCTV · নিরাপত্তা ব্যবস্থাপনা").waitFor();
 assert(await page.getByText("CAMERA OFF").count()>0,"CCTV should not secretly be on");
 await page.getByRole("button",{name:"গবেষণা",exact:true}).click();
 await page.getByText("দশ আসনের মজলিস").waitFor();
 await page.reload();
 await page.getByRole("button",{name:"প্রতিষ্ঠান",exact:true}).click();
 await page.getByText("MX Demo Madrasa").first().waitFor();
 assert(errors.length===0,"React runtime exceptions: "+errors.join("; "));
 console.log(JSON.stringify({ui_smoke:true,offline_institution:true,local_ledger:true,academy:true,cctv_tab:true,lab:true,local_persistence:true,js_errors:errors.length}));
}catch(e){failed=true;console.error(e.stack)}
finally{if(browser)await browser.close();server.kill("SIGTERM")}
if(failed)process.exitCode=1;
