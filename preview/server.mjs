import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawn} from 'node:child_process';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const types={'.html':'text/html','.css':'text/css','.mjs':'text/javascript','.js':'text/javascript','.json':'application/json','.glb':'model/gltf-binary','.png':'image/png'};
const server=http.createServer((req,res)=>{
  let name;try{name=decodeURIComponent(new URL(req.url,'http://localhost').pathname);}catch{res.writeHead(400).end();return;}
  if(name==='/'||name==='/preview/'||name==='/preview'){res.writeHead(302,{'Location':'/preview/index.html'}).end();return;}
  const target=path.resolve(root,'.'+name);
  if(!target.startsWith(root+path.sep)||!['preview','exports','renders'].some(d=>target.startsWith(path.join(root,d)+path.sep))){res.writeHead(403).end();return;}
  fs.stat(target,(err,stat)=>{
    if(err||!stat.isFile()){res.writeHead(404).end('File not found');return;}
    res.writeHead(200,{'Content-Type':types[path.extname(target)]||'application/octet-stream','Cache-Control':'no-cache','X-Content-Type-Options':'nosniff'});
    const stream=fs.createReadStream(target);stream.on('error',()=>res.destroy());stream.pipe(res);
  });
});
server.on('error',e=>{console.error(e.code==='EADDRINUSE'?'Port 8791 is already in use. If the preview is already running, open http://127.0.0.1:8791/preview/.':e);process.exitCode=1;});
server.listen(8791,'127.0.0.1',()=>{
  console.log('The Cell — http://127.0.0.1:8791/preview/index.html');
  if(process.argv.includes('--open'))spawn('powershell.exe',['-NoProfile','-Command',"Start-Process 'http://127.0.0.1:8791/preview/index.html'"],{windowsHide:true,stdio:'ignore'}).unref();
});
