import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import {once} from 'node:events';
import {mkdir,mkdtemp,readFile} from 'node:fs/promises';
import path from 'node:path';
import {createAppServer} from '../dist-independent/server/app.mjs';

const server=createAppServer({independent:true,port:0});
const {port}=await server.start();
const origin='http://127.0.0.1:'+port;
const artifacts=path.resolve(import.meta.dirname,'..','.artifacts');
await mkdir(artifacts,{recursive:true});
const profile=await mkdtemp(path.join(artifacts,'festival-headless-'));
const chromeBinary=process.env.CHROME_BIN||'C:/Program Files/Google/Chrome/Application/chrome.exe';
const chrome=spawn(chromeBinary,[
  '--headless=new','--no-first-run','--no-default-browser-check','--disable-background-networking',
  '--remote-debugging-address=127.0.0.1','--remote-debugging-port=0','--user-data-dir='+profile,'about:blank'
],{windowsHide:true,stdio:'ignore'});
const closed=once(chrome,'exit');
const pause=ms=>new Promise(resolve=>setTimeout(resolve,ms));
async function waitFor(fn,name){
  const deadline=performance.now()+14000;
  while(performance.now()<deadline){
    const result=await fn();
    if(result)return result;
    await pause(65);
  }
  throw new Error('Timed out: '+name);
}

