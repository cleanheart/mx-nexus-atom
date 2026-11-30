import {test} from 'node:test';
import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import {mkdtempSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import path from 'node:path';
const dir=mkdtempSync(path.join(tmpdir(),'mx-education-'));
const port=22000+Math.floor(Math.random()*1000);
const base='http://127.0.0.1:'+port+'/api/education';
const child=spawn(process.execPath,['education-api.mjs'],{cwd:new URL('.',import.meta.url),env:{...process.env,MX_EDU_DB:path.join(dir,'test.sqlite'),MX_EDU_PORT:String(port),MX_EDU_SETUP_KEY:'test-only-setup-key-with-24-chars'},stdio:'pipe'});
async function request(endpoint,body,token,bootstrap=false){const r=await fetch(base+endpoint,{method:body?'POST':'GET',headers:{...(body?{'Content-Type':'application/json'}:{}),...(token?{'Authorization':'Bearer '+token}:{}),...(bootstrap?{'x-setup-key':'test-only-setup-key-with-24-chars'}:{})},...(body?{body:JSON.stringify(body)}:{})});return {code:r.status,data:await r.json()}}
try {
 let ready=false;for(let i=0;i<100;i++){try{if((await request('/health')).code===200){ready=true;break}}catch{}await new Promise(r=>setTimeout(r,35))}
 if(!ready)throw Error('Education API failed to start');
 test('principal and guardian access boundaries',async()=>{
 const boot=await request('/bootstrap',{institutionName:'Demo school',name:'Principal',email:'principal@example.org',password:'principal-test-passphrase'},null,true);
 assert.equal(boot.code,201);const institutionId=boot.data.institutionId;
 const login=await request('/login',{institutionId,email:'principal@example.org',password:'principal-test-passphrase'});assert.equal(login.code,200);const p=login.data.token;
 const a=await request('/students',{name:'Student A',grade:'Five'},p),b=await request('/students',{name:'Student B',grade:'Six'},p);
 assert.equal(a.code,201);assert.equal(b.code,201);
 const g=await request('/guardians',{name:'Guardian',email:'guardian@example.org',temporaryPassword:'guardian-test-passphrase'},p);assert.equal(g.code,201);
 assert.equal((await request('/guardian-links',{guardianId:g.data.id,studentId:a.data.id},p)).code,201);
 const account=await request('/login',{institutionId,email:'guardian@example.org',password:'guardian-test-passphrase'});assert.equal(account.code,200);const token=account.data.token;
 const children=await request('/students',undefined,token);assert.deepEqual(children.data.students.map(x=>x.id),[a.data.id]);
 assert.equal((await request('/students',{name:'Injected',grade:'Seven'},token)).code,403);
 assert.equal((await request('/attendance?studentId='+b.data.id,undefined,token)).code,403);
 assert.equal((await request('/fees?studentId='+b.data.id,undefined,token)).code,403);
 assert.equal((await request('/attendance',{studentId:a.data.id,day:'2026-11-30',status:'present'},p)).code,200);
 assert.equal((await request('/attendance?studentId='+a.data.id,undefined,token)).data.attendance.length,1);
 assert.equal((await request('/fees',{studentId:a.data.id,title:'Tuition',amountMinor:35000,dueDate:'2026-12-15'},p)).code,201);
 assert.equal((await request('/fees?studentId='+a.data.id,undefined,token)).data.fees[0].amount,35000);
 const allFees=await request('/fees?studentId='+a.data.id,undefined,token);const feeId=allFees.data.fees[0].id;
 assert.equal((await request('/fee-payments',{feeId,amountMinor:10000},token)).code,403);
 assert.equal((await request('/fee-payments',{feeId,amountMinor:10000},p)).code,200);
 assert.equal((await request('/fees?studentId='+a.data.id,undefined,token)).data.fees[0].paid,10000);
 const report=await request('/erp/reports',undefined,p);assert.equal(report.data.trialDebit,report.data.trialCredit);assert.equal(report.data.income,35000);assert.equal(report.data.assets,35000);
 const journal={day:'2026-11-30',reference:'expense-1',memo:'Books',lines:[{code:'5000',debit:5000,credit:0},{code:'1000',debit:0,credit:5000}]};
 assert.equal((await request('/erp/journal',journal,token)).code,403);
 assert.equal((await request('/erp/journal',{...journal,lines:[journal.lines[0],{...journal.lines[1],credit:4000}]},p)).code,400);
 const j=await request('/erp/journal',journal,p);assert.equal(j.code,200);
 assert.equal((await request('/erp/journal',journal,p)).code,409);
 assert.equal((await request('/erp/reverse',{id:j.data.id,day:'2026-11-30',reason:'Correction'},p)).code,200);
 assert.equal((await request('/erp/reverse',{id:j.data.id,day:'2026-11-30',reason:'Duplicate'},p)).code,400);
 const e=await request('/erp/exams',{title:'Final',grade:'Five',subject:'Math',maximum:100,pass:40},p);assert.equal(e.code,200);
 const examId=e.data.id;
 assert.equal((await request('/erp/marks',{examId,studentId:a.data.id,score:101},p)).code,400);
 assert.equal((await request('/erp/marks',{examId,studentId:b.data.id,score:80},p)).code,400);
 assert.equal((await request('/erp/publish',{examId},p)).code,400);
 assert.equal((await request('/erp/marks',{examId,studentId:a.data.id,score:80},p)).code,200);
 assert.equal((await request('/erp/results?studentId='+a.data.id,undefined,token)).data.results.length,0);
 assert.equal((await request('/erp/publish',{examId},p)).code,200);
 assert.equal((await request('/erp/results?studentId='+a.data.id,undefined,token)).data.results[0].score,80);
 assert.equal((await request('/erp/results?studentId='+b.data.id,undefined,token)).code,403);
 assert.equal((await request('/erp/marks',{examId,studentId:a.data.id,score:90},p)).code,400);
 assert.equal((await request('/logout',{},token)).code,200);
 assert.equal((await request('/students',undefined,token)).code,401);
 });
}finally{setTimeout(()=>{child.kill();rmSync(dir,{recursive:true,force:true})},10000)}
