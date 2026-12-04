import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import {once} from 'node:events';
import {mkdir, mkdtemp, readFile} from 'node:fs/promises';
import path from 'node:path';
import {createAppServer} from '../dist-independent/server/app.mjs';

const [trappedAsset, pauseAsset, portraitAsset] = process.argv.slice(2);
const server = createAppServer({independent: true, port: 0});
const {port} = await server.start();
const origin = 'http://127.0.0.1:' + port;
const artifacts = path.resolve(import.meta.dirname, '..', '.artifacts');
await mkdir(artifacts, {recursive: true});
const profile = await mkdtemp(path.join(artifacts, 'festival-trapped-headless-'));
const chromeBinary = process.env.CHROME_BIN || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const browser = spawn(chromeBinary, [
  '--headless=new', '--no-first-run', '--no-default-browser-check', '--disable-background-networking',
  '--disable-renderer-backgrounding', '--disable-background-timer-throttling',
  '--disable-backgrounding-occluded-windows', '--remote-debugging-address=127.0.0.1',
  '--remote-debugging-port=0', '--user-data-dir=' + profile, 'about:blank',
], {windowsHide: true, stdio: 'ignore'});
const exited = once(browser, 'exit');
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
const sockets = [];

async function eventually(get, label, ms = 14000) {
  const end = performance.now() + ms;
  while (performance.now() < end) {
    const result = await get();
    if (result) return result;
    await sleep(55);
  }
  throw new Error('Timed out: ' + label);
}

async function openPage(debugPort, viewport, name) {
  const target = await fetch('http://127.0.0.1:' + debugPort + '/json/new?about:blank', {method: 'PUT'})
    .then(response => response.json());
  const socket = new WebSocket(target.webSocketDebuggerUrl);
  sockets.push(socket);
  await once(socket, 'open');
  let id = 0;
  const pending = new Map();
  const errors = [];
  socket.addEventListener('message', event => {
    const message = JSON.parse(event.data);
    if (message.id !== undefined) {
      pending.get(message.id)?.(message);
      pending.delete(message.id);
    }
    if (message.method === 'Runtime.exceptionThrown') errors.push(message.params.exceptionDetails.text);
  });
  function cmd(method, params = {}) {
    return new Promise((resolve, reject) => {
      const next = ++id;
      const deadline = setTimeout(() => {
        pending.delete(next);
        reject(new Error('CDP timeout for ' + name + ': ' + method));
      }, 9000);
      pending.set(next, message => {
        clearTimeout(deadline);
        if (message.error) reject(new Error(message.error.message));
        else resolve(message.result);
      });
      socket.send(JSON.stringify({id: next, method, params}));
    });
  }
  async function evaluate(expression) {
    const result = await cmd('Runtime.evaluate', {expression, returnByValue: true, awaitPromise: true});
    if (result.exceptionDetails) throw new Error(JSON.stringify(result.exceptionDetails));
    return result.result.value;
  }
  const query = selector => 'document.querySelector(' + JSON.stringify(selector) + ')';
  const visible = selector => eventually(() => evaluate('!!' + query(selector)), name + ': ' + selector);
  const click = async selector => {
    await visible(selector);
    await evaluate(query(selector) + '.click()');
  };
  const locations = viewport === 390 ? {width: 390, height: 844, mobile: true} : {width: 1280, height: 900, mobile: false};
  await cmd('Runtime.enable');
  await cmd('Page.enable');
  await cmd('Emulation.setDeviceMetricsOverride', {...locations, deviceScaleFactor: 1});
  await cmd('Page.addScriptToEvaluateOnNewDocument', {source: `
    window.arenaImages = new Set();
    window.arenaCounters = [];
    const context = CanvasRenderingContext2D.prototype;
    const paint = context.drawImage;
    const label = context.fillText;
    context.drawImage = function(image, ...params) {
      const src = image?.currentSrc || image?.src;
      if (this.canvas.id === 'arena' && src) window.arenaImages.add(new URL(src, location.href).pathname);
      return paint.call(this, image, ...params);
    };
    context.fillText = function(text, ...params) {
      if (this.canvas.id === 'arena' && /^[0-5]\\.[0-9]$/.test(text)) {
        if (window.arenaCounters.at(-1) !== text) window.arenaCounters.push(text);
      }
      return label.call(this, text, ...params);
    };
  `});
  await cmd('Page.navigate', {url: origin});
  await visible('#login-form');
  return {
    evaluate, visible, click, errors,
    focus: () => cmd('Page.bringToFront'),
    snapshot: () => evaluate(`fetch('/api/state',{
      headers:{Authorization:'Bearer '+sessionStorage.getItem('qqtang-rebuild-token')}
    }).then(response=>response.json())`),
    asset: (selector, partial) => eventually(() => evaluate(`Array.from(document.querySelectorAll(${JSON.stringify(selector)})).some(
      image=>image.complete && image.naturalWidth>0 && image.src.includes(${JSON.stringify(partial)}))`), name + ': loaded ' + partial),
  };
}