let ws,seq=0;
const pending=new Map();
const jsErrors=[];
function cmd(method,params={}){
  const id=++seq;
  return new Promise((resolve,reject)=>{
    const deadline=setTimeout(()=>{pending.delete(id);reject(new Error('CDP timeout '+method));},9000);
    pending.set(id,(data)=>{
      clearTimeout(deadline);
      if(data.error)reject(new Error(data.error.message));else resolve(data.result);
    });
    ws.send(JSON.stringify({id,method,params}));
  });
}
async function evaluate(expression){
  const result=await cmd('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
  if(result.exceptionDetails)throw new Error(JSON.stringify(result.exceptionDetails));
  return result.result.value;
}
async function runScript(code){await evaluate('(()=>{'+code+'})()');}
async function visible(selector){return waitFor(()=>evaluate('!!document.querySelector('+JSON.stringify(selector)+')'),selector);}
const click=selector=>runScript('document.querySelector('+JSON.stringify(selector)+').click()');

try{
  const devPort=await waitFor(async()=>{
    const contents=await readFile(path.join(profile,'DevToolsActivePort'),'utf8').catch(()=>null);
    return contents?.split('\n')[0];
  },'headless debugger');
  const targets=await (await fetch('http://127.0.0.1:'+devPort+'/json/list')).json();
  ws=new WebSocket(targets.find(target=>target.type==='page').webSocketDebuggerUrl);
  await new Promise((resolve,reject)=>{
    ws.addEventListener('open',resolve,{once:true});
    ws.addEventListener('error',reject,{once:true});
  });
  ws.addEventListener('message',event=>{
    const data=JSON.parse(event.data);
    if(data.id){
      pending.get(data.id)?.(data);
      pending.delete(data.id);
    }
    if(data.method==='Runtime.exceptionThrown')jsErrors.push(data.params.exceptionDetails.text);
  });
  await cmd('Runtime.enable');
  const instrumentCanvas=`
    performance.setResourceTimingBufferSize(2048);
    if (!window.canvasPainted) {
      window.canvasPainted = new Set();
      window.zhaoStrides = [];
      const actualDrawImage = CanvasRenderingContext2D.prototype.drawImage;
      CanvasRenderingContext2D.prototype.drawImage = function(source, ...params) {
        const file = source?.currentSrc || source?.src;
        if (file) window.canvasPainted.add(file);
        const zhaoFrame = file?.includes('/zhao-yun/') || file?.includes('/classics-zhao-yun-e-w-air-phases-v1/');
        if (this.canvas.id === 'arena' && zhaoFrame && params[1]===90.75 && file !== window.zhaoStrides.at(-1)) {
          window.zhaoStrides.push(file);
        }
        return actualDrawImage.call(this, source, ...params);
      };
    }
  `;
  await cmd('Page.enable');
  await cmd('Page.addScriptToEvaluateOnNewDocument',{source:instrumentCanvas});
  await cmd('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'no-preference'}]});
  await cmd('Emulation.setDeviceMetricsOverride',{width:1280,height:900,deviceScaleFactor:1,mobile:false});
  await cmd('Page.navigate',{url:origin});
  await visible('#login-form');
  await runScript("document.querySelector('#nickname').value='百灯校验';document.querySelector('#login-form').requestSubmit();");
  await visible('.festival-hub .festival-invite');
  assert.equal(await evaluate("document.querySelector('.festival-hub h2').textContent"),'百灯会');
  assert.equal(await evaluate("!!document.querySelector('.channel-layout, .room-browser')"),false);
  await cmd('Page.reload');
  await visible('.festival-hub .festival-invite');
  await click('.top-status button[data-action=settings]');
  await visible('.festival-dialog #volume');
  await waitFor(()=>evaluate("document.activeElement?.id==='volume'"),'range initially focused');
  assert.equal(await evaluate("document.querySelector('#volume').getBoundingClientRect().height>=44"),true);
  assert.equal(await evaluate("getComputedStyle(document.querySelector('#volume')).appearance"),'none');
  const home={key:'Home',code:'Home',windowsVirtualKeyCode:36};
  await cmd('Input.dispatchKeyEvent',{type:'keyDown',...home});
  await cmd('Input.dispatchKeyEvent',{type:'keyUp',...home});
  const right={key:'ArrowRight',code:'ArrowRight',windowsVirtualKeyCode:39};
  await cmd('Input.dispatchKeyEvent',{type:'keyDown',...right});
  await cmd('Input.dispatchKeyEvent',{type:'keyUp',...right});
  assert.equal(await evaluate("document.querySelector('#volume-label').textContent"),'1%');
  for (const file of ['track','thumb']) {
    await waitFor(()=>evaluate(`performance.getEntriesByType('resource').some(entry=>entry.name.endsWith('/spring-festival-settings-v1/slider/${file}.png'))`),`volume ${file} image loaded by CSS`);
  }
  await click('.modal-actions button[data-action=close-modal]');
  await click('.top-status button[data-action=sound]');
  await visible('#toast.show');
  await waitFor(()=>evaluate("getComputedStyle(document.querySelector('#toast')).borderImageSource.includes('/spring-toast-ornament-motion-v1/hold.png')"),'original animated toast hold art');
  await runScript(instrumentCanvas);
  await runScript("const select=document.querySelector('[data-festival-mode]');select.value='soccer';select.dispatchEvent(new Event('change',{bubbles:true}));");
  await visible('.festival-invites-empty');
  await runScript("const select=document.querySelector('[data-festival-mode]');select.value='all';select.dispatchEvent(new Event('change',{bubbles:true}));");
  await click('.festival-hub button[data-action=create]');
  await visible('.modal.festival-dialog form#config-form');
  assert.match(await evaluate("getComputedStyle(document.querySelector('.modal.festival-dialog')).borderImageSource"),/spring-festival-v5\/dialog\/panel\.png/);
  await click('.modal button[data-action=close-modal]');
  await click('.festival-invite [data-action=join]');
  await visible('.festival-gathering .festival-team-blue');
  assert.equal(await evaluate("!!document.querySelector('.seat-grid')"),false);
  await waitFor(()=>evaluate("document.querySelector('#map-preview')?.dataset.artStatus==='春节场景画稿'"),'own arena and props in preview');
  await waitFor(()=>evaluate("[...canvasPainted].some(path=>path.includes('/classics-independent-battle-v1/guan-yu/e.png'))"),'Guan Yu faces east on own map');
  await click('button[data-action=choose]');
  await visible('[data-action=choose-character][data-character=titan]');
  await click('[data-action=choose-character][data-character=titan]');
  await waitFor(()=>evaluate("!document.querySelector('[role=dialog]')&&[...window.canvasPainted].some(path=>path.includes('/classics-independent-battle-v1/zhao-yun/e.png'))"),'Zhao Yun selection applied');
  await click('button[data-action=config]');
  await visible('form#config-form');
  await runScript("const form=document.querySelector('#config-form');form.querySelector('#room-mode').value='adventure';form.requestSubmit();");
  await waitFor(()=>evaluate("!document.querySelector('#config-form')&&!!document.querySelector('.festival-solo')"),'adventure configuration');
  const desktop=await evaluate("Array.from(document.querySelectorAll('.festival-gathering-stage > section')).map(node=>node.getBoundingClientRect().x)");
  assert.ok(desktop[0]<desktop[1],JSON.stringify(desktop));
  await cmd('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
  const mobile=await evaluate("Array.from(document.querySelectorAll('.festival-gathering-stage > section')).map(node=>node.getBoundingClientRect().top)");
  assert.ok(mobile[0]<mobile[1],JSON.stringify(mobile));
  assert.equal(await evaluate('document.documentElement.scrollWidth<=innerWidth'),true);
  await click('[data-action=start]');
  await visible('.festival-shell.playing #arena');
  await waitFor(()=>evaluate("document.querySelector('#arena')?.dataset.artStatus==='春节场景画稿'"),'own arena and props in battle');
  await waitFor(()=>evaluate("[...canvasPainted].some(path=>path.includes('/creatures/spring-festival-v1/normal.png'))"),'Spring lantern monster in adventure');
  const firstPaint = await evaluate("window.zhaoStrides.some(path=>path.includes('/classics-independent-run-v1/zhao-yun/e.png'))");
  assert.equal(firstPaint, false);
  await runScript("document.querySelector('#arena').dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowUp',bubbles:true}));document.querySelector('#arena').dispatchEvent(new KeyboardEvent('keyup',{key:'ArrowUp',bubbles:true}));");
  await waitFor(()=>evaluate("window.zhaoStrides.some(path=>path.includes('/classics-independent-run-v1/zhao-yun/n.png'))"),'Zhao Yun moves up into the open route');
  await runScript("document.querySelector('#arena').dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight',bubbles:true}));");
  await waitFor(()=>evaluate("window.zhaoStrides.some(path=>path.includes('/classics-independent-run-v1/zhao-yun/e.png'))"),'Authoritative east step paints the Zhao Yun running pose');
  await waitFor(()=>evaluate("window.zhaoStrides.some(path=>path.endsWith('/classics-zhao-yun-e-w-air-phases-v1/e-air-a.png'))"),'Zhao Yun paints the first eastward airborne frame');
  await waitFor(()=>evaluate("window.zhaoStrides.some(path=>path.includes('/classics-independent-run-v2/zhao-yun/e.png'))"),'A following authoritative east step paints the alternate Zhao Yun running pose');
  await waitFor(()=>evaluate("window.zhaoStrides.some(path=>path.endsWith('/classics-zhao-yun-e-w-air-phases-v1/e-air-b.png'))"),'Zhao Yun paints the second eastward airborne frame');
  await runScript("document.querySelector('#arena').dispatchEvent(new KeyboardEvent('keyup',{key:'ArrowRight',bubbles:true}));");
  await waitFor(()=>evaluate("window.zhaoStrides.at(-1)?.includes('/classics-independent-battle-v1/zhao-yun/e.png')"),'Stopped Zhao Yun returns to the east standing pose');
  await click('.touch-actions button[data-action=bomb]');
  await waitFor(()=>evaluate("[...canvasPainted].some(path=>path.endsWith('/classics-hurt-directions-v1/zhao-yun/hurt-e.png'))"),'Zhao Yun paints the east-facing hurt pose');
  await waitFor(()=>evaluate("[...canvasPainted].some(path=>path.endsWith('/classics-zhao-yun-hurt-recovery-v1/recover-e.png'))"),'Zhao Yun paints the east-facing recovery pose');
  await waitFor(()=>evaluate("[...canvasPainted].some(path=>path.includes('/spring-player-event-motion-v1/damage-'))"),'animated damage spark reaches the arena canvas');
  await waitFor(()=>evaluate("[...canvasPainted].some(path=>path.includes('/effects/spring-cloudfire-burst-v1/'))"),'active blast paints the Spring cloudfire');
  assert.equal(await evaluate("getComputedStyle(document.querySelector('.main-nav')).display"),'none');
  assert.equal(await evaluate("getComputedStyle(document.querySelector('.touch-controls')).position"),'fixed');
  assert.equal(await evaluate("document.querySelector('.touch-controls').getBoundingClientRect().bottom<=innerHeight"),true);
  assert.equal(await evaluate('document.documentElement.scrollWidth<=innerWidth'),true);
  await click('.touch-actions button[data-action=item]');
  await waitFor(()=>evaluate("document.querySelector('#toast.show')?.textContent.includes('自救')"),'battle feedback shown');
  await new Promise(resolve=>setTimeout(resolve,230));
  const separation=await evaluate(`(()=>{const toast=document.querySelector('#toast'), controls=document.querySelector('.touch-controls');
    return {toastBottom:toast.getBoundingClientRect().bottom, controlsTop:controls.getBoundingClientRect().top,
      controlsHeight:controls.getBoundingClientRect().height,bottom:getComputedStyle(toast).bottom};})()`);
  assert.ok(separation.toastBottom<separation.controlsTop,JSON.stringify(separation));
  await click('.match-actions button[data-action=leave-confirm]');
  await visible('.festival-dialog .btn.danger');
  assert.match(await evaluate("getComputedStyle(document.querySelector('.festival-dialog .btn.danger')).borderImageSource"),/spring-festival-settings-v1\/danger\/button\.png/);
  assert.equal(await evaluate("document.querySelector('.festival-dialog .btn.danger').getBoundingClientRect().height>=44"),true);
  await click('.festival-dialog .modal-actions [data-action=close-modal]');
  await click('.festival-match-notes summary');
  assert.equal(await evaluate("document.querySelector('.festival-match-notes').open"),true);
  assert.ok(await evaluate("document.querySelectorAll('#battle-roster .battle-player').length")>1);
  await waitFor(()=>evaluate("[...document.querySelectorAll('#battle-roster .festival-player-status img')].some(img=>img.src.endsWith('/active.png')&&img.naturalWidth===96)"),'active roster icon is decoded');
  assert.deepEqual(jsErrors,[]);
  console.log('浏览器检查通过：独立版入席、选角、设置及退出、390px 跑姿与实际冒险受击、红云受击特效和在场状态。');
}finally{
  if(ws?.readyState===WebSocket.OPEN)ws.close();
  if(chrome.exitCode===null)chrome.kill();
  await Promise.race([closed,pause(3500)]);
  await server.close();
}
