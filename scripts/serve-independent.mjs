import {access,readFile} from 'node:fs/promises';
import {spawn} from 'node:child_process';

const packagedLauncher=new URL('../dist-independent/scripts/serve-independent.mjs',import.meta.url);
const metadata=JSON.parse(await readFile(new URL('../package.json',import.meta.url),'utf8'));

try{
  if(metadata.name!=='linghu-independent-preview'){
    await access(packagedLauncher).catch(()=>{throw new Error('请先构建独立预览包：npm run build:independent');});
    await import(packagedLauncher);
  }else{
    const {createAppServer}=await import('../server/app.mjs');
    const app=createAppServer({independent:true,host:'127.0.0.1',port:Number(process.env.PORT??4388)});
    const address=await app.start();
    const url=`http://127.0.0.1:${address.port}`;
    console.log(`灵葫大作战 · 本地独立预览\n${url}`);
    if(process.platform==='win32'&&process.argv.includes('--open-browser')){
      const browser=spawn('rundll32.exe',['url.dll,FileProtocolHandler',url],{stdio:'ignore',windowsHide:true});
      browser.once('error',()=>console.error(`请手动打开 ${url}`));
      browser.unref();
    }
    for(const signal of ['SIGINT','SIGTERM'])process.once(signal,async()=>{await app.close();process.exit(0);});
  }
}catch(error){
  console.error(error.code==='EADDRINUSE'?'独立预览端口已被占用，可用 PORT 设置其他端口。':error.message);
  process.exitCode=1;
}
