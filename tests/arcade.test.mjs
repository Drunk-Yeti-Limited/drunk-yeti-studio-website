import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import {pathToFileURL} from 'node:url';
import path from 'node:path';
const root=path.resolve(process.argv[2]||process.env.STUDIO_ROOT||'.');
const load=p=>import(pathToFileURL(path.join(root,'arcade',p)));
const {games}=await load('games.js');
const {selectGames,guestChange,onPhone,publicGame,compatible,duration,pickNext}=await load('core.js');
const rows=Object.fromEntries(games.map(g=>[g.id,{favorite:true,rating:4,liked:true,plays:1,seconds:12}]));
test('Every game has a distinct route, device setting and accounting key',()=>{
 assert.equal(games.length,53);assert.equal(new Set(games.map(g=>g.id)).size,53);
 assert.equal(new Set(games.map(g=>g.src)).size,53);
 for(const g of games){assert.match(g.id,/^[a-z0-9-]{1,48}$/);assert.ok(g.desktop||g.mobile);assert.ok(g.src.startsWith('https://'));}
});
test('Compatibility stays mandatory in every view and sort',()=>{
 for(const mobile of [true,false]) for(const view of ['','favorites','recent','rated','liked'])for(const order of ['','rating','az','recent','likes','time']){
  const found=selectGames(games,mobile,{view,order},rows);
  assert.equal(found.length,mobile?32:53);assert.ok(found.every(g=>compatible(g,mobile)));
  assert.equal(selectGames(games,mobile,{view,order,category:'Online'},rows).length,mobile?4:5);
 }
 assert.equal(selectGames(games,false,{touch:true}).length,32);
 assert.equal(selectGames(games,true,{search:'avalanca'}).length,0);
 assert.equal(selectGames(games,false,{search:'Xero retro'}).length,1);
 assert.equal(selectGames(games,true,{search:'rocket'}).length,1);
});
test('Phone, tablet, desktop and touch detection',()=>{
 for(const nav of [{platform:'MacIntel',maxTouchPoints:5},{userAgent:'Android'},{userAgent:'iPhone'},{userAgentData:{mobile:true}}])assert.equal(onPhone(nav,false),true);
 assert.equal(onPhone({platform:'Win32',maxTouchPoints:10},false),false);
 assert.equal(onPhone({},true),true);
});
test('Unapproved inputs fail closed and mobile-only projects never appear on desktops',()=>{
 const entry={slug:'creator-01234567-abcd-abcd-abcd-123456789abc',title:'Game',play_url:'https://example.com/',creator_credit:'Studio',mobile:true,desktop:false};
 const g=publicGame(entry);
 assert.equal(selectGames([g],false,{}).length,0);assert.equal(selectGames([g],true,{}).length,1);
 for(const play_url of ['http://example.com','javascript:alert(0)','https://a:b@example.com/'])assert.equal(publicGame({...entry,play_url}),undefined);
 assert.equal(publicGame({...entry,slug:'test'}),undefined);
 assert.equal(publicGame({...entry,mobile:false}),undefined);
 assert.equal(publicGame({...entry,desktop:'true',mobile:'true'}),undefined);
 assert.equal(publicGame({...entry,desktop:undefined}).desktop,false);
 assert.equal(selectGames([g],false,{touch:true}).length,0);
});
test('Search handles game aliases, genres and devices together',()=>{
 const ids=(search,mobile=false)=>selectGames(games,mobile,{search}).map(g=>g.id);
 assert.deepEqual(ids('clay karts racing'),['klay-karts']);
 assert.deepEqual(ids('racing',true),[]);
 assert.deepEqual(ids('pinball',true),['flipper-riot']);
 assert.ok(ids('arena').includes('ar3na-all-stars'));
 assert.ok(ids('ar3na gameboy').includes('arena-circuit-gb'));
 assert.equal(ids('web sockets',true).length,4);
 assert.deepEqual(ids('solitaire',true),['sixfold-klondike']);
});
test('Quick play draws from the compatible filtered list and avoids immediate repeats',()=>{
 const played={...rows};
 delete played.xero;delete played.avalanca;
 const eligible=selectGames(games,true,{category:'Online',fresh:true},played);
 assert.deepEqual(eligible.map(g=>g.id),['xero']);
 assert.equal(pickNext(selectGames(games,false,{touch:true}),played).id,'xero');
 assert.equal(pickNext([],played),undefined);
 assert.equal(pickNext([games[1]],rows),games[1]);
 const items=games.slice(0,3);
 items.forEach((g,i)=>played[g.id]={plays:1,last_played:'2026-12-0'+(i+1)});
 assert.equal(pickNext(items,played,()=>0.98),items[1]);
 assert.equal(pickNext(items,played,()=>0),items[0]);
});
test('Guest state persists independently, timestamps are monotonic, ratings can be withdrawn',()=>{
 let r=guestChange({},'play',0,'a');
 for(const [k,v] of [['play',0],['time',11],['time',9],['time',11],['liked',1],['favorite',1],['rating',4],['rating',7]])r=guestChange(r,k,v,'a');
 assert.equal(r.plays,1);assert.equal(r.seconds,11);assert.equal(r.rating,4);
 assert.ok(r.favorite&&r.liked);assert.equal(guestChange(r,'rating',0).rating,0);
 assert.equal(duration(3685),'1h 1m');
});
test('Reward flow requires opt in and a grant from the active slot',()=>{
 const source=fs.readFileSync(path.join(root,'ads/oracle-reward.js'),'utf8');
 const btn=()=>({hidden:true,addEventListener(n,f){this[n]=f;}});
 const buttons={'[data-load-reward]':btn(),'[data-watch-reward]':btn(),'[data-cancel-reward]':btn(),'[role="status"]':{}};
 const offer={dataset:{gameId:'ar3na'},querySelector:s=>buttons[s],hidden:true};
 const classes=new Set();classes.contains=classes.has;
 const doc={querySelector:()=>offer,body:{classList:classes},documentElement:{dataset:{}},addEventListener(k,f){this[k]=f;}};
 const handlers={},slot={addService(){},setConfig(c){assert.equal(c.targeting.arcade_game,'ar3na')}};
 let n=0;
 const tag={cmd:[],defineOutOfPageSlot(){n++;return slot},enums:{OutOfPageFormat:{REWARDED:4}},pubads:()=>({addEventListener(k,f){handlers[k]=f},removeEventListener(k){delete handlers[k]}}),display(){},destroySlots(){}};
 vm.runInNewContext(source,{document:doc,window:{googletag:tag},setTimeout(){},clearTimeout(){}});
 const [load,watch,cancel]=Object.values(buttons);
 load.click();assert.equal(tag.cmd.length,0);assert.equal(offer.hidden,true);
 doc.documentElement.dataset.studioAds='allowed';doc['studio-ads-allowed']();
 load.click();cancel.click();load.click();tag.cmd.splice(0).forEach(fn=>fn());
 assert.equal(n,1);handlers.slotRenderEnded({slot,isEmpty:true});assert.equal(classes.size,0);
 load.click();tag.cmd.pop()();
 handlers.rewardedSlotReady({slot,makeRewardedVisible:()=>true});
 handlers.rewardedSlotGranted({slot});assert.equal(classes.size,0);
 watch.onclick();handlers.rewardedSlotGranted({slot:{}});assert.equal(classes.size,0);
 handlers.rewardedSlotGranted({slot});assert.ok(classes.has('aurora-frame'));
 handlers.rewardedSlotClosed({slot});assert.equal(load.disabled,true);
 doc['studio-ads-stopped']();assert.equal(offer.hidden,true);
});
const display=fs.readFileSync(path.join(root,'ads/studio-display.js'),'utf8');
async function checkDisplay({unit,id,host='www.drunkyetistudio.com',showAds=true,visible=true,width=390,embedded=false,empty=true,blocked=false,changed=false,inspect=false}){
 const promo={hidden:true};
 const ad={dataset:{studioAd:unit,gameId:id},parentElement:{getClientRects(){return visible?[{}]:[]}},querySelector(){return {id:'slot'}},style:{removeProperty(){}},hidden:true};
 let requested=false,slotPath='',target=null,listener=null,rendered=null;
 const slot={addService(){return this},setConfig(config){target=config.targeting.arcade_game}};
 const tag={cmd:[],setConfig(){},pubads(){return {setPrivacySettings(){},addEventListener(name,f){rendered=f}}},defineSlot(name){slotPath=name;return slot},enableServices(){},display(){requested=true}};
 const doc={querySelector(q){return q==='[data-studio-promo]'?promo:ad},querySelectorAll(){return []},documentElement:{clientWidth:width,dataset:{}},createElement(){return {contentWindow:{},remove(){}}},dispatchEvent(){},
  body:{appendChild(frame){listener({source:{},origin:'https://example.com',data:{type:'drunk-yeti:ad-entitlement',showAds:true}});listener({source:frame.contentWindow,origin:'https://www.drunkyetistudio.com',data:{type:'drunk-yeti:ad-entitlement',showAds}})}},head:{appendChild(script){if(blocked)script.onerror()}}};
 const win={top:embedded?{}:undefined,googletag:tag,addEventListener(n,f){if(n==='message')listener=f;else this[n]=f},removeEventListener(){}};
 vm.runInNewContext(display,{document:doc,window:win,setTimeout(){},clearTimeout(){},Event,location:{hostname:host,pathname:'/arcade/'}});
 await new Promise(r=>setImmediate(r));
 for(const cb of tag.cmd)cb();
 if(rendered)rendered({slot,isEmpty:empty});
 if(changed){
   win.storage({key:'sb-studio-auth-token'});
   rendered?.({slot,isEmpty:empty});
 }
 if(inspect)return {promo:!promo.hidden,ad:!ad.hidden,allowed:doc.documentElement.dataset.studioAds==='allowed'};
 return {target,slotPath,requested,collapsed:ad.hidden};
}
test('Membership offer only follows a confirmed empty display request, and stale callbacks stay hidden',async()=>{
 const run=opts=>checkDisplay({unit:'arcade_play',id:'xero',inspect:true,...opts});
 assert.deepEqual(await run({}),{promo:true,ad:false,allowed:true});
 assert.deepEqual(await run({empty:false}),{promo:false,ad:true,allowed:true});
 for(const opts of [{showAds:false},{blocked:true},{embedded:true},{changed:true},{changed:true,empty:false}])
   assert.deepEqual(await run(opts),{promo:false,ad:false,allowed:false});
});
test('Frostpass links open only the membership pane on the account page',()=>{
 let clicks=0;
 const win={addEventListener(name,fn){this[name]=fn}};
 const location={hash:'#other'};
 const document={querySelector(s){assert.equal(s,'nav [data-tab="frostpass"]');return {click(){clicks++}}}};
 const source=fs.readFileSync(path.join(root,'account/arcade-links.js'),'utf8');
 vm.runInNewContext(source,{window:win,location,document});
 assert.equal(clicks,0);location.hash='#frostpass';win.hashchange();assert.equal(clicks,1);
});
test('Ad entitlement, invisible containers, narrow devices and no-fill',async()=>{
 for(const options of [{showAds:false},{visible:false},{width:299}])assert.equal((await checkDisplay({unit:'arcade_play',id:'ar3na',...options})).requested,false);
 for(const id of ['studio_content','arcade_catalog'])assert.equal((await checkDisplay({unit:id})).slotPath,'/23415879812/'+id);
 for(const game of games){
  const result=await checkDisplay({unit:'arcade_play',id:game.id,width:320});
  assert.deepEqual(result,{target:game.id,requested:true,slotPath:'/23415879812/arcade_play',collapsed:true});
 }
});
test('All five WebSocket lobbies map to the same reporting keys as their arcade players',async()=>{
 for(const game of games.filter(g=>g.edition==='Online')){
  const host=new URL(game.src).hostname;
  const result=await checkDisplay({host,unit:'websocket_lobby'});
  assert.equal(result.target,game.id);
  assert.equal(result.slotPath,'/23415879812/websocket_lobby');
  assert.equal((await checkDisplay({host,unit:'websocket_lobby',showAds:false})).requested,false);
 }
});
test('AR3NA uses its standalone lobby and arcade links stay on the correct studio host',()=>{
 const hosted=games.filter(g=>g.lobby);
 assert.equal(hosted.length,1);assert.equal(hosted[0].id,'ar3na');
 assert.equal(new URL(hosted[0].lobby).origin,new URL(hosted[0].src).origin);
 for(const game of games)assert.ok(game.cover && (game.cover.startsWith('/')||game.cover.startsWith('https://')));
});
