/** Read every selected native preview through the project's own HTTP server. */
import {readFile,writeFile,realpath,lstat} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {createAppServer} from '../server/app.mjs';

const root=await realpath(path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..'));
const sha=data=>createHash('sha256').update(data).digest('hex');
const manifestName='assets/native-client-bundle/review-v1/manifest.json';
const manifestBytes=await readFile(path.join(root,manifestName));
const manifest=JSON.parse(manifestBytes);
const files=new Map();
function add(entry){
  const filename=entry.file;
  const absolute=path.resolve(root,filename);
  if(!absolute.startsWith(root+path.sep)||filename.includes('\\'))throw new Error('HTTP audit path escapes project');
  if(files.has(filename)&&files.get(filename)!==entry.sha256)throw new Error('Conflicting HTTP asset hash');
  files.set(filename,entry.sha256);
}
for(const item of manifest.items){
  for(const frame of item.frames)if(!frame.empty)add(frame);
  if(/\.(gif|tga|gsa)$/i.test(item.file))add(item);
}
const app=createAppServer({port:0,host:'127.0.0.1'});
let verified=0;
try{
  const address=await app.start();
  const pending=[...files];
  await Promise.all(Array.from({length:6},async()=>{
    while(pending.length){
      const [filename,expected]=pending.shift();
      const url=`http://127.0.0.1:${address.port}/${filename.split('/').map(encodeURIComponent).join('/')}`;
      const response=await fetch(url);
      const body=Buffer.from(await response.arrayBuffer());
      if(response.status!==200||sha(body)!==expected)throw new Error(`HTTP bytes differ: ${filename}`);
      const type=response.headers.get('content-type')?.split(';')[0];
      const expectedType=filename.endsWith('.png')?'image/png':filename.endsWith('.gif')?'image/gif':null;
      if(expectedType&&type!==expectedType)throw new Error(`HTTP MIME differs: ${filename}`);
      verified++;
    }
  }));
}finally{await app.close();}
const report={schemaVersion:1,verifiedOn:new Date().toISOString(),
  manifest:{file:manifestName,sha256:sha(manifestBytes)},
  distinctNativePreviewPngs:[...files.keys()].filter(name=>name.endsWith('.png')).length,
  additionalNativeGifTgaGsa:[...files.keys()].filter(name=>/\.(gif|tga|gsa)$/i.test(name)).length,
  httpFilesVerified:verified,allSha256Match:true,pngAndGifMimeVerified:true,
  appServer:'Project-owned server/app.mjs, isolated ephemeral local port',
  nativeClientExecuted:false,guiReviewPerformed:false,nativeRuntimeVerified:false};
if(process.argv[2]){
  const destination=path.resolve(root,process.argv[2]);
  const parent=await realpath(path.dirname(destination));
  if(parent!==path.join(root,'docs'))throw new Error('HTTP receipt must be in project docs');
  try{if((await lstat(destination)).isSymbolicLink())throw new Error('Linked HTTP receipt');}
  catch(error){if(error.code!=='ENOENT')throw error;}
  await writeFile(destination,JSON.stringify(report,null,2)+'\n');
}
console.log(JSON.stringify(report));
