// Isolated visual QA only. No production target, POST, remote binding or Origin relaxation.
const http=require('node:http');
http.createServer((req,res)=>{
 const origin=req.headers.origin,site=req.headers['sec-fetch-site'];
 if(req.method!=='GET'||(origin&&origin!=='http://127.0.0.1:8098')||(site&&!['same-origin','none'].includes(site))){res.writeHead(405);res.end();return}
 const headers={...req.headers,host:'127.0.0.1:8099'};delete headers.origin;
 const upstream=http.request({host:'127.0.0.1',port:8099,method:'GET',path:req.url,headers},r=>{res.writeHead(r.statusCode,r.headers);r.pipe(res)});
 upstream.on('error',()=>{res.writeHead(503);res.end('Preview unavailable')});upstream.end();
}).listen(8098,'127.0.0.1',()=>console.log('Read-only synthetic preview: http://127.0.0.1:8098'));
