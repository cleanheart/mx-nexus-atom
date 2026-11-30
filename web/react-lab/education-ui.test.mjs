import {test} from 'node:test';
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {spawn} from 'node:child_process';
import {mkdtempSync,rmSync,readFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import http from 'node:http';
test('browser principal and guardian portal',async()=>{
 const dir=mkdtempSync(join(tmpdir(),'mx-ui-'));const origin='http://127.0.0.1:5173',api='http://127.0.0.1:4180';
 const child=spawn(process.execPath,['education-api.mjs'],{cwd:new URL('.',import.meta.url),env:{...process.env,MX_EDU_DB:join(dir,'db.sqlite'),MX_EDU_SETUP_KEY:'test-only-setup-key-with-24-chars',MX_EDU_PORT:'4180',MX_EDU_ALLOWED_ORIGIN:origin}});
 const server=http.createServer(async(req,res)=>{try{if(req.url.startsWith('/api/')){const chunks=[];for await(const c of req)chunks.push(c);const r=await fetch(api+req.url,{method:req.method,headers:{...req.headers,host:'127.0.0.1:4180'},...(req.method==='POST'?{body:Buffer.concat(chunks)}:{})});res.writeHead(r.status,{'Content-Type':'application/json'});res.end(await r.text())}else{res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'});res.end(readFileSync(new URL('./education.html',import.meta.url)))}}catch{res.writeHead(500);res.end()}});
 let browser;
 try{await new Promise(r=>server.listen(5173,'127.0.0.1',r));let ready=false;for(let i=0;i<100;i++){try{if((await fetch(api+'/api/education/health')).ok){ready=true;break}}catch{}await new Promise(r=>setTimeout(r,50))}assert.ok(ready);
 const call=async(route,body,token)=>{const r=await fetch(api+'/api/education/'+route,{method:'POST',headers:{'Content-Type':'application/json','x-setup-key':'test-only-setup-key-with-24-chars',...(token?{Authorization:'Bearer '+token}:{})},body:JSON.stringify(body)});assert.ok(r.ok);return r.json()};
 const b=await call('bootstrap',{institutionName:'Test school',name:'Principal',email:'p@example.org',password:'principal-test-password'});
 const p=await call('login',{institutionId:b.institutionId,email:'p@example.org',password:'principal-test-password'});
 const s=await call('students',{name:'Child A',grade:'Five'},p.token);
 const g=await call('guardians',{name:'Guardian',email:'g@example.org',temporaryPassword:'guardian-test-password'},p.token);
 await call('guardian-links',{studentId:s.id,guardianId:g.id},p.token);
 browser=await chromium.launch({headless:true});const page=await browser.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
 async function login(email,password){await page.goto(origin);await page.locator('#loginForm [name=institutionId]').fill(b.institutionId);await page.locator('#loginForm [name=email]').fill(email);await page.locator('#loginForm [name=password]').fill(password);await page.locator('#loginForm button').click();await page.locator('#students button').first().waitFor();}
 await login('p@example.org','principal-test-password');assert.ok(await page.locator('#erpPanel').isVisible());await page.locator('#students button').first().click();await page.locator('#printMarks').waitFor();await page.locator('#logout').click();
 await login('g@example.org','guardian-test-password');assert.equal(await page.locator('#erpPanel').isVisible(),false);await page.locator('#students button').first().click();await page.locator('#results .note').first().waitFor();assert.equal(await page.locator('#principalActions').isVisible(),false);assert.deepEqual(errors,[]);
 }finally{await browser?.close();server.closeAllConnections();await new Promise(r=>server.close(r));child.kill();await new Promise(r=>child.once('exit',r));rmSync(dir,{recursive:true,force:true})}
});
