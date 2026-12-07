import {CHARACTERS,MODES,SPRING_LANTERN_COURT,createGame} from './game.js';
import {network} from './net.js';
import {loadArt,sprite,drawSprite} from './art.js';
import {GameAudio} from './game-audio.js';
import {loadMapArt,prepareMapArt,paintSourceMap} from './map-art.js';
import {
  loadCharacterMotion,drawCharacterMotion,loadCharacterIdle,drawCharacterIdle,
  loadIndependentRunPoses,drawIndependentRunPose,loadIndependentBattleTimelines,drawIndependentTimelinePose,
  independentActorTimelineEvents,independentEliminationDelay,
} from './character-motion.js';
import {createIndependentGameplayPoses,currentGameplayPoseEvents,selectGameplayPose,gameplayPoseKind} from './character-actions.js';
import {GAME_NAME,GAME_TAGLINE} from './branding.js';
import {loadSpringResultCharacters,resultCharacterMarkup,resultPresentation,SPRING_RESULT_MOTION} from './result-art.js';
import {loadTrappedArt,drawTrappedArt,independentBubbleMotion} from './trapped-art.js';
import {loadBattleArt,drawBattlePickup,drawBattleProp,drawBattleMonster,drawBattleBubble,drawBattleBlast,drawHeldShield,drawRescueCue,observeSpringMonsterMotion,springMonsterEliminationDelay} from './render-battle-art.js';
import {createSpringBattleEffects} from './spring-battle-effects.js';
import {PICKUP_FALLBACK_SLOTS} from './battle-art-fallback-data.js';
import {CLASSIC_PROFILE_PORTRAITS} from './classic-character-identity.js';
import {loadSpringPlayerArt,currentSpringPlayerEvents,drawSpringHurtPose,drawSpringPlayerCue} from './spring-player-art.js';
import {SPRING_INTERFACE_ICONS,SPRING_WARDROBE_ART} from './spring-interface-art.js';

const gameAudio = new GameAudio();

const independentBuild = document.querySelector('meta[name="linghu-build"]')?.content === 'independent';

