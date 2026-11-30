// A tiny zero-fee localhost-only server for the built React research UI.
// Does not provide public accounts, provider access or production authentication.
import http from "node:http";
import fs from "node:fs/promises";
import path from "node:path";
import {fileURLToPath} from "node:url";
const here=path.dirname(fileURLToPath(import.meta.url));
const root=path.resolve(here,"dist");
const mime={".html":"text/html; charset=utf-8",".js":"text/javascript; charset=utf-8",
 ".css":"text/css; charset=utf-8",".svg":"image/svg+xml",".json":"application/json"};
const port=Number(process.env.PORT||4173);
if(!Number.isInteger(port)||port<1024||port>65535)throw Error("Invalid localhost port");
const server=http.createServer(async(req,res)=>{
 const raw=req.url?.split("?")[0]||"/";
 if(req.method!=="GET"||raw.includes("..")||raw.includes("\\")){
   res.writeHead(405,{"Content-Type":"text/plain"});res.end("Not allowed");return
 }
 if(raw==="/api/health"){res.writeHead(200,{"Content-Type":"application/json","Cache-Control":"no-store"});res.end(JSON.stringify({local_only:true,provider_connections:0,payments:0}));return}
 let decoded;
 try{decoded=decodeURIComponent(raw)}catch{res.writeHead(400);res.end();return}
 const relative=decoded==="/"?"/index.html":decoded;
 const target=path.resolve(root,"."+relative);
 if(!target.startsWith(root+path.sep)){res.writeHead(403);res.end();return}
 try{const bytes=await fs.readFile(target);res.writeHead(200,{"Content-Type":mime[path.extname(target)]||"application/octet-stream",
 "Content-Security-Policy":"default-src 'self'; style-src 'self'; script-src 'self'; connect-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'none'","X-Content-Type-Options":"nosniff","Referrer-Policy":"no-referrer","Cache-Control":"no-store"});res.end(bytes)}
 catch{res.writeHead(404,{"Content-Type":"text/plain"});res.end("Not found")}
});
server.listen(port,"127.0.0.1",()=>process.stdout.write("MX ATOM React lab at http://127.0.0.1:"+port+"\n"));
