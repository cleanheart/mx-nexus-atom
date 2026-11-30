import {createERP} from './education-erp.mjs';
import http from 'node:http';
import {DatabaseSync} from 'node:sqlite';
import {randomBytes,scryptSync,timingSafeEqual,createHash} from 'node:crypto';
import path from 'node:path';
const db=new DatabaseSync(process.env.MX_EDU_DB||path.resolve('education.sqlite'));
db.exec(`PRAGMA foreign_keys=ON; PRAGMA journal_mode=WAL;
CREATE TABLE IF NOT EXISTS schools(id TEXT PRIMARY KEY,name TEXT);
CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY,school TEXT REFERENCES schools(id),name TEXT,email TEXT,role TEXT CHECK(role IN ('principal','guardian')),pass TEXT,UNIQUE(school,email));
CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY,uid TEXT REFERENCES users(id),expires INTEGER);
CREATE TABLE IF NOT EXISTS students(id TEXT PRIMARY KEY,school TEXT REFERENCES schools(id),name TEXT,grade TEXT);
CREATE TABLE IF NOT EXISTS links(guardian TEXT REFERENCES users(id),student TEXT REFERENCES students(id),PRIMARY KEY(guardian,student));
CREATE TABLE IF NOT EXISTS attendance(student TEXT REFERENCES students(id),day TEXT,status TEXT,PRIMARY KEY(student,day));
CREATE TABLE IF NOT EXISTS fees(id TEXT PRIMARY KEY,student TEXT REFERENCES students(id),title TEXT,amount INTEGER,paid INTEGER DEFAULT 0,due TEXT);
CREATE TABLE IF NOT EXISTS audit(id TEXT PRIMARY KEY,school TEXT,actor TEXT,action TEXT,at TEXT);`);
const erp=createERP(db);
const id=()=>randomBytes(16).toString('hex');
const hash=s=>createHash('sha256').update(s).digest('hex');
const password=p=>{const salt=randomBytes(16);return salt.toString('hex')+':'+scryptSync(p,salt,64).toString('hex')};
const match=(p,h)=>{try{const [s,v]=h.split(':');const a=scryptSync(p,Buffer.from(s,'hex'),64),b=Buffer.from(v,'hex');return a.length===b.length&&timingSafeEqual(a,b)}catch{return false}};
const get=(q,...x)=>db.prepare(q).get(...x);
const all=(q,...x)=>db.prepare(q).all(...x);
const run=(q,...x)=>db.prepare(q).run(...x);
const text=(v,n=120)=>{if(typeof v!=='string'||!v.trim()||v.length>n)throw [400,'Valid text required'];return v.trim()};
const mail=v=>{const a=text(v,254).toLowerCase();if(!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(a))throw [400,'Valid email required'];return a};
const strong=v=>{if(typeof v!=='string'||v.length<12||v.length>128)throw [400,'Password: 12–128 characters'];return v};
const result=(res,status,obj)=>{res.writeHead(status,{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY','Referrer-Policy':'no-referrer'});res.end(JSON.stringify(obj))};
async function parse(req){let s='';for await(const chunk of req){s+=chunk;if(s.length>16000)throw [413,'Request too large']}try{return JSON.parse(s||'{}')}catch{throw [400,'Invalid JSON']}}
function record(u,action){run('INSERT INTO audit VALUES(?,?,?,?,?)',id(),u.school,u.id,action,new Date().toISOString())}
function auth(req){const h=req.headers.authorization||'',token=h.startsWith('Bearer ')?h.slice(7):'';if(!/^[a-f0-9]{64}$/.test(token))throw [401,'Login required'];const u=get('SELECT u.id,u.school,u.name,u.email,u.role FROM sessions s JOIN users u ON u.id=s.uid WHERE s.token=? AND s.expires>?',hash(token),Date.now());if(!u)throw [401,'Session expired'];return u}
function principal(u){if(u.role!=='principal')throw [403,'Principal required']}
function student(u,s){const st=get('SELECT * FROM students WHERE id=? AND school=?',text(s,60),u.school);if(!st)throw [404,'Student not found'];if(u.role==='guardian'&&!get('SELECT 1 FROM links WHERE guardian=? AND student=?',u.id,s))throw [403,'Guardian access denied'];return st}
const attempts=new Map();
function throttle(ip){const e=attempts.get(ip);if(e?.until>Date.now())throw [429,'Too many login attempts']}
export async function handler(req,res){try{
if(req.headers.origin&&req.headers.origin!==(process.env.MX_EDU_ALLOWED_ORIGIN||'http://127.0.0.1:5173'))throw [403,'Cross-origin request denied'];
const u=new URL(req.url,'http://localhost'),p=u.pathname,m=req.method;
if(m==='GET'&&p==='/api/education/health')return result(res,200,{ok:true});
if(m==='POST'&&p==='/api/education/bootstrap'){
if(get('SELECT 1 FROM users LIMIT 1'))throw [403,'Setup closed'];
const key=process.env.MX_EDU_SETUP_KEY;if(!key||key.length<24||req.headers['x-setup-key']!==key)throw [403,'Setup key required'];
const b=await parse(req),school=id(),uid=id(),name=text(b.institutionName),person=text(b.name),email=mail(b.email),pwd=strong(b.password);
db.exec('BEGIN IMMEDIATE');try{if(get('SELECT 1 FROM users LIMIT 1'))throw [403,'Setup closed'];run('INSERT INTO schools VALUES(?,?)',school,name);run('INSERT INTO users VALUES(?,?,?,?,?,?)',uid,school,person,email,'principal',password(pwd));db.exec('COMMIT')}catch(e){db.exec('ROLLBACK');throw e}return result(res,201,{institutionId:school});
}
if(m==='POST'&&p==='/api/education/login'){
const ip=req.socket.remoteAddress||'local';throttle(ip);const b=await parse(req),school=text(b.institutionId,60),email=mail(b.email),pwd=text(b.password,128);
const a=get('SELECT * FROM users WHERE school=? AND email=?',school,email);
if(!a||!match(pwd,a.pass)){const e=attempts.get(ip)||{count:0};e.count++;if(e.count>=8){e.count=0;e.until=Date.now()+900000}attempts.set(ip,e);throw [401,'Invalid credentials']}
attempts.delete(ip);const token=randomBytes(32).toString('hex');run('INSERT INTO sessions VALUES(?,?,?)',hash(token),a.id,Date.now()+43200000);record(a,'login');return result(res,200,{token,user:{id:a.id,school:a.school,name:a.name,email:a.email,role:a.role}});
}
const user=auth(req);
if(p.startsWith('/api/education/erp/'))return result(res,200,erp.route(user,p.slice('/api/education'.length),m,m==='POST'?await parse(req):{},u.searchParams,student));
if(m==='POST'&&p==='/api/education/logout'){run('DELETE FROM sessions WHERE token=?',hash(req.headers.authorization.slice(7)));return result(res,200,{ok:true})}
if(m==='POST'&&p==='/api/education/change-password'){const b=await parse(req);if(!match(text(b.currentPassword,128),get('SELECT pass FROM users WHERE id=?',user.id).pass))throw [401,'Wrong current password'];run('UPDATE users SET pass=? WHERE id=?',password(strong(b.newPassword)),user.id);run('DELETE FROM sessions WHERE uid=?',user.id);record(user,'password_changed');return result(res,200,{reloginRequired:true})}
if(m==='GET'&&p==='/api/education/students')return result(res,200,{students:user.role==='principal'?all('SELECT * FROM students WHERE school=?',user.school):all('SELECT s.* FROM students s JOIN links l ON l.student=s.id WHERE l.guardian=? AND s.school=?',user.id,user.school)});
if(m==='POST'&&p==='/api/education/students'){principal(user);const b=await parse(req),sid=id();run('INSERT INTO students VALUES(?,?,?,?)',sid,user.school,text(b.name),text(b.grade,40));record(user,'student_added');return result(res,201,{id:sid})}
if(m==='GET'&&p==='/api/education/guardians'){principal(user);return result(res,200,{guardians:all("SELECT id,name,email FROM users WHERE school=? AND role='guardian'",user.school)})}
if(m==='POST'&&p==='/api/education/guardians'){principal(user);const b=await parse(req),gid=id();if(get('SELECT 1 FROM users WHERE school=? AND email=?',user.school,mail(b.email)))throw [409,'Existing account'];run('INSERT INTO users VALUES(?,?,?,?,?,?)',gid,user.school,text(b.name),mail(b.email),'guardian',password(strong(b.temporaryPassword)));record(user,'guardian_added');return result(res,201,{id:gid})}
if(m==='POST'&&p==='/api/education/guardian-links'){principal(user);const b=await parse(req);student(user,b.studentId);if(!get("SELECT 1 FROM users WHERE id=? AND school=? AND role='guardian'",text(b.guardianId,60),user.school))throw [404,'Guardian not found'];run('INSERT OR IGNORE INTO links VALUES(?,?)',b.guardianId,b.studentId);record(user,'guardian_linked');return result(res,201,{ok:true})}
if(m==='GET'&&p==='/api/education/attendance'){const sid=text(u.searchParams.get('studentId'),60);student(user,sid);return result(res,200,{attendance:all('SELECT day,status FROM attendance WHERE student=? ORDER BY day DESC',sid)})}
if(m==='POST'&&p==='/api/education/attendance'){principal(user);const b=await parse(req);student(user,b.studentId);const day=text(b.day,10),status=text(b.status,20);if(!/^\d{4}-\d{2}-\d{2}$/.test(day)||!['present','absent','late'].includes(status))throw [400,'Invalid attendance'];run('INSERT INTO attendance VALUES(?,?,?) ON CONFLICT(student,day) DO UPDATE SET status=excluded.status',b.studentId,day,status);record(user,'attendance_saved');return result(res,200,{ok:true})}
if(m==='GET'&&p==='/api/education/fees'){const sid=text(u.searchParams.get('studentId'),60);student(user,sid);return result(res,200,{fees:all('SELECT id,title,amount,paid,due FROM fees WHERE student=? ORDER BY due DESC',sid)})}
if(m==='POST'&&p==='/api/education/fees'){principal(user);const b=await parse(req);student(user,b.studentId);if(!Number.isSafeInteger(b.amountMinor)||b.amountMinor<=0||!/^\d{4}-\d{2}-\d{2}$/.test(text(b.dueDate,10)))throw [400,'Invalid fee'];const fid=id();erp.tx(()=>{run('INSERT INTO fees(id,student,title,amount,paid,due) VALUES(?,?,?,?,0,?)',fid,b.studentId,text(b.title),b.amountMinor,b.dueDate);erp.fee(user,fid,b.amountMinor);record(user,'fee_created')});return result(res,201,{id:fid})}
if(m==='POST'&&p==='/api/education/fee-payments'){principal(user);const b=await parse(req),fid=text(b.feeId,60);const fee=get('SELECT f.* FROM fees f JOIN students s ON s.id=f.student WHERE f.id=? AND s.school=?',fid,user.school);if(!fee)throw [404,'Fee not found'];if(!Number.isSafeInteger(b.amountMinor)||b.amountMinor<=0||fee.paid+b.amountMinor>fee.amount)throw [400,'Invalid amount'];const receipt=id();erp.tx(()=>{run('UPDATE fees SET paid=paid+? WHERE id=?',b.amountMinor,fid);erp.fee(user,fid,b.amountMinor,true,receipt);record(user,'manual_payment_recorded')});return result(res,200,{ok:true,receipt,warning:'Manual record only: no payment gateway'});}
return result(res,404,{error:'Route not found'});
}catch(e){return result(res,Array.isArray(e)?e[0]:500,{error:Array.isArray(e)?e[1]:'Internal error'})}}
export function start(){return http.createServer(handler).listen(Number(process.env.MX_EDU_PORT||4180),'127.0.0.1')}
if(process.argv[1]&&path.resolve(process.argv[1])===path.resolve(new URL(import.meta.url).pathname))start();