const $=(s,root=document)=>root.querySelector(s),app=$('#app'),modalRoot=$('#modal-root');
const esc=value=>String(value??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const iconFiles={rooms:'rooms',person:'person',shop:'shop',trophy:'records',settings:'settings',back:'exit',plus:'plus',help:'help',check:'ready',sound:'sound',chat:'chat',team:'team',lock:'lock',search:'search',refresh:'refresh',home:'home'};
const actionIconNames = new Set(['play', 'next']);
const springIcons={
  ...SPRING_INTERFACE_ICONS,
  pause:'spring-festival-v2/hud/pause-mark',bubble:'spring-festival-v2/hud/bubble-action',
  needle:'spring-festival-v2/hud/needle-action',waitingSeat:'spring-festival-v2/room-states/seat-waiting',
  closedSeat:'spring-festival-v2/room-states/seat-closed',aiCompanion:'spring-festival-v2/room-states/companion-ai',
  emptyRooms:'spring-festival-v2/room-states/rooms-empty',
  emptyRecords:'spring-festival-v3/records/runtime',close:'spring-festival-v3/forms/close',
  arenaRunning:'spring-festival-v4/room-signals/playing',
  atCapacity:'spring-festival-v4/room-signals/full',
};
function ico(name) {
  let path=null;
  if(Object.hasOwn(springIcons,name))path=`${springIcons[name]}.png`;
  else if(actionIconNames.has(name))path=`action-icons-20261112/${name}.png`;
  else if(Object.hasOwn(iconFiles,name))path=`icons/${iconFiles[name]}.png`;
  return path
    ? `<span class="ui-icon painted-icon" aria-hidden="true"><img src="./assets/ui/${path}" alt=""></span>`
    : '';
}
const springMarkDurations={ready:385,cancelled:370,host:460,recovered:280};
function springMotionMark(mark,motion){
  const elapsed=motion?Math.floor(performance.now()-motion.at):Infinity;
  const active=motion&&elapsed>=0&&elapsed<springMarkDurations[motion.name];
  return `<span class="ui-icon painted-icon spring-motion-mark mark-${mark}" aria-hidden="true"${active?` data-motion="${motion.name}" style="--motion-delay:-${elapsed}ms"`:''}></span>`;
}
function connectionLabel() {
  if(!independentBuild)return connected?'本地服务已连接':'连接恢复中 · 点此重连';
  const label={online:'本地服务已连接',reconnecting:'连接恢复中 · 点此重连',lost:'连接已断开 · 点此重连'}[connectionState];
  const motion=connected&&connectionRecoveredAt!==null?{name:'recovered',at:connectionRecoveredAt}:null;
  const mark=connectionState==='lost'?ico('networkLost'):springMotionMark(connectionState,motion);
  return `${mark}<span class="connection-label">${label}</span>`;
}
function soundButtonArt(){return ico(independentBuild?(prefs.sound?'soundOn':'soundMuted'):'sound');}
function soundSettingLabel(){return `${independentBuild?soundButtonArt():''}${prefs.sound?'已开启':'已关闭'}`;}
function updateSoundButton(){
  const button=$('.top-status [data-action="sound"]');
  if(!button)return;
  button.setAttribute('aria-label',prefs.sound?'关闭声音':'开启声音');
  if(independentBuild)button.innerHTML=soundButtonArt();
}
const touchDirection = (name, value, label, fallback) =>
  `<button data-dir="${value}" aria-label="${label}"><img class="touch-direction-icon" src="./assets/ui/touch-icons-20261113/${name}.png" alt="${fallback}" width="26" height="26"></button>`;
function profilePortrait(character){
  const portrait=CLASSIC_PROFILE_PORTRAITS[character.slug];
  return portrait
    ? `<img class="sprite profile-portrait" src="./${portrait.file}" width="56" height="56" alt="" aria-hidden="true">`
    : sprite(character.sprite);
}
const char=id=>CHARACTERS.find(c=>c.id===id)||CHARACTERS[0],mode=id=>MODES.find(m=>m.id===id)||MODES[0];
const draftMapNames={courtyard:'庭院 · 自定义技术试稿',town:'街区 · 自定义技术试稿',factory:'工场 · 自定义技术试稿'};
let mapDirectory={maps:[],draftMaps:[],defaultMap:null},mapDirectoryStatus='loading',mapDirectoryError='',mapDirectoryPromise=null;
const sourceMapCache=new Map();
const allMaps=()=>[...mapDirectory.maps,...mapDirectory.draftMaps];
const mapInfo=(id,fallback=null)=>allMaps().find(m=>m.id===id)||fallback||state?.rooms?.find(r=>r.map===id)?.mapInfo||(state?.currentRoom?.map===id?state.currentRoom.mapInfo:null)||null;
const mapName=(id,fallback=null)=>mapInfo(id,fallback)?.name||draftMapNames[id]||(id==='source-201'?'中国城01':String(id));
const maxSeats=r=>Math.max(1,Number(r?.maxSeats??r?.max??r?.mapInfo?.maxSeats??mapInfo(r?.map)?.maxSeats)||8);
const mapDimensions=info=>info?.width&&info?.height?`${info.width}列 × ${info.height}行`:'尺寸待核对';
const sourceKind=info=>info?.kind==='source-map';
const canPreviewMap=info=>!!info?.playable&&!(info.artCoverage?.missingCount>0);
function unavailableMapReason(info){if(info?.playable&&info.artCoverage?.missingCount>0)return '场景美术制作中（缺'+info.artCoverage.missingCount+'类）';return ({SOURCE_FILE_MISSING:'地图文件缺失',SOURCE_RULE_UNSUPPORTED:'此地图玩法尚未接入',SOURCE_UNKNOWN_ELEMENT:'部分地图资源尚未齐全',SOURCE_SPAWNS:'出生位置尚待核对',SOURCE_SPAWN_BLOCKED:'出生位置尚待核对',SOURCE_FOOTPRINT_BOUNDS:'建筑占地尚待核对',SOURCE_HASH_MISMATCH:'地图文件校验未通过'})[info?.unavailableCode]||'地图数据尚待核对';}
async function loadMapDirectory(force=false){
  if(mapDirectoryStatus==='ready'&&!force)return mapDirectory;
  if(mapDirectoryPromise)return mapDirectoryPromise;
  mapDirectoryStatus='loading';mapDirectoryError='';
  mapDirectoryPromise=network.maps().then(data=>{if(!Array.isArray(data.maps)||!Array.isArray(data.draftMaps))throw new Error('地图目录格式不正确。');mapDirectory={maps:data.maps,draftMaps:data.draftMaps,defaultMap:data.defaultMap??null};mapDirectoryStatus='ready';return mapDirectory;}).catch(error=>{mapDirectoryStatus='error';mapDirectoryError=error.message;throw error;}).finally(()=>mapDirectoryPromise=null);
  return mapDirectoryPromise;
}
async function loadSourceMap(id){
  if(sourceMapCache.has(id))return sourceMapCache.get(id);
  const pending=network.map(id).then(data=>{const map=data.sourceMap;if(!map||map.kind!=='source-map'||map.id!==id||!Number.isInteger(map.width)||!Number.isInteger(map.height)||map.layers?.length!==3)throw new Error('该地图的完整预览数据暂不可用。');return map;}).catch(error=>{sourceMapCache.delete(id);throw error;});
  sourceMapCache.set(id,pending);return pending;
}
function mapDetails(id){
  const info=mapInfo(id);
  const playable=canPreviewMap(info)?'当前可用模式：'+(info.playableModes||[]).map(id=>mode(id).name).join('、'):esc(unavailableMapReason(info));
  const sourceNote=sourceKind(info)?'源数据候选。地图格值、占地与出生坐标取自留存的社区客户端资料，原始版本与完整像素碰撞仍待核对。':'自定义技术试稿，仅供功能测试。';
  const notes=independentBuild?'':`<p class="notice">${sourceNote}</p><p><a href="./docs/SOURCE_MAP_RUNTIME_INTERFACE.md" target="_blank" rel="noopener">查看来源与核对记录</a></p>`;
  showModal(independentBuild?'道场信息':'地图来源与核对状态',`<h3>${esc(mapName(id))}</h3><p>${mapDimensions(info)} · 最多 ${info?.maxSeats||'待核对'} 人</p><p>${playable}</p>${notes}`,'<button class="btn primary" data-action="close-modal">了解了</button>','map-info');
}

const clock=seconds=>`${Math.floor(Math.max(0,seconds)/60).toString().padStart(2,'0')}:${Math.floor(Math.max(0,seconds)%60).toString().padStart(2,'0')}`;
const cosmetics=[{id:'jade',name:'玉青原色',desc:'保留角色手绘原色'},{id:'sunset',name:'暖霞映衣',desc:'偏暖显示滤镜'},{id:'moon',name:'月下清辉',desc:'冷色显示滤镜'}];
const wardrobeDescription={jade:'角色原有服饰',sunset:'朱绢暖金，梅纹点缀',moon:'靛绢银边，云纹点缀'};
function wardrobeLook(hero,skin,cls=''){
  const file=independentBuild&&SPRING_WARDROBE_ART[hero.slug]?.[skin];
  return file?`<img class="sprite wardrobe-look ${cls}" src="./${file}" width="512" height="512" alt="">`:sprite(hero.sprite,cls);
}
const STORAGE_KEY='qqtang-rebuild-v2';
let prefs={sound:true,volume:.2,character:'maomao',skin:'jade',records:[]};try{prefs={...prefs,...JSON.parse(localStorage.getItem('qqtang-rebuild-v2')||'{}')};}catch{}
if(!CHARACTERS.some(c=>c.id===prefs.character))prefs.character='maomao';
if(!cosmetics.some(c=>c.id===prefs.skin))prefs.skin='jade';
prefs.records=mergeRecords(prefs.records);
prefs.volume=Math.max(0,Math.min(1,Number(prefs.volume)||0));
let state=null,view='login',channel='free',modeFilter='all',connected=false,modal='',modalGameId=null,lastFocus=null,lastFingerprint='',draftCharacter=prefs.character,busy=false,pressed=new Set(),held=null,lastInput=0,lastRoomId=null,lastChat='';
let connectionRecoveredAt=null;
let connectionState='lost';
let toastTimers=[];
const roomFeedback=new Map();
const finishSeen=new Set();
const playerName=p=>p.isBot?char(p.character).name+' · AI':p.name;
const characterDisplayName=name=>({毛毛:'关羽',道童:'关羽',阿莎:'林冲',月影:'林冲',悟空:'孙悟空',山岳:'孙悟空',泰坦:'赵云',莲花:'赵云'})[name]||name;
const endReasonText=reason=>({'team-eliminated':'一方队伍全部离场','all-players-out':'全体角色离场','all-waves-cleared':'全部波次已通关','time-limit':'对局时间结束',objective:'达成模式目标'})[reason]||'对局结束';
const room=()=>state?.currentRoom;
const me=()=>room()?.members.find(m=>m.id===state?.session?.id);
const owner=()=>!!room()&&room().ownerId===state?.session?.id;
function recordKey(record){return record.gameId&&record.playerId&&record.playerId!=='legacy'?JSON.stringify([record.gameId,record.playerId]):JSON.stringify([record.gameId||'legacy-game','legacy',record.finishedAt||record.date||'',record.character||'',Boolean(record.won),Number(record.score)||0]);}
function mergeRecords(...groups){
  const records=new Map();
  for(const group of groups)for(const record of Array.isArray(group)?group:[]){
    if(!record||typeof record.mode!=='string')continue;
    const normalized={...record,playerId:record.playerId||'legacy',playerName:record.playerName||'历史身份',finishedAt:record.finishedAt||null};
    records.set(recordKey(normalized),normalized);
  }
  return [...records.values()].sort((a,b)=>(Date.parse(b.finishedAt)||0)-(Date.parse(a.finishedAt)||0)).slice(0,30);
}
function save(){
  const pendingRecords=[...prefs.records];
  const persist=()=>{try{const latest=JSON.parse(localStorage.getItem(STORAGE_KEY)||'{}')||{};prefs.records=mergeRecords(latest.records,pendingRecords,prefs.records);localStorage.setItem(STORAGE_KEY,JSON.stringify(prefs));}catch{}};
  if(navigator.locks?.request)navigator.locks.request(STORAGE_KEY+'-write',persist).catch(persist);else persist();
}
function toast(text){
  const notice=$('#toast');
  for(const timer of toastTimers)clearTimeout(timer);
  notice.textContent=text;
  notice.classList.add('show');
  toastTimers=[setTimeout(()=>{
    notice.classList.remove('show');
    delete notice.dataset.phase;
  },3200)];
  if(independentBuild){
    notice.dataset.phase='enter';
    toastTimers.push(
      setTimeout(()=>delete notice.dataset.phase,140),
      setTimeout(()=>notice.dataset.phase='exit',3020),
    );
  }
}
function syncAudio(){if(!room()?.game)gameAudio.resetEvents();gameAudio.setPreferences(prefs);gameAudio.setScene(view==='battle'?'battle':'lobby',{paused:Boolean(room()?.paused||room()?.game?.status==='finished'),hidden:document.hidden});}
function sound(){void gameAudio.unlock().then(ready=>{if(ready)void gameAudio.play('ui-click');});}
function attributes(c){return `<div class="attribute-bars">${[['糖泡',c.capacity,c.maxCapacity],['威力',c.range,c.maxRange],['速度',c.speed,c.maxSpeed]].map(([name,n,max])=>`<div class="attribute"><span>${name}</span><span class="bar"><i style="width:${n/max*100}%"></i></span><b>${n}<small> / ${max}</small></b></div>`).join('')}</div>`;}
function frame(content){return `<div class="game-shell${independentBuild?' festival-shell':''}${view==='battle'?' playing':''}"><header class="titlebar"><div class="game-brand"><span><h1>${GAME_NAME}</h1><small>${GAME_TAGLINE}</small></span></div><span class="edition-tag">春节预览</span><div class="top-status"><button class="connection ${connected?'online':'offline'}" data-action="reconnect" title="重新连接本地服务">${connectionLabel()}</button><span class="top-user"><span class="avatar">${profilePortrait(char(state.session.character))}</span><strong class="nickname">${esc(state.session.name)}</strong></span><button class="icon-btn" data-action="sound" aria-label="${prefs.sound?'关闭':'开启'}声音">${soundButtonArt()}</button><button class="icon-btn" data-action="settings" aria-label="系统设置">${ico('settings')}</button></div></header><nav class="main-nav" aria-label="游戏导航">${[['lobby','rooms',independentBuild?'百灯会':'频道大厅'],['characters','person','角色资料'],['shop','shop','商城试穿'],['records','trophy','对战记录']].map(([id,i,n])=>`<button class="nav-tab ${view===id||id==='lobby'&&['room','battle','channels'].includes(view)?'active':''}" data-action="nav" data-view="${id}" ${view===id?'aria-current="page"':''}>${ico(i)}${n}</button>`).join('')}<button class="nav-tab nav-help" data-action="rules">${ico('help')}游戏指南</button></nav><main class="content">${content}</main><footer class="app-footer"><span>${GAME_NAME} · ${GAME_TAGLINE}</span><span>${independentBuild?'独立春节预览':'自建本地服务 · 不连接腾讯服务器'}</span></footer></div>`;}
function loginPage(){return `<main class="login-screen"><div class="login-art"><span class="login-world-title">新春云灯驿</span><div class="login-quote"><h2>云灯迎春</h2><p>和伙伴一起来道场过招。</p></div></div><section class="login-panel panel"><h1 class="login-game-title"><img src="./assets/branding/linghu-wordmark-login-1024.png" alt="" aria-hidden="true"><span class="sr-only">${GAME_NAME}</span></h1><p class="subtitle">${GAME_TAGLINE}</p>${independentBuild?'':'<div class="notice">非腾讯官方客户端；本地身份无需 QQ 密码。</div>'}<form id="login-form"><div class="field"><label for="nickname">你的昵称</label><input id="nickname" maxlength="12" value="灵葫旅人" autocomplete="off" required></div><label class="field-label">选择初始角色</label><div class="login-characters">${CHARACTERS.map(c=>`<button type="button" class="portrait-choice ${draftCharacter===c.id?'selected':''}" data-action="draft-character" data-character="${c.id}" aria-pressed="${draftCharacter===c.id}">${profilePortrait(c)}<strong>${c.name}</strong></button>`).join('')}</div><button class="btn primary large" type="submit" ${busy?'disabled':''}>${busy?'正在连接…':independentBuild?'进入百灯会':'进入仙境'} ${ico('next')}</button><p id="login-error" class="error-message" role="alert" hidden></p></form><p class="login-note">启动本地服务后可在多个浏览器标签页加入同一房间，人数依地图而定。陪练会明确标为 AI。</p></section></main>`;}
function channelsPage(){const rooms=state.rooms;return `<div class="page-heading"><div><p class="eyebrow">REGION & CHANNEL</p><h2>选择频道</h2><p>区域、频道、小区，回到熟悉的出发顺序。</p></div><span class="tag">本机开发大区</span></div><div class="channel-layout"><section class="announcement panel"><div class="panel-title"><h3>公告栏</h3><span>新春</span></div><div class="announcement-art"></div><div class="announcement-copy"><h3>春灯道场</h3><p>房间人数依地图确定，红蓝组队、角色差异与同伴营救由本地服务运行。</p>${independentBuild?'<p>进入道场邀请好友，或者和 AI 一起练习。</p>':'<p>普通竞技、比武、抢包山、热血足球、推箱子、合作探险拥有各自的规则。</p><div class="notice">历史原版存在多个版本。本轮数值和地图中未确认的部分在游戏指南中单独说明。</div>'}</div></section><section class="channel-picker panel"><div class="panel-title"><h3>小区选择</h3><span class="connection online">本地服务</span></div><div class="region-strip">当前区域 <strong>本机开发大区</strong><small>本机练习频道</small></div><div class="channel-tabs">${[['free','自由频道'],['practice','练习频道']].map(([id,name])=>`<button class="filter ${channel===id?'active':''}" data-action="channel" data-channel="${id}" aria-pressed="${channel===id}">${name}</button>`).join('')}</div><div class="district-grid">${[1,2,3].map(n=>{const id=n===1?channel:channel+'-'+n;return `<button class="district-card" data-action="district" data-channel="${id}"><span class="signal">▂▄▆</span><span><h3>${channel.startsWith('practice')?'练习':'自由'}小区 ${String(n).padStart(2,'0')}</h3><p>${rooms.filter(r=>r.channel===id).length} 个实际房间</p></span>${ico('next')}</button>`;}).join('')}</div><div class="channel-footer"><button class="btn secondary" data-action="logout">切换本地身份</button><button class="btn primary" data-action="district" data-channel="${channel}">进入大厅 ${ico('next')}</button></div></section></div>`;}
function roomCard(r){const waiting=r.status==='waiting',info=mapInfo(r.map,r.mapInfo),limit=maxSeats(r);return `<article class="room-card"><span class="room-number">${esc(String(r.id).slice(-3).toUpperCase())}</span><span class="room-mode">${esc(mode(r.mode).name)}</span><div class="room-copy"><h3>${esc(r.name)}</h3><p>${esc(mapName(r.map,r.mapInfo))} · ${r.count}/${limit} 席 · ${r.botCount} 位 AI</p><small>${mapDimensions(info)}${!independentBuild&&info?.kind==='draft-map'?' · 自定义技术试稿':''}</small></div><div class="seat-dots" aria-label="${r.count}个已用席位，地图最多${limit}席">${Array.from({length:limit},(_,i)=>`<i class="${i<r.count?i%2?'blue':'red':'empty'}"></i>`).join('')}</div><div class="room-actions"><span class="tag">${waiting?'等待加入':r.status==='finished'?'刚刚结束':'对局中'}</span><button class="btn secondary" data-action="join" data-room="${esc(r.id)}" ${waiting?'':'disabled'}>进入房间 ${ico('next')}</button></div></article>`;}
function profilePanel(){const c=char(state.session.character);return `<aside class="profile-panel panel"><div class="panel-title"><h3>我的角色</h3><span class="tag">本地身份</span></div><div class="profile-stage cosmetic-${esc(prefs.skin)}">${sprite(c.sprite)}</div><div class="profile-info"><h3>${esc(state.session.name)}</h3><span>${c.name}</span></div>${attributes(c)}<div class="profile-actions"><button class="btn secondary" data-action="nav" data-view="characters">更换角色</button><button class="btn ghost" data-action="nav" data-view="shop">试穿外观</button></div><div class="quick-tips"><h4>糖泡小贴士</h4><p>糖泡约 5 秒后炸出糖浆。被困时靠近队友，敌方接触会让你离场。</p><button class="text-btn" data-action="rules">查看各模式玩法 ${ico('next')}</button></div></aside>`;}
function lobbyPage(){const all=state.rooms.filter(r=>r.channel===channel),visible=all.filter(r=>modeFilter==='all'||r.mode===modeFilter);return `<div class="page-heading spring-lobby-heading"><div><p class="eyebrow">LOBBY · LOCAL DISTRICT</p><h2>游戏大厅</h2><p>本机开发大区 <span class="crumb">›</span> ${channel.startsWith('practice')?'练习':'自由'}频道 <span class="crumb">›</span> 本地小区</p></div><div class="toolbar"><button class="btn secondary" data-action="nav" data-view="channels">${ico('back')}返回频道</button><button class="btn primary" data-action="create">${ico('plus')}创建房间</button></div></div><div class="lobby-layout"><section class="room-browser panel"><div class="panel-title"><h3>房间列表</h3><span class="room-count">${all.length} 个实际房间</span></div><div class="mode-tabs"><button class="filter ${modeFilter==='all'?'active':''}" data-action="filter" data-mode="all">全部</button>${MODES.map(m=>`<button class="filter ${modeFilter===m.id?'active':''}" data-action="filter" data-mode="${m.id}">${m.name}</button>`).join('')}</div><div class="room-cards">${visible.length?visible.map(roomCard).join(''):`<div class="empty-state">${ico('emptyRooms')}<h3>这里还没有房间</h3><p>创建房间，邀请其他标签页的玩家加入，或添加 AI 陪练。</p><button class="btn primary" data-action="create">创建房间</button></div>`}</div><div class="lobby-message"><strong>系统</strong><p>欢迎来到${GAME_NAME}。房间、席位、聊天和对战来自当前本地服务。AI 与浏览器玩家分别标识。</p></div></section>${profilePanel()}</div>`;}
function seat(member,index){const r=room(),limit=maxSeats(r),locked=r.lockedSeats.includes(index),self=member?.id===state.session.id;if(index>=limit)return `<div class="seat empty locked" aria-label="${index+1}号席位，此地图不适用"><div class="seat-top"><span>${index+1} 号席位</span><span>不适用</span></div><div class="seat-art">${ico('closedSeat')}</div><h3 class="seat-name">此图不适用</h3><span class="seat-meta">本地图最多 ${limit} 人</span></div>`;if(!member)return `<div class="seat empty ${locked?'locked':''}"><div class="seat-top"><span>${index+1} 号席位</span><span>${locked?'已关闭':'空闲'}</span></div><div class="seat-art">${ico(locked?'closedSeat':'waitingSeat')}</div><h3 class="seat-name">${locked?'暂不开放':'等待玩家'}</h3>${owner()?`<button class="seat-control text-btn" data-action="seat" data-seat="${index}" data-locked="${!locked}">${locked?'开放席位':'关闭席位'}</button>`:'<span class="seat-meta">可从大厅加入</span>'}</div>`;const c=char(member.character);return `<div class="seat ${member.team} ${self?'self':''}"><div class="seat-top"><span>${index+1} 号席位 ${self?'· 你':''}</span><span class="tag">${member.id===r.ownerId?'房主':member.isBot?`${ico('aiCompanion')}AI 陪练`:member.ready?'已准备':'未准备'}</span></div><div class="seat-art ${self?'cosmetic-'+esc(prefs.skin):''}">${sprite(c.sprite)}</div><h3 class="seat-name">${esc(playerName(member))}</h3><span class="seat-meta">${c.name} · ${member.team==='red'?'红队':'蓝队'}</span></div>`;}
function chatLines(){return room().chat.length?room().chat.map(m=>`<div class="chat-line"><strong>${esc(m.name)}：</strong><span>${esc(m.text)}</span></div>`).join(''):'<p class="muted">系统：欢迎进入房间。聊天仅发送到当前本地房间。</p>';}
function chatPanel(){return `<section class="room-chat"><div class="chat-messages" role="log" aria-label="房间聊天">${chatLines()}</div><form class="chat-form" id="chat-form"><label class="sr-only" for="chat-input">房间聊天内容</label><input id="chat-input" maxlength="200" placeholder="说点什么吧…（仅当前房间）" autocomplete="off"><button class="btn secondary" type="submit">发送</button></form></section>`;}
function roomPage(){const r=room(),self=me(),botCount=r.members.filter(p=>p.isBot).length,limit=maxSeats(r),info=mapInfo(r.map,r.mapInfo);return `<div class="page-heading spring-room-heading"><div><p class="eyebrow">ROOM · ${esc(String(r.id).slice(-5).toUpperCase())}</p><h2>${esc(r.name)}</h2><p>${mode(r.mode).name} · ${r.members.length}/${limit} 席 · ${r.members.filter(m=>!m.isBot).length} 位浏览器玩家</p></div><div class="toolbar"><button class="btn secondary" data-action="leave">${ico('back')}返回大厅</button>${owner()?'<button class="btn secondary" data-action="config">房间属性</button>':''}</div></div><div class="room-layout"><section class="room-stage panel"><div class="panel-title"><h3>队伍席位</h3><span>${mapDimensions(info)} · 此图最多 ${limit} 人</span></div><div class="seat-grid">${Array.from({length:8},(_,i)=>seat(r.members.find(p=>p.seat===i),i)).join('')}</div><div class="team-strip"><span>我的队伍</span><button class="btn ${self?.team==='red'?'primary':'secondary'} red-choice" data-action="team" data-team="red" ${r.mode==='adventure'?'disabled':''}>红队</button><button class="btn ${self?.team==='blue'?'primary':'secondary'} blue-choice" data-action="team" data-team="blue" ${r.mode==='adventure'?'disabled':''}>蓝队</button><button class="btn ghost" data-action="choose">更换角色</button>${owner()?`<button class="btn secondary" data-action="add-bot" ${r.members.length>=limit?'disabled':''}>${ico('plus')}添加 AI</button>${botCount?'<button class="btn ghost" data-action="remove-bot">移除 AI</button>':''}`:''}</div>${chatPanel()}</section><aside class="room-control panel"><div class="panel-title"><h3>本局设置</h3><span class="tag">${owner()?'你是房主':'玩家'}</span></div><p class="art-work-status" id="map-art-status" role="status"></p><div class="map-preview"><canvas id="map-preview" width="480" height="416" aria-label="${esc(mapName(r.map,r.mapInfo))}，${mapDimensions(info)}，地图预览"></canvas><span>${esc(mapName(r.map,r.mapInfo))}</span></div><p id="map-preview-status" class="muted" role="status">正在载入地图…</p><dl class="room-facts"><dt>模式</dt><dd>${mode(r.mode).name}</dd><dt>时长</dt><dd>${r.duration/60} 分钟</dd><dt>组队</dt><dd>${r.mode==='adventure'?'合作闯关':'红蓝对抗'}</dd><dt>地图规格</dt><dd>${mapDimensions(info)}</dd><dt>地图来源</dt><dd>${sourceKind(info)?'源数据候选':'自定义技术试稿'}</dd></dl><p class="mode-description">${mode(r.mode).description}</p><button class="text-btn" data-action="map-info" data-map="${esc(r.map)}">地图核对状态</button><div class="room-button-stack">${owner()?`<button class="btn primary large" data-action="start">${ico('play')}开始游戏</button>`:`<button class="btn ${self?.ready?'secondary':'primary'} large" data-action="ready" data-ready="${!self?.ready}">${ico('check')}${self?.ready?'取消准备':'准备'}</button>`}</div><p class="ready-note">${owner()?'其他真人准备后，房主可开始游戏。AI 自动准备。':'准备后等待房主开局。'}<br>方向键移动 · 空格操作</p></aside></div>`;}
function battlePage(){const r=room(),g=r.game;return `<div class="match-heading"><div><p class="eyebrow">${mode(g.mode).name} · ${esc(mapName(r.map,r.mapInfo))} · ${g.width}列 × ${g.height}行</p><h2>${g.mode==='adventure'?'并肩探险':'糖泡对决'}</h2></div><div class="scoreboard"><span class="team-score red">红队 <b id="red-score">0</b></span><span class="match-clock" id="clock">${clock(r.duration)}</span><span class="team-score blue">${g.mode==='adventure'?'关卡':'蓝队'} <b id="blue-score">0</b></span></div><div class="match-actions">${owner()?`<button class="btn secondary" data-action="pause">${ico('pause')}暂停</button>`:''}<button class="btn secondary" data-action="leave-confirm">离开</button></div></div><div class="battle-layout"><section class="arena-panel panel"><div class="arena-caption"><span>☯ ${esc(r.name)}</span><span id="match-state" aria-live="polite">对局进行中</span></div><p class="art-work-status" id="arena-art-status" role="status"></p><canvas id="arena" width="960" height="832" tabindex="0" aria-label="${g.width}列${g.height}行糖泡对战棋盘。方向键移动，空格操作，1使用针道具。"></canvas><div class="battle-hint"><span><kbd>↑ ↓ ← →</kbd> 移动</span><span><kbd>空格</kbd> 放泡 / 踢泡 / 推箱</span><span><kbd>1</kbd> 使用针道具</span></div></section>${independentBuild?'<details class="festival-match-notes"><summary>成员与对局动态</summary>':''}<aside class="battle-panel panel"><div class="panel-title"><h3>对局成员</h3><span id="alive-count"></span></div><div id="battle-roster"></div><div class="my-stats" id="my-stats"></div><div class="event-feed"><h4>对局动态</h4><div id="event-list" role="log"></div></div><p class="mode-description">${mode(g.mode).description}</p><button class="btn secondary" data-action="rules">查看玩法</button></aside>${independentBuild?'</details>':''}</div><div class="touch-controls" aria-label="触屏控制"><div class="dpad">${touchDirection('up','0,-1','向上','↑')}${touchDirection('left','-1,0','向左','←')}${touchDirection('down','0,1','向下','↓')}${touchDirection('right','1,0','向右','→')}</div><div class="touch-actions"><button class="btn secondary" data-action="item">${ico('needle')}道具 1</button><button class="btn primary large" data-action="bomb">${ico('bubble')}${g.mode==='soccer'?'踢糖泡':g.mode==='push'?'推射箱子':'放糖泡'}</button></div></div>`;}
function charactersPage(){return `<div class="page-heading"><div><p class="eyebrow">CHARACTER SELECT</p><h2>角色资料</h2><p>关羽、林冲、孙悟空与赵云，一起踏入金玉云纹的道家世界。</p></div></div><div class="character-grid">${CHARACTERS.map(c=>`<button class="character-card ${c.id===state.session.character?'selected':''}" data-action="character" data-character="${c.id}" aria-pressed="${c.id===state.session.character}"><div class="character-art${independentBuild?'':' cosmetic-'+esc(prefs.skin)}">${wardrobeLook(c,prefs.skin)}</div><div class="character-copy"><span class="tag">${c.id===state.session.character?'当前角色':'道家Q版英雄'}</span><h3>${c.name}</h3><p>${c.description}</p>${attributes(c)}<span class="btn ${c.id===state.session.character?'primary':'secondary'}">${c.id===state.session.character?'已选择':'选择角色'}</span></div></button>`).join('')}</div>`;}
function shopPage(){
  const hero=char(state.session.character);
  const selectedSkin=cosmetics.find(s=>s.id===prefs.skin);
  const cards=cosmetics.map(skin=>{
    const selected=skin.id===prefs.skin;
    const preview=independentBuild?wardrobeLook(hero,skin.id,'wardrobe-card-look'):`<span class="cosmetic-swatch ${skin.id}">☯</span>`;
    return `<button class="cosmetic-card panel ${selected?'selected':''}" data-action="skin" data-skin="${skin.id}" aria-pressed="${selected}">
      ${preview}<h3>${skin.name}</h3><p>${independentBuild?wardrobeDescription[skin.id]:skin.desc}</p>
      <span class="btn ${selected?'primary':'secondary'}">${independentBuild?ico(selected?'wardrobeInUse':'wardrobeTryOn'):''}${selected?'使用中':'免费试穿'}</span>
    </button>`;
  });
  return `<div class="page-heading"><div><h2>商城 · 本地试穿</h2><p>${independentBuild?'试穿搭配保存在当前浏览器。':'本轮提供外观试穿与本机保存，无 Q币支付、商城服务或属性加成。'}</p></div></div>
    <div class="wardrobe-layout"><section class="wardrobe-preview panel${independentBuild?'':' cosmetic-'+esc(prefs.skin)}">
    <div class="wardrobe-display">${wardrobeLook(hero,prefs.skin)}</div><h3>${hero.name}</h3><p>${selectedSkin.name}</p></section>
    <section class="wardrobe-items">${cards.join('')}<p class="notice">${independentBuild?'当前试穿显示在衣坊和角色资料。':'试穿搭配保存在这台设备。'}</p></section></div>`;
}
function recordsPage(){const records=prefs.records;return `<div class="page-heading"><div><p class="eyebrow">LOCAL MATCH HISTORY</p><h2>对战记录</h2><p>对战记录保存在当前浏览器，同局的不同玩家分别记录。</p></div></div><div class="record-summary"><div class="stat"><small>对局场次</small><strong>${records.length}</strong></div><div class="stat"><small>获胜场次</small><strong>${records.filter(r=>r.won).length}</strong></div><div class="stat"><small>累计表现分</small><strong>${records.reduce((a,r)=>a+(Number(r.score)||0),0)}</strong></div></div><section class="record-list panel">${records.length?records.map(r=>`<div class="record-row"><span class="result-mark ${r.won?'won':r.draw?'draw':'defeat'}">${r.won?'胜':r.draw?'平':'负'}</span><div><h3>${esc(r.mode)}</h3><small>${esc(r.date)}</small></div><span>${esc(r.playerName||'历史身份')} · ${esc(characterDisplayName(r.character))}</span><span>${Number(r.score)||0} 分</span><span>${clock(Number(r.elapsed)||0)}</span></div>`).join(''):`<div class="empty-state">${ico('emptyRecords')}<h3>下一局，写下你的故事</h3><p>前往大厅加入房间，结算后会自动保存记录。</p></div>`}</section>`;}
function render(){
  syncAudio();
  if(view==='login'){app.innerHTML=loginPage();return;}
  const active=document.activeElement;
  const chatDraft=active?.id==='chat-input'?{value:active.value,start:active.selectionStart,end:active.selectionEnd}:null;
  const restoreReadyFocus=view==='room'&&active?.matches('.festival-ready-action [data-action="ready"]');
  const matchNotesOpen=$('.festival-match-notes')?.open;
  const pages={channels:channelsPage,lobby:independentBuild?festivalLobbyPage:lobbyPage,
    room:independentBuild?festivalRoomPage:roomPage,battle:battlePage,characters:charactersPage,
    shop:shopPage,records:recordsPage};
  app.innerHTML=frame((pages[view]||pages.lobby)());
  lastChat='';
  if(view==='room'){
    drawPreview();
    if(restoreReadyFocus)$('.festival-ready-action [data-action="ready"]')?.focus({preventScroll:true});
    updateChat();
    if(chatDraft&&$('#chat-input')){
      const input=$('#chat-input');
      input.value=chatDraft.value;
      input.focus({preventScroll:true});
      input.setSelectionRange(chatDraft.start,chatDraft.end);
    }
  }
  if(view==='battle'){
    if(matchNotesOpen)$('.festival-match-notes')?.setAttribute('open','');
    updateBattle();
  }
}
function festivalRoomCard(r){
  const waiting=r.status==='waiting';
  const full=(r.availableSeats??maxSeats(r)-r.count)<=0 && r.botCount===0;
  const joinable=waiting&&!full;
  const phase=r.status==='finished'?'finished':waiting?(full?'full':'waiting'):'playing';
  const label={finished:'刚结束',waiting:'可加入',full:'暂无空席',playing:'对局中'}[phase];
  const signal={finished:'roomFinished',waiting:'roomJoinable',full:'atCapacity',playing:'arenaRunning'}[phase];
  return `<article class="festival-invite">
    <div class="festival-invite-art"></div>
    <div class="festival-invite-info">
      <div class="festival-invite-meta"><span class="festival-mode-label">${ico(mode(r.mode).id)}${esc(mode(r.mode).name)}</span><span class="festival-signal" data-phase="${phase}">${ico(signal)}${label}</span></div>
      <h3>${esc(r.name)}</h3>
      <p>${esc(mapName(r.map,r.mapInfo))} · ${r.count}/${maxSeats(r)} 人${r.botCount?` · ${r.botCount} 位 AI`:''}</p>
      <button class="btn secondary" data-action="join" data-room="${esc(r.id)}" ${joinable?'':'disabled'}>入席 ${ico('next')}</button>
    </div>
  </article>`;
}

function festivalLobbyPage(){
  const shown=state.rooms.filter(r=>modeFilter==='all'||r.mode===modeFilter);
  const hero=char(state.session.character);
  return `<div class="festival-hub">
    <section class="festival-hub-hero" aria-labelledby="festival-hub-title">
      <div class="festival-hub-copy">
        <h2 id="festival-hub-title">百灯会</h2>
        <p>迎春邀伙伴，一起到春灯道场过招。</p>
        <button class="btn primary large" data-action="create">${ico('plus')}发起对局</button>
      </div>
    </section>
    <aside class="festival-player-card panel" aria-label="我的角色">
      <div class="festival-player-portrait">${profilePortrait(hero)}</div>
      <div><small>${hero.name}</small><strong>${esc(state.session.name)}</strong></div>
      <button class="btn secondary" data-action="nav" data-view="characters">更换角色</button>
    </aside>
    <section class="festival-invitations" aria-labelledby="festival-invites-title">
      <div class="festival-section-head">
        <h2 id="festival-invites-title">道场邀约</h2>
        <label>${modeFilter==='all'?'':ico(mode(modeFilter).id)}玩法 <select data-festival-mode aria-label="筛选玩法"><option value="all">全部玩法</option>${MODES.map(m=>`<option value="${m.id}" ${modeFilter===m.id?'selected':''}>${m.name}</option>`).join('')}</select></label>
      </div>
      <div class="festival-invite-grid">${shown.length?shown.map(festivalRoomCard).join(''):`<div class="empty-state festival-invites-empty">${ico('emptyRooms')}<h3>${modeFilter==='all'?'还没有邀约':'当前玩法暂无邀约'}</h3><button class="btn primary" data-action="create">发起对局</button></div>`}</div>
    </section>
  </div>`;
}

function festivalMemberMark(member,r){
  if(member.isBot)return ico('aiCompanion');
  const mark=member.id===r.ownerId?'host':member.ready?'ready':'not-ready';
  return springMotionMark(mark,roomFeedback.get(member.id));
}

function festivalTeam(r,team,title){
  const members=r.members.filter(m=>r.mode==='adventure'||m.team===team);
  return `<section class="festival-team panel festival-team-${team}" aria-labelledby="festival-team-${team}">
    <h2 id="festival-team-${team}">${title} <span>${members.length} 人</span></h2>
    ${members.length?`<ul>${members.map(m=>{
      const hero=char(m.character);
      const label=m.id===r.ownerId?'房主':m.isBot?'AI 陪练':m.ready?'已准备':'待准备';
      return `<li><div class="festival-team-portrait">${profilePortrait(hero)}</div><div>
        <strong>${esc(playerName(m))}${m.id===state.session.id?' · 你':''}</strong>
        <small>${hero.name}</small><span class="festival-team-status">${festivalMemberMark(m,r)}${label}</span>
      </div></li>`;
    }).join('')}</ul>`:'<p class="festival-team-empty">等待伙伴入席</p>'}
  </section>`;
}

function festivalTeamChoice(team,currentTeam){
  const selected=team===currentTeam;
  return `<button class="btn ${selected?'primary':'secondary'}" data-action="team" data-team="${team}" aria-pressed="${selected}">${ico(team==='red'?'redTeam':'blueTeam')}${team==='red'?'红队':'蓝队'}<span class="festival-team-selected">${selected?ico('selectedTeam'):''}</span></button>`;
}

function festivalRoomPage(){
  const r=room(),self=me(),isOwner=owner(),limit=maxSeats(r),info=mapInfo(r.map,r.mapInfo);
  const soloTeam=r.mode==='adventure';
  const bots=r.members.filter(m=>m.isBot).length;
  const open=Array.from({length:limit},(_,i)=>i).filter(i=>!r.members.some(m=>m.seat===i));
  return `<div class="festival-gathering">
    <header class="festival-gathering-head">
      <button class="btn secondary" data-action="leave">${ico('back')}返回百灯会</button>
      <div><h2>${esc(r.name)}</h2><p class="festival-mode-label">${ico(mode(r.mode).id)}${mode(r.mode).name} · ${r.members.length}/${limit} 人</p></div>
      ${isOwner?'<button class="btn secondary" data-action="config">对局设置</button>':''}
    </header>
    <div class="festival-gathering-stage ${soloTeam?'festival-solo':''}">
      <section class="festival-court panel" aria-labelledby="festival-court-title">
        <div class="festival-court-head"><div><h2 id="festival-court-title">${esc(mapName(r.map,r.mapInfo))}</h2><p>${mapDimensions(info)} · ${r.duration/60} 分钟</p></div><button class="text-btn" data-action="map-info" data-map="${esc(r.map)}">地图详情</button></div>
        <div class="map-preview"><canvas id="map-preview" width="480" height="416" aria-label="${esc(mapName(r.map,r.mapInfo))}，${mapDimensions(info)}，地图预览"></canvas></div>
        <p id="map-preview-status" role="status" class="festival-preview-status">${ico('mapLoading')}正在载入地图…</p><p id="map-art-status" class="sr-only" role="status"></p>
      </section>
      ${festivalTeam(r,'red',soloTeam?'同行队':'红队')}
      ${soloTeam?'':festivalTeam(r,'blue','蓝队')}
    </div>
    <section class="festival-ready-bar panel" aria-label="开局和队伍操作">
      <div class="festival-ready-tools">
        ${soloTeam?'':festivalTeamChoice('red',self?.team)+festivalTeamChoice('blue',self?.team)}
        <button class="btn secondary" data-action="choose">更换角色</button>
      </div>
      <div class="festival-ready-action">
        ${isOwner?`<button class="btn primary large" data-action="start">${ico('play')}开始对局</button>`:`<button class="btn ${self?.ready?'secondary':'primary'} large" data-action="ready" data-ready="${!self?.ready}" aria-pressed="${!!self?.ready}">${self?festivalMemberMark(self,r):ico('check')}${self?.ready?'取消准备':'准备入场'}</button>`}
      </div>
    </section>
    <div class="festival-room-utilities">
      <section class="festival-open-seats panel" aria-labelledby="festival-seats-title"><h2 id="festival-seats-title">席位</h2>
        ${open.length?`<ul>${open.map(i=>{const locked=r.lockedSeats.includes(i);return `<li>${ico(locked?'closedSeat':'waitingSeat')}<span>${i+1} 号 · ${locked?'已关闭':'空席'}</span>${isOwner?`<button class="text-btn" data-action="seat" data-seat="${i}" data-locked="${!locked}">${locked?'开放':'关闭'}</button>`:''}</li>`;}).join('')}</ul>`:'<p>席位已占用</p>'}
        ${isOwner?`<div class="festival-bot-tools"><button class="btn secondary" data-action="add-bot" ${open.every(i=>r.lockedSeats.includes(i))?'disabled':''}>添加 AI</button>${bots?'<button class="btn secondary" data-action="remove-bot">移除 AI</button>':''}</div>`:''}
      </section>
      <section class="festival-chat panel" aria-labelledby="festival-chat-title"><h2 id="festival-chat-title">房间聊天</h2>${chatPanel()}</section>
    </div>
  </div>`;
}

function captureRoomFeedback(previous,next){
  if(!previous||!next||previous.id!==next.id||previous.game||next.game){
    roomFeedback.clear();
    return;
  }
  const now=performance.now();
  const before=new Map(previous.members.filter(m=>!m.isBot).map(m=>[m.id,m]));
  const after=new Set(next.members.map(m=>m.id));
  for(const [id,motion] of roomFeedback){
    if(!after.has(id)||now-motion.at>=springMarkDurations[motion.name])roomFeedback.delete(id);
  }
  const handoff=previous.ownerId!==next.ownerId&&before.has(previous.ownerId);
  for(const member of next.members){
    const initial=before.get(member.id);
    if(member.isBot||!initial)continue;
    if(member.id===next.ownerId){
      if(handoff)roomFeedback.set(member.id,{name:'host',at:now});
    }else if(initial.ready!==member.ready){
      roomFeedback.set(member.id,{name:member.ready?'ready':'cancelled',at:now});
    }
  }
}

function accept(snapshot){
  if(!snapshot?.session)return;
  const previousGame=room()?.game;
  if(independentBuild)captureRoomFeedback(room(),snapshot.currentRoom);
  setConnection('online');
  state=snapshot;const r=room(),had=lastRoomId;lastRoomId=r?.id||null;gameAudio.consumeGame(r?.game);
  if(['result','paused'].includes(modal)&&(!r?.game||r.game.id!==modalGameId||(modal==='result'&&r.game.status!=='finished')||(modal==='paused'&&!r.paused)))closeModal();
  if(r){if(r.game)view='battle';else if(!['characters','shop','records'].includes(view)||had!==r.id)view='room';}else if(['room','battle','login'].includes(view))view='lobby';
  const fingerprint=JSON.stringify([view,state.session,state.rooms,r?{id:r.id,name:r.name,mode:r.mode,map:r.map,duration:r.duration,ownerId:r.ownerId,members:r.members,lockedSeats:r.lockedSeats,paused:r.paused,game:r.game?{id:r.game.id,status:r.game.status}:null}:null]);
  if(fingerprint!==lastFingerprint){lastFingerprint=fingerprint;render();}else if(view==='battle')updateBattle();
  syncAudio();if(view==='room')updateChat();
  if(r?.game?.status==='finished'&&!finishSeen.has(r.game.id)){
    const revealDelay=independentBuild&&!reducedBattleMotion.matches&&previousGame?.id===r.game.id
      &&previousGame.status==='playing'?Math.max(independentEliminationDelay(r.game),springMonsterEliminationDelay(r.game)):0;
    if(showResult(r.game,revealDelay))finishSeen.add(r.game.id);
  }
  if(r?.game&&r.paused&&modal!=='paused'&&!modal)showPaused();
}
function setConnection(status){
  const online=status==='online';
  const changed=connectionState!==status;
  if(!online)connectionRecoveredAt=null;
  else if(!connected&&state&&view!=='login')connectionRecoveredAt=performance.now();
  connectionState=status;
  connected=online;
  if(!online)gameAudio.resetEvents();
  const el=$('.top-status .connection');
  if(el&&changed){el.className='connection '+(online?'online':'offline');el.innerHTML=connectionLabel();}
}
function showModal(title,body,actions='',kind='generic'){lastFocus=document.activeElement;modal=kind;modalGameId=['result','paused'].includes(kind)?room()?.game?.id||null:null;modalRoot.innerHTML=`<div class="modal-backdrop"><section class="modal${independentBuild?' festival-dialog':''}" role="dialog" aria-modal="true" aria-labelledby="modal-title" tabindex="-1"><div class="modal-head"><h2 id="modal-title">${title}</h2>${kind==='paused'?'':`<button class="icon-btn" data-action="close-modal" aria-label="关闭弹窗">${ico('close')}</button>`}</div><div class="modal-body">${body}</div>${actions?`<div class="modal-actions">${actions}</div>`:''}</section></div>`;app.inert=true;document.body.classList.add('modal-open');pressed.clear();held=null;requestAnimationFrame(()=>($('#modal-root input')||$('#modal-root button')||$('#modal-root [role=dialog]'))?.focus());}
function closeModal(){modal='';modalGameId=null;modalRoot.innerHTML='';app.inert=false;document.body.classList.remove('modal-open');if(lastFocus?.isConnected)lastFocus.focus();pressed.clear();held=null;}
function showPaused(){
  const host=owner();
  const text='<p>房主已暂停，计时和对局状态均已冻结。</p>';
  const art=host?'resume':'wait';
  const body=independentBuild?`<div class="festival-pause-copy"><img class="festival-pause-art" src="./assets/ui/spring-festival-pause-v1/${art}.png" width="256" height="256" alt="">${text}</div>`:text;
  showModal('对局已暂停',body,host?'<button class="btn primary" data-action="resume">继续游戏</button>':'<p class="muted">等待房主继续。</p>','paused');
}
function rules(){
  const available=independentBuild?MODES.filter(m=>allMaps().some(map=>map.playableModes?.includes(m.id))):MODES;
  const controls=independentBuild?'方向键或 WASD 移动，空格放糖泡。触屏可以使用画面下方的操作键。被困后，靠近的队友可以营救你。拾取针后按 1 自救。':'方向键移动，空格放糖泡。热血足球用空格踢糖泡，推箱子用方向配合空格推射。被困后队友相邻接触营救，敌方接触淘汰。拾取针后按 1 自救。';
  const note=independentBuild?'练习房支持本地联机，AI 席位会明确标记，商城提供外观试穿。':'源地图版本、碰撞与动作仍在核对，试稿只用于功能测试。商城提供本地试穿。';
  const lessons=independentBuild?`<details class="spring-tutorial-guide"><summary>普通竞技图解</summary><div class="spring-tutorial-cards">
    <figure><img src="./assets/ui/spring-tutorial/01-bubble-and-escape.png" alt="" width="640" height="480" loading="lazy"><figcaption><strong>放泡与走位</strong><span>放泡后拐弯避开横、竖爆炸线路。</span></figcaption></figure>
    <figure><img src="./assets/ui/spring-tutorial/02-team-rescue.png" alt="" width="640" height="480" loading="lazy"><figcaption><strong>队友营救</strong><span>火焰散开后，走到困泡队友正相邻的一格。</span></figcaption></figure>
    <figure><img src="./assets/ui/spring-tutorial/03-needle-escape.png" alt="" width="640" height="480" loading="lazy"><figcaption><strong>持针自救</strong><span>被困时按 1，或点触屏道具键，消耗一枚针解除困泡。</span></figcaption></figure>
  </div></details>`:'';
  showModal(`${GAME_NAME} · 游戏指南`,`<div class="rules-list">${available.map(m=>`<article><h3>${m.name}</h3><p>${m.description}</p></article>`).join('')}</div><div class="notice"><strong>基础操作</strong> ${controls}</div>${lessons}<p class="muted">${note}</p>`, '<button class="btn primary" data-action="close-modal">了解了</button>','rules');
}
function configForm(create){
  const defaultMap=mapDirectory.defaultMap??(independentBuild?SPRING_LANTERN_COURT.id:'source-201');
  const r=create?{name:`${mapName(defaultMap)}练习房`,mode:'classic',map:defaultMap,duration:180,members:[]}:room();
  const info=mapInfo(r.map),humans=create?1:r.members.filter(m=>!m.isBot).length,limit=Number(info?.maxSeats)||4,maxBots=Math.max(0,limit-humans),bots=Math.min(maxBots,create?3:r.members.filter(m=>m.isBot).length);
  const modeAllowed=id=>!!info?.playableModes?.includes(id);
  const option=m=>`<option value="${esc(m.id)}" ${m.id===r.map?'selected':''} ${canPreviewMap(m)?'':'disabled'} title="${esc(canPreviewMap(m)?'':unavailableMapReason(m))}">${esc(m.name)} · ${mapDimensions(m)} · ${m.maxSeats}人${canPreviewMap(m)?'':' · '+esc(unavailableMapReason(m))}</option>`;
  return `<form id="config-form" data-create="${create}" data-human-count="${humans}"><div class="field"><label for="room-name">房间名称</label><input id="room-name" maxlength="16" value="${esc(r.name)}" required></div><div class="config-grid"><div class="field"><label for="room-mode">游戏模式</label><select id="room-mode">${MODES.map(m=>`<option value="${m.id}" ${m.id===r.mode?'selected':''} ${modeAllowed(m.id)?'':'disabled'}>${m.name}${modeAllowed(m.id)?'':' · 此图暂不可用'}</option>`).join('')}</select></div><div class="field"><label for="room-map">选择地图（${allMaps().length}）</label><select id="room-map" aria-describedby="map-choice-note" ${mapDirectoryStatus==='ready'?'':'disabled'}>${independentBuild?mapDirectory.draftMaps.map(option).join(''):`<optgroup label="社区源地图 · 来源待核对">${mapDirectory.maps.map(option).join('')}</optgroup><optgroup label="自定义技术试稿">${mapDirectory.draftMaps.map(option).join('')}</optgroup>`}</select></div><div class="field"><label for="room-bots">AI 席位</label><select id="room-bots">${Array.from({length:maxBots+1},(_,i)=>`<option value="${i}" ${i===bots?'selected':''}>${i} 位 AI</option>`).join('')}</select></div><div class="field"><label for="room-duration">时长</label><select id="room-duration">${[60,120,180,300].map(n=>`<option value="${n}" ${n===r.duration?'selected':''}>${n/60} 分钟</option>`).join('')}</select></div></div><p id="map-choice-note" class="notice" role="status">${configMapNote(info,humans)}</p>${independentBuild?'':'<details><summary>地图来源与核对状态</summary><p>源数据候选取自留存的社区客户端文件，尚未确认腾讯原始版本和完整像素碰撞。试稿地图只用于功能测试。</p><a href="./docs/SOURCE_MAP_RUNTIME_INTERFACE.md" target="_blank" rel="noopener">查看详细核对记录</a></details>'}<p class="muted">人数和可用模式随地图确定；灰色地图尚不能开始。AI会明确标示。</p><div class="modal-actions"><button type="button" class="btn secondary" data-action="close-modal">取消</button><button type="submit" class="btn primary" ${canPreviewMap(info)?'':'disabled'}>${create?'创建并进入':'保存设置'}</button></div></form>`;
}
function configMapNote(info,humans){return info?`${esc(info.name)} · ${mapDimensions(info)} · 最多 ${info.maxSeats} 人。${independentBuild?'':sourceKind(info)?'源数据候选，腾讯原始版本与完整碰撞仍待核对。':'自定义技术试稿。'}${humans>info.maxSeats?'当前真人数超过此图上限，请先调整房间成员。':''}`:mapDirectoryStatus==='error'?'地图目录未能载入：'+esc(mapDirectoryError):'正在载入地图目录…';}
function syncConfigMap(){
  const form=$('#config-form');if(!form)return;const info=mapInfo($('#room-map').value),humans=Number(form.dataset.humanCount)||1,bots=$('#room-bots'),previous=Number(bots.value),limit=Math.max(0,(info?.maxSeats||0)-humans);
  bots.innerHTML=Array.from({length:limit+1},(_,i)=>`<option value="${i}" ${i===Math.min(previous,limit)?'selected':''}>${i} 位 AI</option>`).join('');
  const modes=$('#room-mode');for(const option of modes.options)option.disabled=!info?.playableModes?.includes(option.value);if(modes.selectedOptions[0]?.disabled)modes.value=info?.playableModes?.[0]||'';
  $('#map-choice-note').innerHTML=configMapNote(info,humans);
  form.querySelector('button[type="submit"]').disabled=!canPreviewMap(info)||humans>info.maxSeats;
}
function choose(){showModal('选择角色',`<div class="login-characters">${CHARACTERS.map(c=>`<button class="portrait-choice ${state.session.character===c.id?'selected':''}" data-action="choose-character" data-character="${c.id}">${profilePortrait(c)}<strong>${c.name}</strong></button>`).join('')}</div><p class="muted">糖泡、威力和速度因角色而异。</p>`,'','choose');}
function settings(){showModal('系统设置',`<div class="setting-row"><span>游戏声音</span><button class="btn secondary" data-action="modal-sound" aria-label="游戏声音" aria-pressed="${prefs.sound}">${soundSettingLabel()}</button></div><div class="field"><label for="volume">音量 <b id="volume-label">${Math.round(prefs.volume*100)}%</b></label><input type="range" id="volume" min="0" max="100" value="${prefs.volume*100}"></div><p class="notice">游戏状态由本地服务判定，切换标签页不会暂停其他玩家。房主可主动暂停整局；失焦仅释放自己的移动按键。</p>`,`${independentBuild&&!room()?'<button class="btn secondary" data-action="logout">切换本地身份</button>':''}<button class="btn primary" data-action="close-modal">完成设置</button>`,'settings');}
function resultCrest(result){
  const still=`<img class="result-crest" src="./${result.file}" alt="" width="512" height="512">`;
  if(!independentBuild)return still;
  const animation=SPRING_RESULT_MOTION[result.id];
  return `<picture><source type="image/apng" media="(prefers-reduced-motion: no-preference)" srcset="./${animation}">${still}</picture>`;
}
function showResult(g,revealDelay=0){
  const p=g.players.find(p=>p.id===state.session.id);
  if(!p)return false;
  const result=resultPresentation(g.winnerTeam,p.team,g.mode);
  if(!result)return false;
  const won=result.id==='victory',draw=result.id==='draw';
  if(!prefs.records.some(record=>record.gameId===g.id&&record.playerId===p.id)){
    prefs.records.unshift({gameId:g.id,playerId:p.id,playerName:p.name,finishedAt:new Date().toISOString(),
      mode:mode(g.mode).name,character:char(p.character).name,won,draw,score:p.score,
      elapsed:Math.round(g.time/1000),date:new Date().toLocaleString('zh-CN')});
  }
  prefs.records=prefs.records.slice(0,30);
  save();
  const present=()=>{
    if(view!=='battle'||room()?.game?.id!==g.id)return;
    const ranking=[...g.players].sort((a,b)=>b.score-a.score).map(player=>
      `<tr${player.id===p.id?' class="self"':''}><td>${esc(playerName(player))}${player.id===p.id?' · 你':''}</td><td>${player.team==='red'?'红队':'蓝队'}</td><td>${player.score}</td></tr>`).join('');
    const crest=resultCrest(result),pose=independentBuild?resultCharacterMarkup(p.character,result.id):'';
    const art=pose?`<div class="result-art-pair">${pose}${crest}</div>`:crest;
    showModal('本局结算',`<div class="result-banner result-${result.id}">${art}<span class="result-outcome">${result.label}</span><h3>${mode(g.mode).name}</h3><p>${esc(endReasonText(g.endReason))} · ${clock(g.time/1000)}</p></div><table class="result-table"><thead><tr><th scope="col">玩家</th><th scope="col">队伍</th><th scope="col">表现分</th></tr></thead><tbody>${ranking}</tbody></table><p class="muted">本局成绩已保存在当前浏览器。</p>`,
      '<button class="btn secondary" data-action="leave">返回大厅</button><button class="btn primary" data-action="return-room">返回房间</button>','result');
    void gameAudio.play(result.id);
  };
  if(revealDelay>0)setTimeout(present,revealDelay);
  else present();
  return true;
}
function updateChat(){const el=$('.chat-messages');if(!el||!room())return;const signature=JSON.stringify(room().chat);if(signature!==lastChat){el.innerHTML=chatLines();el.scrollTop=el.scrollHeight;lastChat=signature;}}
function updateBattle(){const g=room()?.game;if(!g||!$('#arena'))return;const self=g.players.find(p=>p.id===state.session.id);$('#clock').textContent=clock(g.duration-g.time/1000);$('#red-score').textContent=g.scores.red;$('#blue-score').textContent=g.mode==='adventure'?`${g.wave}/${g.totalWaves}`:g.scores.blue;$('#alive-count').textContent=`${g.players.filter(p=>p.alive).length} 人在场`;$('#battle-roster').innerHTML=g.players.map(p=>`<div class="battle-player ${p.team} ${p.alive?'':'out'}"><span class="avatar">${profilePortrait(char(p.character))}</span><span class="player-copy"><strong>${esc(playerName(p))}${p.id===state.session.id?' · 你':''}</strong><small>${char(p.character).name} · ${p.score}分</small></span>${battlePlayerStatus(p)}</div>`).join('');$('#my-stats').innerHTML=self?[['糖泡',self.capacity],['威力',self.range],['速度',self.speed],['针',self.inventory?.needle||0],...(g.mode==='push'||g.mode==='adventure'?[['生命',self.hp]]:[])].map(([n,v])=>`<div class="stat"><small>${n}</small><strong>${v}</strong></div>`).join(''):'';$('#event-list').textContent=g.events.slice(-3).map(e=>e.text).join(' · ');const status=room().paused?'全房暂停':self?.trappedUntil?'被困中：等待队友接触营救，或有针时按1':!self?.alive?self?.respawnAt?'等待复活':'你已离场，正在观战':self?.carrying?'携带包子，返回本方基地！':'对局进行中';if($('#match-state').textContent!==status)$('#match-state').textContent=status;}
function battlePlayerStatus(player){
  const [id,label]=player.trappedUntil?['trapped','被困']:
    !player.alive?(player.respawnAt?['respawn','待复活']:['departed','离场']):
    player.carrying?['carrying','携包']:['active','在场'];
  const icon=independentBuild?`<img src="./assets/ui/spring-festival-battle-status-v1/${id}.png" width="19" height="19" alt="">`:'';
  return `<span class="player-status${icon?' festival-player-status':''}">${icon}${label}</span>`;
}
function updateAdventureBanner(game, canvas) {
  if (!independentBuild || game.mode !== 'adventure') return;
  const wave = game.events.find(event => event.type === 'wave' && event.wave === game.wave);
  let banner = canvas.previousElementSibling;
  if (!banner?.matches('.spring-wave-banner')) {
    banner = document.createElement('div');
    banner.className = 'spring-wave-banner';
    banner.setAttribute('role', 'status');
    banner.innerHTML = '<img alt=""><span></span>';
    canvas.before(banner);
  }
  const age = game.time - wave?.time;
  const phase = age >= 0 && age < 75 ? 'folded'
    : age >= 75 && age < 175 ? 'unfurl' : 'settled';
  if (banner.dataset.phase !== phase) banner.dataset.phase = phase;
  if (banner.dataset.wave === String(game.wave)) return;
  banner.dataset.wave = game.wave;
  const badge = banner.querySelector('img');
  if ([1, 2, 3].includes(game.wave)) badge.src = `./assets/ui/spring-adventure-wave-badges-v1/wave-${game.wave}.png`;
  const total = wave?.monsters ?? game.monsters.length;
  banner.querySelector('span').textContent = game.wave === 3
    ? `首领波 · ${total} 只怪物` : `第 ${game.wave} 波 · ${total} 只怪物`;
}
const actorPaintState=new WeakMap();
const independentGameplayPoses=createIndependentGameplayPoses();
const RUN_PHASE_RESET_MS=520;
const RUN_STEP_ART_MS=200;
function eventFacing(event,fallback){
  return Number.isInteger(event?.dx)&&Number.isInteger(event.dy)&&Math.abs(event.dx)+Math.abs(event.dy)===1
    ? {dx:event.dx,dy:event.dy}:fallback;
}
const springCourtArt={};
const springBattleEffects=createSpringBattleEffects();
const reducedBattleMotion=matchMedia('(prefers-reduced-motion: reduce)');
function loadSpringCourtArt(){
  const files={
    floor:'assets/ui/spring-festival-v1/arena/master-v1.png',
    1:'assets/ui/spring-festival-v4/court-props/ward-stone.png',
    2:'assets/ui/spring-festival-v4/court-props/gift-crate.png',
  };
  return Promise.allSettled(Object.entries(files).map(async ([key,file])=>{
    const image=new Image();
    image.src='./'+file;
    await image.decode();
    springCourtArt[key]=image;
  }));
}
function paintBoard(canvas,g,preview=false){
  if(!canvas)return;
  if(!preview)updateAdventureBanner(g,canvas);
  const ctx=canvas.getContext('2d'),cell=g.sourceMap?40:64,unit=cell/64,now=performance.now(),density=2;
  const logicalWidth=g.width*cell,logicalHeight=g.height*cell;
  if(canvas.width!==logicalWidth*density)canvas.width=logicalWidth*density;
  if(canvas.height!==logicalHeight*density)canvas.height=logicalHeight*density;
  ctx.setTransform(density,0,0,density,0,0);
  canvas.dataset.logicalWidth=logicalWidth;canvas.dataset.logicalHeight=logicalHeight;canvas.dataset.renderDensity=density;
  canvas.style.setProperty('--map-ratio',g.width/g.height);
  ctx.clearRect(0,0,logicalWidth,logicalHeight);ctx.fillStyle='#e5e9d6';ctx.fillRect(0,0,logicalWidth,logicalHeight);
  let history=actorPaintState.get(canvas);
  if(!history||history.gameId!==g.id){history={gameId:g.id,players:new Map(),monsters:new Map(),finishedAt:null};actorPaintState.set(canvas,history);}
  if(g.status==='finished')history.finishedAt??=now;
  const drawScaled=draw=>{ctx.save();ctx.scale(unit,unit);draw();ctx.restore();};
  const festivalEffects=independentBuild&&!preview&&g.map===SPRING_LANTERN_COURT.id
    ?springBattleEffects.forBoard(g,reducedBattleMotion.matches):null;
  const drawGroundEffects=()=>drawScaled(()=>{
    if(g.mode==='bun')for(const team of ['red','blue']){
      const b=g.objectives[team];if(!b)continue;
      ctx.fillStyle=team==='red'?'#c7655c66':'#5a8fc166';ctx.fillRect(b.x*64-5,b.y*64-5,74,74);
      if(!drawBattleProp(ctx,'bun',b.x*64-8,b.y*64-10,80,80))drawSprite(ctx,5,b.x*64-8,b.y*64-10,80,80);ctx.fillStyle='#335749';ctx.font='bold 20px Microsoft YaHei';ctx.textAlign='center';ctx.fillText(String(b.buns),b.x*64+32,b.y*64+55);
    }
    festivalEffects?.ground(ctx);
    for(const p of g.pickups){if(p.availableAt>g.time)continue;
      const inset=p.type==='bun'?0:5,size=p.type==='bun'?64:54;
      if(drawBattlePickup(ctx,p,p.x*64+inset,p.y*64+inset,size,size))continue;
      if(p.sceneId==null&&Object.hasOwn(PICKUP_FALLBACK_SLOTS,p.type))drawSprite(ctx,PICKUP_FALLBACK_SLOTS[p.type],p.x*64+inset,p.y*64+inset,size,size,'pickups');
    }
    for(const b of g.blasts){if(festivalEffects?.hazard(ctx,b)||drawBattleBlast(ctx,b.x*64-10,b.y*64-10,84,84)||drawSprite(ctx,0,b.x*64-10,b.y*64-10,84,84,'effects'))continue;const grad=ctx.createRadialGradient(b.x*64+32,b.y*64+32,3,b.x*64+32,b.y*64+32,42);grad.addColorStop(0,'#fff9dfee');grad.addColorStop(.4,'#f7bb4fcc');grad.addColorStop(1,'#f6ca5c00');ctx.fillStyle=grad;ctx.fillRect(b.x*64-10,b.y*64-10,84,84);}
  });
  const rescueEvents = new Map(), trapStarts = new Map();
  const bubblePlacements = new Map();
  const actorEvents = independentBuild&&!preview?currentSpringPlayerEvents(g.events,g.time):null;
  const actorTimelines=independentBuild&&!preview?independentActorTimelineEvents(g.events):null;
  const gameplayPoseEvents=independentBuild&&!preview?currentGameplayPoseEvents(g.events):null;
  if (!preview) {
    for (const event of g.events) {
      if (event.type === 'rescued') rescueEvents.set(event.playerId, event);
      if (event.type === 'trapped') trapStarts.set(event.playerId, event);
      if (independentBuild && event.type === 'bubble-placed') bubblePlacements.set(event.playerId, event);
    }
  }
  const entities=[];
  for(const b of g.bombs)entities.push({sortY:(b.y+.8)*cell,draw:()=>{
    festivalEffects?.behindBubble(ctx,b);
    if(!drawBattleBubble(ctx,b.x*64-5,b.y*64-5,74,74))drawSprite(ctx,3,b.x*64-5,b.y*64-5,74,74,'tiles');
    if(!preview){ctx.fillStyle='#165e58';ctx.font='bold 16px sans-serif';ctx.textAlign='center';ctx.fillText(Math.max(.1,(b.explodeAt-g.time)/1000).toFixed(1),b.x*64+32,b.y*64+52);}
  }});
  const monsterMotion=independentBuild&&!preview?observeSpringMonsterMotion(g,history.monsters,now,reducedBattleMotion.matches):null;
  for(const m of g.monsters)if(m.alive||monsterMotion?.has(m.id))entities.push({sortY:(m.y+.8)*cell,draw:()=>{
    const painted=drawBattleMonster(ctx,m,g,m.x*64-10,m.y*64-20,84,84,monsterMotion?.get(m.id));
    if(!m.alive)return;
    if(!painted&&g.mapKind==='draft-map'&&g.mode==='adventure'&&m.entityId==null&&m.sourceEntityId==null)drawSprite(ctx,m.boss?6:4,m.x*64-10,m.y*64-20,84,84);ctx.fillStyle='#ae5565';ctx.fillRect(m.x*64+6,m.y*64-7,52*m.hp/m.maxHp,4);
    if(m.boss){ctx.fillStyle='#8c455a';ctx.font='bold 14px sans-serif';ctx.textAlign='center';ctx.fillText('BOSS',m.x*64+32,m.y*64-12);}
  }});
  const paused=!preview&&independentBuild&&room()?.paused;
  for(const p of g.players){
    const battleEvent=actorTimelines?.get(p.id);
    if(!p.alive){
      history.players.delete(p.id);
      if(battleEvent?.type==='eliminated'){
        const age=g.time-battleEvent.time+(history.finishedAt===null?0:now-history.finishedAt);
        const x=battleEvent.x??p.x,y=battleEvent.y??p.y;
        entities.push({sortY:(y+.8)*cell,draw:()=>{
          drawIndependentTimelinePose(ctx,p.character,eventFacing(battleEvent,p.facing),x*64+32,y*64+59,110,
            'elimination',age,{still:reducedBattleMotion.matches?2:undefined});
        }});
      }
      continue;
    }
    let motion=history.players.get(p.id);
    if(!motion){
      motion={x:p.x,y:p.y,lastMove:-Infinity,start:now,stepAt:-Infinity,stepFacing:null,stepPhase:0,runStartedAt:now};
      history.players.set(p.id,motion);
    }
    if(motion.x!==p.x||motion.y!==p.y){
      const dx=p.x-motion.x,dy=p.y-motion.y;
      const singleStep=Math.abs(dx)+Math.abs(dy)===1;
      const continuous=singleStep&&now-motion.stepAt<=RUN_PHASE_RESET_MS&&motion.stepFacing?.dx===dx&&motion.stepFacing?.dy===dy;
      motion.stepPhase=continuous?1-motion.stepPhase:0;
      if(!continuous)motion.runStartedAt=now;
      motion.stepAt=singleStep?now:-Infinity;
      motion.stepFacing=singleStep?{dx,dy}:null;
      if(now-motion.lastMove>220)motion.start=now;
      motion.x=p.x;motion.y=p.y;motion.lastMove=now;
    }
    if(paused||p.trappedUntil)motion.stepAt=-Infinity;
    entities.push({sortY:(p.y+.8)*cell,draw:()=>{
      ctx.fillStyle=p.team==='red'?'#d77972':'#659ac1';ctx.beginPath();ctx.ellipse(p.x*64+32,p.y*64+51,22,8,0,0,Math.PI*2);ctx.fill();
      const actorCue=actorEvents?.get(p.id);
      const rootX=p.x*64+32,rootY=p.y*64+59;
      const trap=trapStarts.get(p.id);
      const trapAge=trap&&trap.until===p.trappedUntil?g.time-trap.time:260;
      const paintedTrapped=!preview&&p.trappedUntil&&(
        independentBuild&&independentBubbleMotion.draw(ctx,p.character,'capture',trapAge,rootX,rootY,110,reducedBattleMotion.matches)
        ||drawTrappedArt(ctx,p.character,rootX,p.y*64+26,{independent:independentBuild}));
      const hurtHere=battleEvent?.type==='damage'&&(battleEvent.x==null||battleEvent.x===p.x&&battleEvent.y===p.y);
      const hurtAge=hurtHere?g.time-battleEvent.time:Infinity;
      const paintedHurt=!paintedTrapped&&!p.trappedUntil&&hurtHere
        &&(drawIndependentTimelinePose(ctx,p.character,eventFacing(battleEvent,p.facing),rootX,rootY,110,
          'hurt-recovery',hurtAge,{still:reducedBattleMotion.matches?0:undefined})
          ||actorCue?.type==='damage'&&drawSpringHurtPose(ctx,p.character,rootX,rootY,110));
      const gameplayPose=gameplayPoseEvents&&selectGameplayPose(g.mode,p,gameplayPoseEvents.get(p.id),g.time);
      const actionKind=gameplayPoseKind(gameplayPose);
      let paintedAction=!paintedHurt&&actionKind==='needle'
        &&independentGameplayPoses.draw(ctx,gameplayPose,rootX,p.y*64+26,110,reducedBattleMotion.matches);
      const rescue=rescueEvents.get(p.id);
      const escapeAge=g.time-rescue?.time;
      const paintedEscape=independentBuild&&!preview&&!p.trappedUntil&&!paintedHurt&&!paintedAction
        &&rescue&&(rescue.x==null||rescue.x===p.x&&rescue.y===p.y)
        &&independentBubbleMotion.draw(ctx,p.character,'escape',escapeAge,rootX,rootY,110,reducedBattleMotion.matches);
      if(!paintedAction&&!paintedEscape&&!paintedHurt&&gameplayPose&&actionKind!=='needle'){
        paintedAction=independentGameplayPoses.draw(ctx,gameplayPose,rootX,rootY,110,reducedBattleMotion.matches);
      }
      const placement=bubblePlacements.get(p.id);
      const placementFacing=eventFacing(placement,p.facing);
      const paintedPlacement=!paintedTrapped&&!paintedHurt&&!paintedEscape&&!paintedAction&&!p.trappedUntil
        &&placement&&placement.x===p.x&&placement.y===p.y
        &&drawIndependentTimelinePose(ctx,p.character,placementFacing,rootX,rootY,110,'bubble-place',g.time-placement.time);
      if(!paintedTrapped&&!paintedHurt&&!paintedEscape&&!paintedPlacement&&!paintedAction){
        const stepAge=now-motion.stepAt;
        const animated=!preview&&!p.trappedUntil&&(independentBuild
          ?(stepAge<RUN_STEP_ART_MS&&!reducedBattleMotion.matches
            &&drawIndependentTimelinePose(ctx,p.character,motion.stepFacing,rootX,rootY,110,'run',now-motion.runStartedAt))
            ||drawIndependentRunPose(ctx,p.character,motion.stepFacing,rootX,rootY,110,stepAge,motion.stepPhase)
          :now-motion.lastMove<190&&drawCharacterMotion(ctx,p.character,rootX,rootY,110,
            {action:'run',direction:p.facing,elapsedMs:now-motion.start,allowCandidate:true}));
        const directional=!animated&&(independentBuild||!p.trappedUntil)&&drawCharacterIdle(ctx,p.character,p.facing,p.x*64+32,p.y*64+59,110);
        if(!animated&&!directional)drawSprite(ctx,char(p.character).sprite,p.x*64-9,p.y*64-27,82,90);
      }
      if (!preview) {
        if(!festivalEffects?.shield(ctx,p,rootX,p.y*64+4))drawHeldShield(ctx,p,p.x*64-22,p.y*64-50,108,108);
        const paintedCue=(paintedEscape&&escapeAge<210)
          ||festivalEffects?.player(ctx,p,actorCue,rootX,p.y*64+28,{compositeBubble:paintedEscape})
          ||(p.trappedUntil==null&&drawSpringPlayerCue(ctx,actorCue,rootX,p.y*64+28));
        if (!paintedCue && rescue && p.trappedUntil == null) {
          drawRescueCue(ctx,escapeAge,rootX,p.y*64+12);
        }
      }
      if(p.trappedUntil){
        if(!paintedTrapped){
          ctx.fillStyle='#94dbed70';ctx.strokeStyle='#f2ffff';ctx.lineWidth=3;
          ctx.beginPath();ctx.arc(p.x*64+32,p.y*64+26,33,0,Math.PI*2);ctx.fill();ctx.stroke();
        }
        let labelBaseline=33;
        if(paintedTrapped)labelBaseline=independentBuild?62:55;
        const label=Math.max(0,(p.trappedUntil-g.time)/1000).toFixed(1),x=p.x*64+32,y=p.y*64+labelBaseline;
        ctx.fillStyle='#20556a';ctx.textAlign='center';ctx.font='bold 17px sans-serif';
        if(paintedTrapped){ctx.strokeStyle='#f2ffff';ctx.lineWidth=3;ctx.strokeText(label,x,y);}
        ctx.fillText(label,x,y);
      }
      const integratedBun=paintedAction&&actionKind==='carry';
      if(p.carrying&&!integratedBun&&!drawBattleProp(ctx,'bun',p.x*64+31,p.y*64-16,35,35))drawSprite(ctx,5,p.x*64+31,p.y*64-16,35,35);
      if(p.id===state?.session?.id){ctx.fillStyle='#eece63';ctx.beginPath();ctx.moveTo(p.x*64+26,p.y*64-20);ctx.lineTo(p.x*64+38,p.y*64-20);ctx.lineTo(p.x*64+32,p.y*64-11);ctx.fill();}
    }});
  }
  entities.sort((a,b)=>a.sortY-b.sortY);let cursor=0,groundDrawn=false;
  const drawActorRows=boundary=>{if(!groundDrawn){drawGroundEffects();groundDrawn=true;}while(cursor<entities.length&&entities[cursor].sortY<boundary)drawScaled(entities[cursor++].draw);};
  if(g.sourceMap){
    const result=paintSourceMap(ctx,g.sourceMap,{drawActorRows});
    const status=result.failedFiles.length?`贴图读取失败（${result.failedFiles.length}张）`:result.notDecoded?`贴图载入中…`:result.missingElementIds.length?`美术待补 ${result.missingElementIds.length} 类元素`:'道家 Q 版场景制作稿';
    canvas.dataset.artStatus=status;canvas.dataset.missingArt=result.missingElementIds.join(',');canvas.setAttribute('aria-label',`${g.sourceMap.name}，${g.width}列${g.height}行。${status}${canvas.id==='arena'?'。方向键移动，空格放糖泡，1使用针。':''}`);
    const label=canvas.id==='arena'?$('#arena-art-status'):$('#map-art-status');if(label)label.textContent=status;
  }else{
    const springCourt=independentBuild&&g.map===SPRING_LANTERN_COURT.id;
    const floor=springCourt?springCourtArt.floor:null;
    if(floor)ctx.drawImage(floor,0,0,logicalWidth,logicalHeight);
    for(let y=0;y<g.height;y++)for(let x=0;x<g.width;x++){
      if(!floor){
        ctx.fillStyle=(x+y)%2?'#e7ecd9':'#f1f1de';
        ctx.fillRect(x*64,y*64,64,64);
        if(!springCourt)drawSprite(ctx,6,x*64-4,y*64-4,72,72,'tiles');
      }
      const tile=g.grid[y][x];
      if(!tile)continue;
      if(!springCourt){
        drawSprite(ctx,tile===1?4:5,x*64-3,y*64-7,70,70,'tiles');
      }else if(springCourtArt[tile]){
        ctx.drawImage(springCourtArt[tile],x*64,y*64,64,64);
      }else{
        ctx.fillStyle=tile===1?'#53795e':'#9c513a';
        ctx.fillRect(x*64+7,y*64+11,50,44);
      }
    }
    drawActorRows(Infinity);
    const complete=springCourt&&floor&&springCourtArt[1]&&springCourtArt[2];
    canvas.dataset.artStatus=springCourt?(complete?'春节场景画稿':'道场贴图未完整载入'):'自定义技术试稿';
    const label=springCourt&&canvas.id==='arena'?$('#arena-art-status'):null;
    const warning=complete?'':canvas.dataset.artStatus;
    if(label&&label.textContent!==warning)label.textContent=warning;
  }
}
function setMapPreviewStatus(element,icon,text){
  if(!element)return;
  element.textContent=text;
  if(independentBuild)element.insertAdjacentHTML('afterbegin',ico(icon));
}
async function drawPreview(){
  const r=room(),canvas=$('#map-preview'),status=$('#map-preview-status');if(!r||!canvas)return;
  const roomId=r.id,mapId=r.map,info=mapInfo(mapId,r.mapInfo);
  const current=()=>view==='room'&&room()?.id===roomId&&room()?.map===mapId&&$('#map-preview')===canvas;
  setMapPreviewStatus(status,'mapLoading','正在载入'+mapName(mapId,r.mapInfo)+'…');
  try{
    if(sourceKind(info)||String(mapId).startsWith('source-')){
      const source=await loadSourceMap(mapId);if(!current())return;
      const artLoad=await prepareMapArt(source,{retry:true});if(!current())return;
      if(artLoad.failed)throw new Error(`该地图有${artLoad.failed}张贴图未能读取，请重试。`);
      const spawns=[...source.spawnGroups.A,...source.spawnGroups.B].filter((point,index,list)=>list.findIndex(p=>p.x===point.x&&p.y===point.y)===index);
      const players=r.members.map((member,index)=>({...member,...spawns[index],alive:true,trappedUntil:null}));
      if(players.some(p=>!Number.isInteger(p.x)||!Number.isInteger(p.y)))throw new Error('地图出生位置不足，预览已停止。');
      const preview={width:source.width,height:source.height,map:mapId,mapKind:'source-map',geometryStatus:source.geometryStatus,sourceMap:source,mode:r.mode,time:0,grid:source.grid,layers:source.layers,players,bombs:[],blasts:[],pickups:[],monsters:[],objectives:{red:null,blue:null},scores:{red:0,blue:0}};
      paintBoard(canvas,preview,true);setMapPreviewStatus(status,'mapReady',`${source.name} · ${source.width}列 × ${source.height}行 · 最多${source.playerLimit}人 · 源数据候选`);
    }else{
      if(info?.kind!=='draft-map')throw new Error('未找到该地图，预览已停止。');
      paintBoard(canvas,createGame({mode:r.mode,map:mapId,seed:42,participants:r.members}),true);setMapPreviewStatus(status,'mapReady',independentBuild?'道场预览':'自定义技术试稿，仅供功能测试。');
    }
  }catch(error){if(!current())return;canvas.getContext('2d')?.clearRect(0,0,canvas.width,canvas.height);if(status){setMapPreviewStatus(status,'mapFailed','地图预览未能载入：'+error.message+' ');const button=document.createElement('button');button.type='button';button.className='text-btn';button.dataset.action='retry-preview';button.textContent='重试预览';status.append(button);}}
}
function command(action,fields={}){return network.action(action,fields);}
async function act(action,el){switch(action){
  case'draft-character':{const nick=$('#nickname')?.value;draftCharacter=el.dataset.character;render();if(nick!==undefined)$('#nickname').value=nick;break;}
  case'nav':{const next=el.dataset.view;if(room()?.game&&next!=='battle'){showModal('离开当前对局？','<p>离开将退出当前房间，本局角色会由服务端处理。</p>','<button class="btn secondary" data-action="close-modal">继续游戏</button><button class="btn danger" data-action="leave">离开房间</button>','leave');break;}if(room()&&['lobby','channels'].includes(next))await command('leave');view=next;closeModal();render();break;}
  case'channel':channel=el.dataset.channel;render();break;
  case'district':channel=el.dataset.channel;view='lobby';render();break;
  case'filter':modeFilter=el.dataset.mode;render();break;
  case'create':if(room()){toast('请先离开当前房间。');break;}await loadMapDirectory();showModal('创建房间',configForm(true),'','config');break;
  case'config':await loadMapDirectory();showModal('房间属性',configForm(false),'','config');break;
  case'join':await network.join(el.dataset.room);view='room';render();break;
  case'seat':if(Number(el.dataset.seat)>=maxSeats(room()))break;await command('seat',{seat:Number(el.dataset.seat),locked:el.dataset.locked==='true'});break;
  case'add-bot':if(room().members.length>=maxSeats(room())){toast('此地图的席位已满。');break;}await command('config',{bots:room().members.filter(m=>m.isBot).length+1});break;
  case'remove-bot':await command('config',{bots:Math.max(0,room().members.filter(m=>m.isBot).length-1)});break;
  case'team':await command('team',{team:el.dataset.team});break;
  case'ready':await command('ready',{ready:el.dataset.ready==='true'});break;
  case'start':await command('start');view='battle';render();window.scrollTo(0,0);$('#arena')?.focus({preventScroll:true});break;
  case'choose':choose();break;
  case'character':case'choose-character':await command('character',{character:el.dataset.character});prefs.character=el.dataset.character;save();closeModal();render();break;
  case'bomb':{if(!connected){toast('正在恢复连接，请稍候。');break;}const data=await network.input({type:'bomb'});if(!data.accepted)toast(room()?.mode==='soccer'?'身边没有可踢的糖泡。':room()?.mode==='push'?'面朝方向没有可操作的箱子。':'当前无法放置糖泡。');break;}
  case'item':{const data=await network.input({type:'item'});if(!data.accepted)toast('被困且持有针道具时才能自救。');break;}
  case'pause':await command('pause',{paused:true});break;
  case'resume':await command('pause',{paused:false});closeModal();break;
  case'return-room':if(room()?.game)await command('return');closeModal();view=room()?'room':'lobby';render();break;
  case'leave-confirm':showModal('离开当前对局？','<p>确定退出当前房间？其他玩家可继续对局。</p>','<button class="btn secondary" data-action="close-modal">留下继续</button><button class="btn danger" data-action="leave">离开房间</button>','leave');break;
  case'leave':await command('leave');closeModal();view='lobby';render();break;
  case'skin':prefs.skin=el.dataset.skin;save();render();toast('已保存当前浏览器的试穿效果。');break;
  case'map-info':mapDetails(el.dataset.map);break;case'retry-preview':await drawPreview();break;
  case'rules':rules();break;case'settings':settings();break;
  case'sound':prefs.sound=!prefs.sound;save();syncAudio();updateSoundButton();toast(prefs.sound?'声音已开启':'声音已关闭');break;
  case'modal-sound':prefs.sound=!prefs.sound;el.innerHTML=soundSettingLabel();el.setAttribute('aria-pressed',String(prefs.sound));save();syncAudio();updateSoundButton();break;
  case'close-modal':closeModal();break;
  case'reconnect':{
    if(independentBuild&&!connected)setConnection('reconnecting');
    if(await network.restore(accept,setConnection)){toast('已重新连接本地服务。');}
    else if(independentBuild&&network.hasSession){setConnection('lost');toast('本地服务暂不可用，可稍后重连。');}
    else{setConnection('lost');await network.logout();state=null;view='login';lastRoomId=null;closeModal();render();toast('请重新建立本地身份。');}
    break;
  }
  case'logout':await network.logout();state=null;view='login';lastRoomId=null;closeModal();render();break;
}}
document.addEventListener('click',event=>{const el=event.target.closest('[data-action]');if(!el||el.disabled)return;event.preventDefault();sound();act(el.dataset.action,el).catch(error=>toast(error.message));});
document.addEventListener('submit',async event=>{event.preventDefault();try{
  if(event.target.id==='login-form'){if(busy)return;const name=$('#nickname').value.trim();if(!name){$('#login-error').textContent='请输入昵称。';return;}busy=true;event.target.querySelector('button[type=submit]').disabled=true;const data=await network.login(name,draftCharacter,accept,setConnection);state=data;prefs.character=draftCharacter;save();view=independentBuild?'lobby':'channels';busy=false;render();}
  else if(event.target.id==='config-form'){const name=$('#room-name').value.trim();if(!name){toast('房间名称不能为空。');return;}const config={name,mode:$('#room-mode').value,map:$('#room-map').value,bots:Number($('#room-bots').value),duration:Number($('#room-duration').value),channel};const info=mapInfo(config.map),humans=Number(event.target.dataset.humanCount)||1;if(!canPreviewMap(info)||!info.playableModes.includes(config.mode)||config.bots+humans>info.maxSeats){toast('请按地图人数与可用模式调整房间。');return;}if(event.target.dataset.create==='true')await network.create(config);else await command('config',config);closeModal();view='room';render();}
  else if(event.target.id==='chat-form'){const input=$('#chat-input'),text=input.value.trim();if(!text)return;await command('chat',{text});input.value='';updateChat();}
}catch(error){busy=false;if(view==='login'){const el=$('#login-error');if(el){el.hidden=false;el.textContent=error.message;}$('#login-form button[type=submit]')?.removeAttribute('disabled');}else toast(error.message);}});
document.addEventListener('change',event=>{if(event.target.id==='room-map')syncConfigMap();else if(event.target.matches('[data-festival-mode]')){modeFilter=event.target.value;render();$('[data-festival-mode]')?.focus({preventScroll:true});}});

document.addEventListener('input',event=>{if(event.target.id==='volume'){prefs.volume=Number(event.target.value)/100;$('#volume-label').textContent=event.target.value+'%';save();syncAudio();}});
window.addEventListener('storage',event=>{if(event.key!==STORAGE_KEY)return;try{const latest=JSON.parse(event.newValue||'{}')||{};prefs.records=mergeRecords(latest.records);if(view==='records'&&state&&!modal)render();}catch{}});
const directions={arrowup:[0,-1],w:[0,-1],arrowdown:[0,1],s:[0,1],arrowleft:[-1,0],a:[-1,0],arrowright:[1,0],d:[1,0]};
function sendMove(dir){if(view!=='battle'||modal||room()?.paused||room()?.game?.status!=='playing'||!connected)return;network.input({type:'move',dx:dir[0],dy:dir[1]}).catch(()=>{});lastInput=performance.now();}
document.addEventListener('keydown',event=>{if(modal){if(event.key==='Escape'&&modal!=='paused'){event.preventDefault();closeModal();return;}if(event.key==='Tab'){const f=[...modalRoot.querySelectorAll('button,input,select')].filter(e=>!e.disabled),first=f[0],last=f.at(-1);if(event.shiftKey&&document.activeElement===first){event.preventDefault();last?.focus();}else if(!event.shiftKey&&document.activeElement===last){event.preventDefault();first?.focus();}}return;}if(view!=='battle'||event.target.matches('input,select,textarea'))return;const key=event.key.toLowerCase();if(directions[key]||[' ','1','escape'].includes(key))event.preventDefault();if(directions[key]){pressed.add(key);if(!event.repeat)sendMove(directions[key]);}if(event.repeat)return;if(key===' ')act('bomb',{}).catch(error=>toast(error.message));if(key==='1')act('item',{}).catch(error=>toast(error.message));if(key==='escape'){if(owner())command('pause',{paused:true}).catch(error=>toast(error.message));else act('leave-confirm',{});}});
document.addEventListener('keyup',event=>pressed.delete(event.key.toLowerCase()));
document.addEventListener('pointerdown',event=>{const el=event.target.closest('[data-dir]');if(!el)return;event.preventDefault();held=el.dataset.dir.split(',').map(Number);el.setPointerCapture(event.pointerId);sendMove(held);});
for(const e of ['pointerup','pointercancel'])document.addEventListener(e,()=>held=null);
window.addEventListener('blur',()=>{pressed.clear();held=null;});document.addEventListener('visibilitychange',()=>{if(document.hidden){pressed.clear();held=null;}else void gameAudio.unlock();syncAudio();});
function animate(now){if(view==='battle'&&room()?.game){paintBoard($('#arena'),room().game);const dir=held||directions[[...pressed][0]];if(dir&&now-lastInput>=90)sendMove(dir);}requestAnimationFrame(animate);}
for(const event of ['pointerdown','keydown'])document.addEventListener(event,()=>{void gameAudio.unlock();},{once:true});
void gameAudio.loadManifest();
const artLoads=[loadArt(),loadBattleArt({springFestival:independentBuild}),loadMapDirectory().catch(()=>null)];
if(independentBuild){
  void loadIndependentBattleTimelines();
  void independentGameplayPoses.load();
  void loadSpringResultCharacters();
  artLoads.push(loadSpringCourtArt(),loadCharacterIdle({independent:true}),loadIndependentRunPoses(),
    loadTrappedArt({independent:true}),loadSpringPlayerArt(),springBattleEffects.load(),independentBubbleMotion.load());
}
if(!independentBuild){
  loadTrappedArt();
  loadCharacterIdle();
  artLoads.push(loadMapArt(),loadCharacterMotion().catch(()=>null));
}
const startupProgress=$('#spring-startup-progress');
if(startupProgress)startupProgress.max=artLoads.length+1;
const artStatus=await Promise.allSettled(artLoads.map(load=>load.finally(()=>{
  if(startupProgress)startupProgress.value++;
})));
if(await network.restore(accept,setConnection))view=room()?.game?'battle':room()?'room':independentBuild?'lobby':'channels';
if(startupProgress)startupProgress.value=startupProgress.max;
render();
if(artStatus.some(result=>result.status==='rejected'))toast('部分图件加载失败，可刷新后重试。');
requestAnimationFrame(animate);
