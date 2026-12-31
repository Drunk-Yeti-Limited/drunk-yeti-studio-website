import {spotlight} from './spotlight.js?v=10';
import {games} from './games.js?v=10';
import {selectGames,onPhone,compatible,duration,pickNext,localMultiplayer} from './core.js?v=10';
import {icon} from './icons.js';
import {state,initialize,community,loadVotes,change} from './store.js?v=10';
const $=sel=>document.querySelector(sel);
const esc=s=>String(s??'').replace(/[&<>"']/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
const params=new URLSearchParams(location.search);
const media=matchMedia('(hover:none) and (pointer:coarse)');
const preview=window.self!==window.top && document.referrer.startsWith(location.origin+'/arcade/creators/preview/');
const mobile=onPhone(navigator,media.matches) || (preview && params.get('preview')==='touch');
if(preview){
  $('#user').hidden=true;
  document.documentElement.classList.add('preview');
}
const key=params.get('game');
const views={favorites:'Favorites',recent:'Recently played',liked:'Liked',rated:'Rated',stats:'Stats'};
const view=Object.hasOwn(views,params.get('view'))?params.get('view'):'';
const section=key?'':view==='stats'?'stats':view?'library':'discover';
const categories=['All','Online','Retro','Action','Adventure','Sports','Strategy','Puzzle','Cards'];
const hashCategory={'#online-arenas':'Online','#retro-games':'Retro'}[location.hash];
const filters={view,category:params.get('category')||hashCategory||'All',search:params.get('q')||'',touch:!mobile&&params.get('touch')==='1',
  fresh:!view && params.get('fresh')==='1',order:params.get('sort')||(view==='recent'?'recent':'')};
const list=games.slice();
const choice=(el,name)=>[...el.options].some(option=>option.value===name)?name:'';
filters.order=choice($('#order'),filters.order);
filters.edition=choice($('#edition'),params.get('edition'));
filters.local=params.get('local')==='1';
const narrowed=()=>filters.fresh||filters.local||!!filters.search||!!filters.edition||filters.category!=='All';
let refreshSpotlight=()=>{};
let matches=[],current,toastTimer,communityFailed=false;
const search=$('#search');
const renderIcons=()=>document.querySelectorAll('i[data-icon]').forEach(i=>i.innerHTML=icon(i.dataset.icon));
const playLink=g=>'/arcade/?game='+encodeURIComponent(g.id)+(filters.touch?'&touch=1':'');
const deviceName=g=>g.mobile&&g.desktop?'Desktop + mobile':g.mobile?'Mobile':'Desktop';
const mine=g=>state.mine[g.id]||{};
const votes=g=>state.votes[g.id]||{};
const isGuest=()=>!state.member;
const deviceList=()=>selectGames(list,mobile,{touch:filters.touch});
const viewLink=v=>'/arcade/?view='+v+(filters.touch?'&touch=1':'');
const profile=preview?Promise.resolve():initialize();
const buttons=()=>document.querySelectorAll('[data-action]');
function toast(msg){
  const node=$('#toast');node.textContent=msg;node.hidden=false;
  clearTimeout(toastTimer);toastTimer=setTimeout(()=>node.hidden=true,3300);
}
function status(msg){$('#notice').textContent=msg;}
function userInfo(){
  $('#user span').textContent=isGuest()?'Guest':'Account';
  $('#user').classList.toggle('member',state.member);
  $('#user').setAttribute('aria-label',isGuest()?'Guest profile':'My account');
  $('#account h2').textContent=isGuest()?'Guest profile':'My arcade';
  $('#account p').textContent=state.member?'Your favorites, likes, ratings and play history sync to your Drunk Yeti account. Only overall likes and ratings are public.':
    state.persistent?'Your favorites, ratings, likes and play time stay in this browser. Sign in for account sync and public voting. Guest activity stays separate.':'Storage is unavailable. Guest activity lasts only on this page.';
  $('#account a').textContent=isGuest()?'Sign in or join':'Manage account';
  $('#mode').hidden=!state.signed || state.paused;
  $('#mode').textContent=state.guestMode?'Use studio account':'Play as guest';
  if(state.paused)status('Account sync is paused. You can still play as a guest.');
  else if(state.unavailable)status('Account sync is unavailable. You’re playing as a guest. Reload to reconnect.');
  else if(!state.persistent)status('Browser storage is unavailable. This visit won’t be saved.');
}
function syncButtons(){
  for(const b of buttons()){
    const row=state.mine[b.dataset.id]||{};
    const selected=!!row[b.dataset.action];
    b.setAttribute('aria-pressed',String(selected));
    if(b.dataset.action==='favorite'){
      const title=list.find(g=>g.id===b.dataset.id)?.title||'game';
      b.title=selected?'Remove from favorites':'Add to favorites';
      b.setAttribute('aria-label',b.title+' · '+title);
    }
  }
}
function card(g,stats=false){
  const data=mine(g),v=votes(g);
  const history=g.lobby?(data.plays||0)+(data.plays===1?' launch':' launches'):(data.plays||0)+(data.plays===1?' play · ':' plays · ')+duration(data.seconds);
  const details=view==='rated'||(filters.order==='personal' && data.rating)?'Your rating · '+data.rating+' / 5':stats||view==='recent'||['time','plays'].includes(filters.order) ? history :
    g.credit?'By '+g.credit:g.genre+(g.edition==='HTML5'?'':' · '+g.edition)+(localMultiplayer(g)?' · Local':'');
  const score=v.count?Number(v.average).toFixed(1):'';
  return `<article class="tile"><a href="${playLink(g)}" title="${esc(g.title)} · ${deviceName(g)}">
    <div class="cover"><span aria-hidden="true">${esc(g.title)}</span>
    ${g.cover?`<img loading="lazy" decoding="async" width="315" height="250" alt="" src="${esc(g.cover)}">`:''}
    <span class="launch" aria-hidden="true">${icon('play')}</span>
    <div class="hardware" role="img" aria-label="${deviceName(g)}">${g.desktop?icon('monitor'):''}${g.mobile?icon('phone'):''}</div></div>
    <h3 class="card-title">${esc(g.title)}</h3><div class="meta"><span>${esc(details)}</span>
    ${score?`<span class="score" aria-label="${score} out of 5">${icon('star')} ${score}</span>`:''}</div>
    <div class="summary">${esc(g.about||g.mode||deviceName(g))}</div></a>
    <button class="save" data-id="${g.id}" data-action="favorite" aria-label="Favorite ${esc(g.title)}">${icon('heart')}</button></article>`;
}
document.addEventListener('error',e=>{if(e.target.matches?.('.cover img'))e.target.remove();},true);
function gameGrid(node,items,stats=false){
  const fingerprint=[filters.touch,filters.order,...items.map(g=>[g.id,votes(g).count,votes(g).average,stats||view==='recent'?mine(g).seconds:null,mine(g).plays,mine(g).rating])].join(';');
  if(node.dataset.signature===fingerprint)return;
  node.dataset.signature=fingerprint;
  node.innerHTML=items.map(g=>card(g,stats)).join('');
}
function drawShelf(){
  const shelf=$('#shelf');
  const played=selectGames(list,mobile,{view:'recent',order:'recent',touch:filters.touch},state.mine);
  shelf.hidden=false;
  if(view==='stats'){
    const total=prop=>deviceList().reduce((sum,g)=>sum+Number(mine(g)[prop]||0),0);
    const ranked=played.sort((a,b)=>(mine(b).seconds||0)-(mine(a).seconds||0));
    shelf.innerHTML=`<h1>My stats</h1><p class="sub">${filters.touch?'Desktop games with touch controls':'For games on this device'} · ${isGuest()?'Guest history in this browser':'Synced to your account'}</p>
      <div class="totals">${[[played.length,'Games played'],[total('plays'),'Sessions'],[duration(total('seconds')),'Active time'],[total('favorite'),'Favorites']].map(([n,l])=>'<p><strong>'+n+'</strong>'+l+'</p>').join('')}</div>
      <p class="sub">Time counts while an embedded game has focus in a visible tab. External lobbies count launches only.</p>
      ${ranked.length?'<h2>Most played</h2><div class="grid" id="played"></div>':'<a class="primary" href="/arcade/">Play your first game</a>'}`;
    if(ranked.length)gameGrid($('#played'),ranked,true);
  } else if(view){
    shelf.innerHTML='<h1>My library</h1><div class="categories">'+Object.entries(views).filter(([v])=>v!=='stats').map(([v,label])=>`<button data-view="${v}" aria-pressed="${view===v}">${label}</button>`).join('')+'</div>';
  } else if(played.length && !narrowed()){
    shelf.innerHTML='<div class="section-head"><h2>Play again</h2><a class="push" href="'+viewLink("recent")+'">All recent →</a></div><div class="grid" id="played"></div>';
    gameGrid($('#played'),played.slice(0,mobile?2:5));
  } else shelf.hidden=true;
}
function updateURL() {
  if(preview)return;
  const query=new URLSearchParams(location.search);
  for(const [k,v] of Object.entries({q:filters.search,edition:filters.edition,local:filters.local?'1':'',fresh:filters.fresh?'1':'',category:filters.category==='All'?'':filters.category,sort:filters.order,touch:filters.touch?'1':''}))v?query.set(k,v):query.delete(k);
  const href='/arcade/'+(query.size?'?'+query:'');
  history.replaceState(null,'',href);
  try{sessionStorage.setItem('dy.arcade.back',href);}catch{}
}
function navLinks(){
  for(const item of document.querySelectorAll('nav [data-section]')){
    const s=item.dataset.section;
    item.href=s==='discover'?'/arcade/'+(filters.touch?'?touch=1':''):viewLink(s==='library'?'favorites':'stats');
  }
  refreshSpotlight();
}
function draw(){
  navLinks();
  if(key){refreshPlayer();return;}
  drawShelf();
  if(view==='stats'){syncButtons();return;}
  $('#catalog').hidden=false;
  if(!categories.includes(filters.category) && filters.category!=='Community')filters.category='All';
  $('#hero').hidden=!!view||!!filters.search;
  $('#creators-link').hidden=!!view||preview;
  $('#couch').setAttribute('aria-pressed',String(filters.local));
  $('#reset-all').hidden=!narrowed()&&!filters.touch&&!filters.order;
  $('#edition').value=filters.edition;
  matches=selectGames(list,mobile,filters,state.mine,state.votes);
  $('#heading').textContent=filters.search?'Search results':views[view]|| (filters.category==='All'?'Explore games':filters.category==='Online'?'Online arenas':filters.category+' games');
  $('#number').textContent=matches.length+(matches.length===1?' game':' games');
  $('#number').setAttribute('aria-label',matches.length+' compatible games');
  $('#shuffle').disabled=!matches.length;
  $('#fresh').hidden=!!view;
  $('#fresh').setAttribute('aria-pressed',String(filters.fresh));
  const tabs=$('#categories');
  if(tabs.childElementCount!==categories.length) tabs.innerHTML=categories.map(label=>`<button data-category="${label}">${({All:icon('grid'),Online:icon('online'),Retro:icon('pad')})[label]||''}${label==='All'?'All games':label}</button>`).join('');
  for(const b of tabs.children)b.setAttribute('aria-pressed',String(b.dataset.category===filters.category));
  gameGrid($('#grid'),matches);
  $('#empty').hidden=matches.length!==0;
  // Do not monetize a no-results screen or refresh inventory on every keystroke.
  $('#commerce').hidden=!matches.length;
  if(!matches.length)window.dispatchEvent(new Event('studio-ads-revoke'));
  const narrowing=narrowed()||filters.touch;
  $('#reset-search').hidden=!narrowing;
  $('#empty h3').textContent=narrowing?'No matching games':'No games here yet';
  $('#empty p').textContent=narrowing?'Try a different title, genre or collection.':({favorites:'Tap the heart on a game to save it here.',recent:'Choose a game and start playing to see it here.',liked:'Like a game from its player page.',rated:'Give a game a star rating from its player page.'})[view]||'Try a different filter.';
  syncButtons();
}
function configureFilters(){
  search.value=filters.search;
  $('#order').value=filters.order;
  if(mobile){
    $('.device').innerHTML=icon('phone')+' Mobile games';
  }else{
    $('#device').value=filters.touch?'both':'';
    $('#device').onchange=e=>{filters.touch=!!e.target.value;updateURL();draw();};
  }
  $('#order').onchange=e=>{filters.order=e.target.value;updateURL();draw();};
  $('#categories').onclick=e=>{
    const b=e.target.closest('button');
    if(b){filters.category=b.dataset.category;updateURL();draw();}
  };
  $('#fresh').onclick=()=>{filters.fresh=!filters.fresh;updateURL();draw();};
  $('#layout').onclick=()=>{
    const compact=$('#grid').classList.toggle('compact');
    $('#layout').setAttribute('aria-pressed',String(compact));
    $('#layout').title=$('#layout').textContent=compact?'Grid view':'List view';
    if(!preview)try{localStorage.setItem('dy.arcade.compact',compact?'1':'0');}catch{}
  };
  if(!preview)try{if(localStorage.getItem('dy.arcade.compact')==='1')$('#layout').click();}catch{}
  $('#couch').onclick=()=>{filters.local=!filters.local;updateURL();draw();};
  $('#edition').onchange=e=>{filters.edition=e.target.value;updateURL();draw();};
  $('#reset-all').onclick=$('#reset-search').onclick=()=>{
    search.value=filters.search='';
    filters.fresh=filters.touch=filters.local=false;
    filters.edition='';
    filters.order=$('#order').value=view==='recent'?'recent':'';
    if(!mobile)$('#device').value='';
    filters.category='All';
    updateURL();draw();search.focus();
  };
  $('#shuffle').onclick=async()=>{
    await profile;
    const game=pickNext(selectGames(list,mobile,filters,state.mine,state.votes),state.mine);
    if(game)location.assign(playLink(game));
  };
  if(view!=='stats'){
    $('#find').onsubmit=e=>{e.preventDefault();$('#catalog').scrollIntoView();};
    search.oninput=()=>{filters.search=search.value.trim();updateURL();draw();};
  }
  updateURL();
}
function backLink(){
  let href='/arcade/';
  try{const stored=sessionStorage.getItem('dy.arcade.back');if(/^\/arcade\/(\?|$)/.test(stored))href=stored;}catch{}
  return `<a href="${esc(href)}" class="back">${icon('back')} Back to games</a>`;
}
async function ads(g) {
  if(window.top!==window.self || view || (key&&!g))return;
  await profile;
  if(state.paused || state.unavailable || !state.persistent || (!g && !matches.length))return;
  const slot=g?'arcade_play':'arcade_catalog';
  const reward=g && !g.community;
  // Keep the original catalog ID for links and account data. Ad Manager uses a compact UUID.
  const reportingID=g?.community?'creator-'+g.id.slice('creator-'.length).replaceAll('-',''):g?.id;
  $('#commerce').innerHTML=(reward?`<section class="reward" data-oracle-reward data-game-id="${g.id}" hidden>
    <strong>Aurora frame</strong><p>Watch an optional ad to unlock a glowing game frame for this visit.</p>
    <button data-load-reward>Check availability</button><button data-watch-reward hidden>Watch ad</button>
    <button data-cancel-reward hidden>Cancel</button><p role="status"></p></section>`:'')+
    `<aside class="studio-ad" data-studio-ad="${slot}" ${g?'data-game-id="'+reportingID+'"':''} aria-label="Advertisement" hidden>
    <span class="studio-ad-label">Advertisement</span><div id="studio-ad-${slot}" class="studio-ad-slot"></div></aside>
    <aside class="membership" hidden data-studio-promo>
      <img src="/assets/account-logo.webp" alt="" width="64" height="55">
      <div><small>Studio membership</small><h2>Yeti Frostpass</h2><p>Explore included games and ad-free play on supported pages.</p></div>
      <a class="ghost" href="/account/#frostpass" target="_blank" rel="noopener">View benefits ↗</a>
    </aside>`;
  for(const src of ['studio-display.js',...(reward?['oracle-reward.js']:[])]){
    const script=document.createElement('script');script.src='/ads/'+src+'?v=arcade-4';document.head.append(script);
  }
}
function playerStats(){
  if(!current)return;
  const g=current,row=mine(g),plays=Number(row.plays||0);
  const summary=$('#play-history');
  summary.hidden=!plays;
  if(!plays)return;
  const label=g.lobby?(plays===1?'launch':'launches'):(plays===1?'session':'sessions');
  const date=new Date(row.last_played);
  const last=Number.isFinite(date.getTime())?' · Last '+(g.lobby?'launch':'played')+' '+date.toLocaleDateString(undefined,{month:'short',day:'numeric'}):'';
  summary.textContent=plays+' '+label+(g.lobby?'':' · '+duration(row.seconds)+' active')+last;
}
function refreshPlayer(){
  if(!current){syncButtons();return;}
  syncButtons();
  const g=current,v=votes(g),row=mine(g);
  playerStats();
  $('#like-count').textContent=v.likes?'Like · '+v.likes:'Like';
  for(const b of document.querySelectorAll('[data-star]')){
    b.classList.toggle('filled',Number(b.dataset.star)<=row.rating);
    b.setAttribute('aria-pressed',String(Number(b.dataset.star)===row.rating));
  }
  $('#rating-note').textContent=(v.count?Number(v.average).toFixed(1)+' / 5 · '+v.count+' rating'+(v.count===1?'':'s'):'No public ratings yet')+
    (row.rating?' · Yours '+row.rating+'/5':'')+(isGuest()?' · Guest votes stay on this device':'');
  $('#unrate').hidden=!row.rating;
}
function track(g,frame) {
  const run=crypto.randomUUID();
  let last=performance.now(),elapsed=0,started=false,sent=0;
  const active=()=>document.visibilityState==='visible' && document.hasFocus() && document.activeElement===frame;
  function tick(flush=false){
    const now=performance.now(),dt=now-last;last=now;
    if(active()){
      if(!started){
        if(flush)return;
        started=true;
        change('play',g.id,0,run).then(playerStats).catch(()=>{started=false;status('Your play history couldn’t sync. You can keep playing.');});
      }else if(dt<3000)elapsed+=dt;
    }
    const seconds=Math.floor(elapsed/1000);
    if(started&&seconds>sent&&(flush||seconds-sent>=(isGuest()?3:15))){
      sent=seconds;change('time',g.id,seconds,run).then(playerStats).catch(()=>{sent=0;});
    }
  }
  setInterval(()=>tick(),1000);
  for(const event of ['focus','blur','pagehide'])window.addEventListener(event,()=>tick(true));
  document.addEventListener('visibilitychange',()=>tick(true));
  frame.addEventListener('focus',()=>{last=performance.now();});
}
function shareGame(g){
  $('#share').onclick=async()=>{
    try{await navigator.clipboard.writeText(location.origin+'/arcade/?game='+encodeURIComponent(g.id));toast('Play link copied');}
    catch{window.prompt('Copy this play link',location.origin+'/arcade/?game='+encodeURIComponent(g.id));}
  };
}
function setupStage(g) {
  shareGame(g);
  if(g.lobby){
    const stage=$('#stage');
    stage.className='lobby';
    stage.innerHTML=`<img src="${esc(g.cover)}" alt=""><div><div class="eyebrow">Online multiplayer</div>
      <h2>The Concourse</h2><p>Choose a character and join as a guest. The arena opens in its own tab.</p>
      <a class="primary" target="_blank" rel="noopener noreferrer" href="${esc(g.lobby)}">${icon('play')} Launch AR3NA ↗</a></div>`;
    stage.querySelector('a').addEventListener('click',()=>profile.then(()=>change('play',g.id,0,crypto.randomUUID())).then(playerStats).catch(()=>toast('Launch history could not sync.')));
    return;
  }
  const frame=$('#stage iframe'), stage=$('#stage'),full=$('#full'),fit=$('#fit');
  const expanded=()=>document.fullscreenElement===stage || stage.classList.contains('expanded');
  function paint(){
    const yes=expanded();
    full.innerHTML=icon(yes?'fit':'full')+(yes?'Exit fullscreen':'Fullscreen');
    full.setAttribute('aria-pressed',String(yes));
    fit.hidden=yes;
  }
  async function toggle(native){
    if(document.fullscreenElement){
      try{await document.exitFullscreen();}catch{toast('Use your device controls to exit fullscreen.');}
    }
    else if(stage.classList.contains('expanded'))stage.classList.remove('expanded');
    else {
      if(native && document.fullscreenEnabled && stage.requestFullscreen){
        try{await stage.requestFullscreen();}catch{stage.classList.add('expanded');}
      }else stage.classList.add('expanded');
      frame.focus();
    }
    paint();
  }
  fit.onclick=()=>toggle(false);full.onclick=()=>toggle(true);
  const dialog=$('#reload-confirm');
  $('#reload-game').onclick=()=>{dialog.returnValue='';dialog.showModal();};
  dialog.onclose=()=>{
    if(dialog.returnValue!=='reload')return;
    // Keep the same player, session timer and ad slots while restarting the build.
    frame.src=g.src;
    stage.scrollIntoView({block:'center'});
    toast('Reloading '+g.title+'…');
  };
  document.addEventListener('fullscreenchange',paint);
  document.addEventListener('keydown',e=>{if(e.key==='Escape' && stage.classList.contains('expanded'))toggle(false);});
  // Only adapt our own cartridge pages. Keep third-party frames isolated.
  if(g.controls && g.src.startsWith('https://www.drunkyetistudio.com/roms/retro/full/')){
    frame.addEventListener('load',()=>{
      const doc=frame.contentDocument;
      if(!doc?.querySelector('.cart .desk')||doc.getElementById('cartridge-mode'))return;
      const link=doc.createElement('link');
      link.id='cartridge-mode';link.rel='stylesheet';link.href='/arcade/cartridge.css?v=10';
      doc.head.append(link);
      doc.addEventListener('keydown',e=>{
        if(e.key==='Escape' && stage.classList.contains('expanded'))toggle(false);
      });
    });
  }
  paint();frame.src=g.src;
  profile.then(()=>track(g,frame));
}
async function checkLobby(g){
  const notice=$('#connection');
  const retry=$('#retry-connection');
  retry.disabled=true;
  try {
    // Probe only the selected studio host. An opaque response proves connectivity,
    // not a working game session. Leave the real player and any match untouched.
    await fetch(g.lobby||g.src,{method:'HEAD',mode:'no-cors',credentials:'omit',
      referrerPolicy:'no-referrer',cache:'no-store',signal:AbortSignal.timeout(8500)});
  } catch {
    notice.hidden=false;
    retry.disabled=false;
    return;
  }
  notice.hidden=true;
  if(!g.lobby)void ads(g);
}
function showPlayer(g){
  const player=$('#player');player.hidden=false;
  if(!g||!compatible(g,mobile)||filters.touch&&!compatible(g,true)){
    player.innerHTML=backLink()+'<div class="note"><h1>'+(g?(filters.touch?'Outside your device filter':mobile?'Desktop controls required':'Mobile controls required'):communityFailed?'Couldn’t load this game':'Game unavailable')+'</h1><p>Choose a game that works on your device.</p><a class="primary" href="/arcade/">Browse games</a></div><div class="grid" style="margin-top:24px" id="related"></div>';
    gameGrid($('#related'),deviceList().slice(0,4));syncButtons();return;
  }
  current=g;
  document.title=g.title+' · Drunk Yeti Arcade';
  player.innerHTML=backLink()+`
    <div class="row"><div><h1>${esc(g.title)}</h1><small>${esc(g.edition)} · ${deviceName(g)}${g.credit?' · By '+esc(g.credit):''}</small></div>
    <div class="tools push"><button data-action="favorite" data-id="${g.id}">${icon('heart')} Favorite</button>
    <button data-action="liked" data-id="${g.id}">${icon('like')} <span id="like-count">Like</span></button>
    <button id="share">${icon('share')} Copy link</button></div></div>
    ${g.edition==='Online'?`<section id="connection" class="connection" role="status" hidden>
      <h2>Having trouble connecting?</h2>
      <p>We couldn’t reach the ${esc(g.title)} server from this browser. Checking again won’t restart your game.</p>
      <div class="tools"><button type="button" id="retry-connection">Check again</button>
      <a class="primary" href="/arcade/?game=comet-kettle">Play Comet Kettle</a>
      <a class="text" href="/play/websocket/">Controls and connection help</a></div></section>`:''}
    <div id="stage"><iframe title="${esc(g.title)}" allowfullscreen allow="fullscreen; gamepad; autoplay"
    ${g.community?'sandbox="allow-scripts allow-pointer-lock" referrerpolicy="no-referrer"':''}></iframe>
    <div class="stagebar"><small>Click or tap the game to play</small>
    <button id="fit">${icon('fit')} Fill window</button><button id="full">Fullscreen</button></div></div>
    <section class="details"><div><p id="play-history" hidden></p><p>${esc(g.about||'Select the game to start. Check the game menu for controls.')}</p>
    ${g.controls?'<details class="keymap"><summary>Controls · '+esc(g.mode)+'</summary><dl>'+g.controls.map(([action,keys])=>'<div><dt>'+esc(action)+'</dt><dd>'+esc(keys)+'</dd></div>').join('')+'</dl></details>':''}
    <div class="game-links">${!g.lobby?'<button id="reload-game">Reload game</button>':''}
    ${!g.community&&!g.lobby?`<a class="text" href="${esc(g.src)}" target="_blank" rel="noopener noreferrer">Open directly ↗</a>`:''}
    ${g.publisher?`<a class="text" target="_blank" rel="noopener noreferrer" href="${esc(g.publisher)}">Publisher page ↗</a>`:''}
    ${g.id==='a-rockets-intensity'?'<a class="text" href="https://arcade.drunkyetistudio.com/play/a-rockets-intensity/">Original account edition ↗</a>':''}</div></div>
    <div><strong>Rate this game</strong><div class="rating" role="group" aria-label="Rate this game">
    ${[1,2,3,4,5].map(n=>`<button aria-label="${n} out of 5" data-star="${n}">${icon('star')}</button>`).join('')}
    <button id="unrate" data-star="0" hidden>Clear</button></div><p id="rating-note"></p></div></section>
    <h2>More to play</h2><div id="related" class="grid" style="margin-top:18px"></div>`;
  const relevance=i=>Number(i.genre===g.genre)+2*Number(i.edition===g.edition&&g.edition==='Online');
  gameGrid($('#related'),deviceList().filter(i=>i.id!==g.id).sort((a,b)=>relevance(b)-relevance(a)).slice(0,mobile?4:5));
  setupStage(g);refreshPlayer();
  // The standalone lobby runs the existing Frostpass check before its own ad request.
  if(g.edition==='Online'){
    $('#retry-connection').onclick=()=>checkLobby(g);
    void checkLobby(g);
  }else if(!g.lobby)ads(g);
}
async function mutate(action,id,value){
  await profile;
  try{
    await change(action,id,value);
    if(state.member && ['liked','rating','clear'].includes(action))await loadVotes().catch(()=>status('Community scores could not refresh.'));
    const focus=document.activeElement;
    draw();syncButtons();
    if(focus && !focus.isConnected)($('#shelf [aria-pressed=true]')||$('#search')).focus({preventScroll:true});
    toast(action==='clear'?'Arcade data cleared':action==='favorite'?(value?'Added to favorites':'Removed from favorites'):
      isGuest()?'Saved on this device':'Vote updated');
    if(!state.persistent)userInfo();
  }catch{toast('Change could not be saved. Try again.');}
}
if(preview)document.addEventListener('click',event=>{
  if(event.target.closest('a, [data-action], #shuffle')){
    event.preventDefault(); event.stopImmediatePropagation();toast('Open the arcade to play and save games.');
  }
},true);
document.addEventListener('click',async event=>{
  const b=event.target.closest('button');
  if(!b)return;
  if(b.dataset.view){location.assign(viewLink(b.dataset.view));return;}
  if(b.dataset.action){
    await profile;const {action,id}=b.dataset;
    await mutate(action,id,state.mine[id]?.[action]?0:1);
  }else if(b.dataset.star && current)await mutate('rating',current.id,Number(b.dataset.star));
});
document.addEventListener('keydown',e=>{
  if(e.key==='/'&&!e.ctrlKey&&!e.metaKey&&!e.altKey&&!e.target.matches('input,textarea,select')&&!$('dialog[open]')){
    e.preventDefault();search.focus();
  }
});
$('#mode').onclick=()=>{
  try{sessionStorage.setItem('dy.arcade.mode',state.guestMode?'account':'guest');location.reload();}
  catch{toast('This browser does not allow session storage.');}
};
$('#user').onclick=()=>$('#account').showModal();
$('#clear').onclick=()=>{$('#account').close();$('#confirm').showModal();};
$('#confirm').onclose=()=>{if($('#confirm').returnValue==='clear')mutate('clear');$('#confirm').returnValue='';};
document.addEventListener('libraryupdate',draw);
media.addEventListener('change',()=>{if(mobile!==onPhone(navigator,media.matches))location.reload();});
window.addEventListener('pageshow',event=>{if(event.persisted)location.reload();});
if(!key&&!view)refreshSpotlight=spotlight($('#hero'),list.filter(g=>compatible(g,mobile)),playLink,syncButtons);
renderIcons();
if(section)$('[data-section="'+section+'"]').setAttribute('aria-current','page');
async function init(){
  if(!key)configureFilters();
  if(key||view)$('#directory').hidden=true;
  if(view || preview || (key && !games.some(g=>g.id===key))){
    const meta=document.createElement('meta');meta.name='robots';meta.content='noindex,follow';document.head.append(meta);
  }
  if(key||view)$('#catalog-schema')?.remove();
  if(key){
    const detail=games.find(g=>g.id===key);
    if(detail){
      const url=location.origin+playLink(detail).split('&')[0];
      document.querySelector('link[rel=canonical]').href=url;
      document.querySelector('meta[property="og:url"]').content=url;
      document.querySelector('meta[property="og:title"]').content=detail.title+' · Drunk Yeti Arcade';
      document.querySelector('meta[property="og:image"]').content=new URL(detail.cover,location.origin).href;
      const description=detail.about||'Play '+detail.title+' in your browser. '+detail.genre+' · '+detail.edition+' · '+deviceName(detail)+'.';
      for(const m of document.querySelectorAll('meta[property="og:description"],meta[name=description]'))m.content=description;
    }
  }
  if(filters.touch && (key || view==='stats')){
    const field=document.createElement('input');
    field.type='hidden';field.value='1';field.name='touch';$('#find').append(field);
  }
  if(!view&&!key){draw();$('#directory').hidden=true;}
  if(!key || key.startsWith('creator-')){
    const lookup=community(key).then(rows=>{
      list.push(...rows);
      if(rows.some(g=>compatible(g,mobile)))categories.push('Community');
    }).catch(()=>{communityFailed=true;});
    if(key)await lookup;
    else lookup.then(draw);
  }
  if(key)showPlayer(preview?undefined:list.find(g=>g.id===key));
  else ads();
  await profile;userInfo();draw();syncButtons();
  $('#directory').hidden=true;
  loadVotes().then(draw).catch(()=>{if(current)$('#rating-note').append(' Community scores are offline.');});
}
init().catch(()=>status('The arcade couldn’t load completely. Reload or open the original collection from the studio site.'));