async function login(page, name, character) {
  await page.click('[data-action=draft-character][data-character=' + character + ']');
  await page.evaluate(`document.querySelector('#nickname').value=${JSON.stringify(name)};
    document.querySelector('#login-form').requestSubmit()`);
  await page.visible('.festival-hub');
}

try {
  const debugPort = await eventually(async () => {
    const file = await readFile(path.join(profile, 'DevToolsActivePort'), 'utf8').catch(() => null);
    return file?.split('\n')[0];
  }, 'headless DevTools port');
  const owner = await openPage(debugPort, 390, 'owner');
  await login(owner, '赵云困泡检查', 'titan');
  if (portraitAsset) await owner.asset('.festival-player-portrait img', portraitAsset);
  await owner.click('.festival-hub button[data-action=create]');
  await owner.visible('#config-form');
  await owner.evaluate(`const form=document.querySelector('#config-form');
    form.querySelector('#room-name').value='困泡与暂停核验';
    form.querySelector('#room-mode').value='brawl';
    form.querySelector('#room-bots').value='0';
    form.querySelector('#room-duration').value='60';
    form.requestSubmit()`);
  await owner.visible('.festival-gathering [data-action=start]');
  const initial = await owner.snapshot();
  assert.equal(initial.currentRoom.mode, 'brawl');
  assert.equal(initial.currentRoom.members.length, 1);
  const guest = await openPage(debugPort, 1280, 'guest');
  await login(guest, '关羽暂停检查', 'maomao');
  await guest.click('[data-action=join][data-room="' + initial.currentRoom.id + '"]');
  await guest.click('[data-action=ready][data-ready=true]');
  await eventually(async () => (await owner.snapshot()).currentRoom.members.some(member => !member.isBot &&
    member.id !== initial.session.id && member.ready), 'guest readiness');
  await owner.click('[data-action=start]');
  await Promise.all([owner.visible('#arena'), guest.visible('#arena')]);
  await owner.click('.match-actions [data-action=pause]');
  await Promise.all([owner.visible('#modal-root [data-action=resume]'), guest.visible('#modal-root .modal')]);
  assert.equal(await guest.evaluate("document.querySelector('#modal-root').textContent.includes('等待房主继续')"), true);
  assert.equal(await guest.evaluate("!!document.querySelector('#modal-root [data-action=resume]')"), false);
  if (pauseAsset) {
    const ownerAsset = pauseAsset.endsWith('/') ? pauseAsset + 'resume.png' : pauseAsset;
    const guestAsset = pauseAsset.endsWith('/') ? pauseAsset + 'wait.png' : pauseAsset;
    await Promise.all([owner.asset('#modal-root img', ownerAsset), guest.asset('#modal-root img', guestAsset)]);
  }
  const frozen = (await owner.snapshot()).currentRoom.game.time;
  await sleep(550);
  assert.equal((await guest.snapshot()).currentRoom.game.time, frozen, 'pause freezes the server time seen by both players');
  await owner.click('#modal-root [data-action=resume]');
  await eventually(() => guest.evaluate("!document.querySelector('#modal-root .modal')"), 'guest overlay closes on resume');
  await owner.focus();
  const drewTrapped = page => page.evaluate(`Array.from(window.arenaImages).some(file=>file.includes(${JSON.stringify(trappedAsset)}))`);
  if (trappedAsset) {
    await eventually(() => owner.evaluate('window.arenaImages.size > 0'), 'untrapped game has rendered');
    assert.equal(await drewTrapped(owner), false, 'trapped character art is absent before any bubble burst');
  }
  await owner.click('.touch-actions [data-action=bomb]');
  await eventually(async () => {
    const state = await owner.snapshot();
    return state.currentRoom.game.events.some(event => event.type === 'bubble-placed' && event.playerId === initial.session.id);
  }, 'server confirms placement of owner bubble');
  assert.equal(await owner.evaluate("document.querySelector('#match-state').textContent.includes('被困中')"), false);
  await eventually(() => owner.evaluate("document.querySelector('#match-state').textContent.includes('被困中')"), 'self bubble traps the owner');
  await eventually(() => owner.evaluate("[...document.querySelectorAll('.festival-player-status img')].some(img=>img.src.endsWith('/trapped.png')&&img.naturalWidth===96)"), 'trapped roster icon decoded');
  const state = await owner.snapshot();
  const player = state.currentRoom.game.players.find(player => player.id === initial.session.id);
  assert.equal(player.alive, true);
  assert.ok(player.trappedUntil > state.currentRoom.game.time);
  if (trappedAsset) await eventually(() => drewTrapped(owner), 'owner Canvas drew the Zhao Yun trapped asset');
  await eventually(() => owner.evaluate('window.arenaCounters.length >= 2'), 'trapped countdown is redrawn from game time');
  const values = await owner.evaluate('window.arenaCounters.slice(0,2).map(Number)');
  assert.ok(values[0] > values[1], JSON.stringify(values));
  if (trappedAsset) {
    await guest.focus();
    await eventually(() => drewTrapped(guest), 'guest Canvas drew the Zhao Yun trapped asset', 4000);
    await owner.focus();
    await eventually(() => owner.evaluate("document.querySelector('#match-state').textContent.includes('等待复活')"),
      'unrescued owner leaves the arena when the timer is exhausted');
    await owner.evaluate('window.arenaImages.clear()');
    await eventually(() => owner.evaluate('window.arenaImages.size > 0'), 'arena redraw after the owner leaves');
    assert.equal(await drewTrapped(owner), false, 'Canvas stops painting the trapped pose after elimination');
    await eventually(() => owner.evaluate("[...document.querySelectorAll('.festival-player-status img')].some(img=>img.src.endsWith('/respawn.png')&&img.naturalWidth===96)"), 'waiting to respawn roster icon decoded');
    await eventually(() => owner.evaluate("[...window.arenaImages].some(file=>file.endsWith('/spring-festival-player-events-v1/respawn.png'))"), 'Canvas drew the respawn cue after the owner returns');
  }
  assert.deepEqual(owner.errors, []);
  assert.deepEqual(guest.errors, []);
  console.log('PASS 390×844 房主和 1280×900 队友的暂停、同步续局、原地放泡困住赵云及实时倒计时。' +
    (trappedAsset ? ' 两端 Canvas 均绘制困泡，出局后停止。名单解码被困、待复活图，回场时绘制返场云。' : '') +
    (pauseAsset ? ' 两端均解码各自的暂停图。' : '') + (portraitAsset ? ' 大厅已解码赵云专用头像。' : ''));
} finally {
  for (const socket of sockets) if (socket.readyState === WebSocket.OPEN) socket.close();
  if (browser.exitCode === null) browser.kill();
  await Promise.race([exited, sleep(3500)]);
  await server.close();
}
