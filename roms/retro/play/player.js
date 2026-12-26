'use strict'
const $=id=>document.getElementById(id)
const canvas=document.querySelector('canvas'),context=canvas.getContext('2d')
let image,three=false,stick=0,lastMask=0,stats={},saveKey='',previousState=-1
function records(){
 const cleared=Object.keys(stats.wins||{}).length
 $('records').textContent=cleared+' / 8 stages cleared   ·   Best score '+(stats.high||0)
}
function journal(){
 if(!three||variant)return
 const m=cpu.mem,stage=m[9],state=m[7]
 if($('level').value!==String(stage))$('level').value=String(stage)
 if(previousState!==state&&[2,3].includes(state)&&m[10]!==1){
  stats.wins={...stats.wins,[stage]:true};stats.high=Math.max(stats.high||0,m[11])
  try{localStorage.setItem(saveKey,JSON.stringify(stats))}catch{}
  records()
 }
 previousState=state
}
const systems={sfc:'SNES',md:'Genesis',z64:'N64',exe:'PlayStation',gg:'Game Gear',gba:'GBA',sms:'Master System',gb:'Game Boy',gbc:'Game Boy Color'},query=new URLSearchParams(location.search)
let cpu,game,ext,audio,muted=false,keys=new Map(),taps=0,last=0,time=0,paused=false,status=''
const keymap={ArrowUp:2048,ArrowDown:1024,ArrowLeft:512,ArrowRight:256,KeyW:2048,KeyS:1024,KeyA:512,KeyD:256,KeyZ:32768,KeyX:16384,KeyQ:32,KeyE:16,KeyC:8192,Enter:4096,Space:4096}
const pad=[...document.querySelectorAll('[data-key]')]
const more=query.get('collection')==='arcade',soundtrack={gain:null,source:null,data:null}
let variant=0,rule=0,player2=0
const guest={KeyW:2048,KeyS:1024,KeyA:512,KeyD:256,KeyF:32768,KeyG:16384,KeyR:32,KeyT:4096}
function controller(p){
 if(!p)return 0
 let bits=0
 for(const [id,flag] of [[12,2048],[13,1024],[14,512],[15,256],[0,32768],[1,16384],[2,32],[3,8192],[4,32],[5,16],[8,8192],[9,4096]])if(p.buttons[id]?.pressed)bits|=flag
 const [x,y]=p.axes
 return bits|(x<-.4?512:x>.4?256:0)|(y<-.4?2048:y>.4?1024:0)
}
function music(){
 if(!audio||!soundtrack.data||muted)return
 if(!soundtrack.source){
  const src=audio.createBufferSource(),gain=audio.createGain()
  const raw=soundtrack.data,buffer=audio.createBuffer(1,raw.length/16*28,16000),out=buffer.getChannelData(0)
  for(let n=0,k=0;n<raw.length;n+=16){
   const scale=1/(8<<raw[n])
   for(let j=2;j<16;j++){
    const v=raw[n+j]
    out[k++]=(v<<28>>28)*scale;out[k++]=(v<<24>>28)*scale
   }
  }
  src.buffer=buffer;src.loop=true;src.connect(gain);gain.connect(audio.destination);src.start()
  soundtrack.source=src;soundtrack.gain=gain
 }
 mix()
}
function mix(){
 if(!soundtrack.gain)return
 const target=muted||document.hidden||paused||cpu?.mem[7]===5?0:+$('volume').value/100
 if(target!==soundtrack.last){soundtrack.last=target;soundtrack.gain.gain.setTargetAtTime(target,audio.currentTime,.02)}
}
document.addEventListener('visibilitychange',mix)
function updateModes(){
 const c=game.course,m=variant
 $('match').value=m
 $('rules').value=rule
 $('rules').disabled=m===0||c.rules.length<2
 $('rulesName').hidden=m===0
 $('matchHelp').textContent=m?c.how:c.keys
 $('instructions').textContent=m?c.how:c.keys
 $('feature').textContent=(m?c.rules.join(' · '):c.help)+' '+(ext==='exe'?'Cross = A, Circle = B, Square = L, Triangle changes the view.':'Use A, B, L and Z to change view.')
 $('records').hidden=m!==0
 $('competition').hidden=m<2
 $('pad2').hidden=m<2||game.slug==='schmuck-deluxe'
 $('player2text').textContent=game.slug==='schmuck-deluxe'?'Share the first controller or keyboard. Pass it before revealing a hand.':'Player 1 uses arrows, Z, X and Q. Player 2 uses WASD, F, G and R. T pauses. Two standard gamepads also work.'
 $('keyboard').textContent=m>=2?'Use Enter to start or pause. B while paused returns to the menu.':'Use arrows or WASD to move. Z is A, X is B, Q is L. C changes view. Enter starts or pauses.'
}
function setMatch(){
 if(!cpu)return
 if([1,5].includes(cpu.mem[7])&&!confirm('Change modes and end this run?')){updateModes();return}
 variant=Number($('match').value);rule=variant?Number($('rules').value):0
 if(variant)$('level').value=String(cpu.mem[9]||1)
 reset(+$('level').value-1)
 canvas.focus({preventScroll:true})
}
function setupModes(){
 const c=game.course
 $('matchbar').hidden=false
 $('match').add(new Option('Solo campaign',0))
 c.modes.forEach((s,i)=>$('match').add(new Option(s,i+1)))
 c.rules.forEach((s,i)=>$('rules').add(new Option(s,i)))
 variant=Math.max(0,Math.min(c.modes.length,query.has('match')?Number(query.get('match'))|0:query.has('stage')?0:1))
 rule=variant?Math.max(0,Math.min(c.rules.length-1,Number(query.get('rule'))|0)):0
 $('match').onchange=$('rules').onchange=setMatch
 updateModes()
}
function mirrorMode(){
 if(!three)return
 const v=cpu.mem[12],r=cpu.mem[13]
 if(v!==variant||r!==rule){variant=v;rule=r;updateModes()}
}

function sound(){
 if(!window.AudioContext||muted)return
 if(!audio)audio=new AudioContext()
 music()
 if(audio.state==='suspended')audio.resume().catch(()=>{})
}
function chime(n){
 if(!audio||!n||muted||audio.state!=='running')return
 const osc=audio.createOscillator(),gain=audio.createGain(),t=audio.currentTime
 osc.type=ext==='z64'?'sine':'square'
 osc.frequency.value=ext==='z64'?[0,140,330,440,660,880][n]:ext==='sfc'?125*n:111861/(64*n+10)
 gain.gain.setValueAtTime(0,t);gain.gain.linearRampToValueAtTime(.045,t+.006);gain.gain.linearRampToValueAtTime(0,t+.093)
 osc.connect(gain);gain.connect(audio.destination);osc.start();osc.stop(t+.095)
}
function press(id,key){
 if(!cpu)return
 sound()
 if(paused){paused=false;last=0;if(key===4096)return}
 keys.set(id,key);taps|=key
}
function release(){keys.clear();taps=lastMask=0;for(const b of pad)b.classList.remove('pressed')}
function blur(){release();if(cpu?.mem[7]===1)paused=true}
window.addEventListener('blur',blur)
document.addEventListener('visibilitychange',()=>{if(document.hidden)blur();last=0})
window.addEventListener('keydown',e=>{
 const key=three&&variant>=2&&game.slug!=='schmuck-deluxe'&&guest[e.code]?guest[e.code]<<16:keymap[e.code]
 if((key===32||key===16||key===8192)&&!three&&ext!=='sfc')return
 if(!key||e.altKey||e.metaKey||e.ctrlKey||e.target.tagName==='SELECT'||(key===4096&&['BUTTON','A'].includes(e.target.tagName)))return
 e.preventDefault();if(!e.repeat)press(e.code,key)
})
window.addEventListener('keyup',e=>keys.delete(e.code))
for(const b of pad){
 b.onpointerdown=e=>{e.preventDefault();b.setPointerCapture(e.pointerId);b.classList.add('pressed');press(e.pointerId,(+b.dataset.key<<(b.dataset.guest?16:0)))}
 b.onlostpointercapture=b.onpointercancel=b.onpointerup=e=>{keys.delete(e.pointerId);b.classList.remove('pressed')}
 b.oncontextmenu=e=>e.preventDefault()
 b.onclick=e=>{if(!e.detail){press('click',(+b.dataset.key<<(b.dataset.guest?16:0)));keys.delete('click')}}
}
$('start').onclick=()=>{press('start',4096);keys.delete('start');canvas.focus({preventScroll:true})}
$('mute').onclick=()=>{muted=!muted;$('mute').textContent=muted?'Sound off':'Sound on';$('mute').setAttribute('aria-pressed',String(muted));sound();mix();canvas.focus({preventScroll:true})}
$('full').hidden=!document.fullscreenEnabled
$('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():$('unit').requestFullscreen().catch(()=>{})
document.addEventListener('fullscreenchange',()=>{$('full').textContent=document.fullscreenElement?'Exit':'Full screen';canvas.focus({preventScroll:true})})
function render(){
 cpu.draw(image);context.putImageData(image,0,0)
 const mode=paused?5:cpu.mem[7],label=['Start','Pause','Next round','Title','Retry','Resume'][mode]
 mirrorMode();journal();mix()
 const stage=cpu.mem[9]
 const msg=three&&variant?(game.course.modes[variant-1]+' · '+['Press Start','Stage '+stage,'Clear',cpu.mem[14]===7?'Draw':'Result on screen','Retry','Paused'][mode]):three?([game.course.levels[stage-1],'Stage '+stage+' of 8 · '+game.course.levels[stage-1],'Stage clear','Campaign won','Try again','Paused'][mode]+' · '+['Standard','Practice','Expert'][cpu.mem[10]]):systems[ext]+'  ·  '+['Press Start','Round '+stage+' of '+(game.stages||game.rounds||3),'Round clear','Circuit won','Try again','Paused'][mode]
 if(status!==msg){$('start').textContent=three&&mode===2?'Next stage':label;$('status').textContent=status=msg}
}
function reset(stage=0){
 release();paused=false;time=last=0;cpu.mem.fill(0);cpu.reset?.(stage,variant,rule);if(three)updateModes();previousState=-1;cpu.run(0);render()
}
function fail(err){
 console.error(err);cpu=null;$('start').disabled=true;$('status').textContent='Could not run this cartridge. Reload the page or download the ROM.'
}
function frame(now){
 if(!cpu)return
 try{
  const pads=Array.from(navigator.getGamepads?.()||[]).filter(g=>g?.mapping==='standard')
  let next=controller(pads[0])|(three?controller(pads[1])<<16:0)
  if((next&~stick)&&!document.hidden){sound();if(paused){paused=false;last=0;next&=~4096}}
  stick=document.hidden?0:next
  if(!paused){
   time+=Math.min(75,now-(last||now));last=now
   const interval=1000/(three?30:60)
   while(time>=interval){
    // A quick second tap still needs a released frame between button edges.
    const repeat=taps&lastMask&~stick
    let mask=taps|stick;taps=repeat
    for(const key of keys.values())mask|=key
    mask&=~repeat
    lastMask=mask
    cpu.run(mask);if(cpu.mem[1]===6)chime(cpu.mem[2])
    time-=interval
   }
  }
  render();requestAnimationFrame(frame)
 }catch(e){fail(e)}
}
// Keep each playable title and edition distinct. Stage, match and campaign
// parameters describe a visit, so they must not split the game's search URL.
function describeEdition(game, ext, more, three){
 const url=new URL('https://www.drunkyetistudio.com/roms/retro/play/')
 if(more)url.searchParams.set('collection','arcade')
 url.searchParams.set('game',game.slug)
 url.searchParams.set('system',ext)
 if(game.files[ext].three&&!three)url.searchParams.set('mode','arcade')
 const canonical=document.querySelector('link[rel="canonical"]')||document.createElement('link')
 canonical.rel='canonical'
 canonical.href=url.href
 if(!canonical.isConnected)document.head.append(canonical)
 const edition=systems[ext]+(three?' 3D':'')
 document.title=game.name+' · '+edition+' | Drunk Yeti Studio'
 document.querySelector('meta[name="description"]').content='Play '+game.name+' on '+edition+' in your browser. '+(three?game.course.help:game.description)
}
async function init(){
 const catalog=await (await fetch(more?'../brands/catalog.json?v=yeti26b':'../catalog.json?v=yeti26b')).json()
 game=catalog.find(g=>g.slug===query.get('game'))||catalog[0]
 ext=Object.hasOwn(systems,query.get('system'))?query.get('system'):'sfc'
 const edition=game.files[ext]
 three=!!edition.three&&query.get('mode')!=='arcade'
 const file=three?edition.three:edition
 if(edition.three){
  $('variant').hidden=false
  $('variant').textContent=three?'3D  /  '+game.course.name+'   ·   Switch to arcade →':'Arcade   ·   Play '+game.course.name+' in 3D →'
  $('variant').href='?game='+game.slug+'&system='+ext+'&mode='+(three?'arcade':'3d')
 }
 for(const [value,name] of Object.entries(systems))$('system').add(new Option(name,value,false,ext===value))
 for(const g of catalog)$('chooser').add(new Option(g.name,g.slug,false,g===game))
 function change(){location.href='?'+(more?'collection=arcade&':'')+'game='+$('chooser').value+'&system='+$('system').value+(query.get('mode')==='arcade'?'&mode=arcade':'')}
 $('chooser').onchange=$('system').onchange=change
 $('title').textContent=game.name
 describeEdition(game,ext,more,three)
 $('back').href=(more?'../brands/#':'../#')+game.slug;$('download').href='../'+file.path
 $('genre').textContent=game.genre
 $('instructions').textContent=three?game.course.keys:game.controls
 if(three){
  $('genre').textContent='3D / '+systems[ext]
  $('back').href='../3d/?edition='+ext+'-3d#'+game.slug
  $('back').textContent='← 3D games'
  $('stages').hidden=false
  $('stages').querySelector('h2').textContent=game.course.name
  game.course.levels.forEach((name,i)=>$('level').add(new Option((i+1)+'  /  '+name,i+1)))
  saveKey='dys-3d-v2/'+ext+'/'+game.slug
  try{const saved=JSON.parse(localStorage.getItem(saveKey)||'{}');if(saved&&typeof saved==='object')stats=saved}catch{}
  records()
  $('level').onchange=()=>{
   const n=+$('level').value
   if(!cpu)return
   if([1,5].includes(cpu.mem[7])&&!confirm('Start another stage and end this run?')){$('level').value=cpu.mem[9];return}
   reset(n-1);canvas.focus({preventScroll:true})
  }
  $('keyboard').textContent='Move with the arrows or WASD. Z is A, X is B, Q is L and C changes the view. Enter starts or pauses. You can also use the on-screen controls or a standard gamepad.'
  $('progress-note').textContent='Standard and Expert clears and best scores stay in this browser when local storage is available. Switching games or consoles ends the current run.'
 }
 $('capture').href='../'+file.image
 $('feature').textContent=three?game.course.help+' '+(ext==='exe'?'On PS1, Cross is A, Circle is B, Square is L and Triangle changes the view.':'On N64, use A, B and L. Z changes the view.'):{
  sfc:'SNES · Hold Q or E to rotate in Mode 7. C zooms. Press Q and E together to reset. On a console use L, R and Select.',
  md:(!file.scroll
   ?'Genesis · Fixed scenery and PSG sound. ':'Genesis · Scrolling background and PSG sound. ')+'A or C is the first action and B is the second.',
  sms:'Master System · Press console Pause to start. Use 1 and 2 for actions.',
  gg:'Game Gear · 160 × 144 display. Use buttons 1 and 2.',
  gba:'Game Boy Advance · Two tiled layers at 240 × 160.',
  gb:'Game Boy · Four shades with an LCD-style tint.',
  gbc:'Game Boy Color · Eight tile palettes.',
  exe:'PlayStation · Cross and Circle are the two actions.',
  z64:'Nintendo 64 · D-pad or analog stick, A and B.'
 }[ext]
 if(ext==='exe'){$('download').textContent='PS1 ZIP ↓';$('feature').textContent+=' Extract and load the PS-X EXE inside a PS1 emulator.'}
 if(three||ext==='sfc'){
  $('extras').hidden=false;$('right').hidden=three
  $('special').textContent='L · Q'
  $('right').textContent='R · E';$('view').textContent=three?'View · C':'Zoom · C'
 }
 const response=await fetch('../'+file.path+'?v='+file.sha256)
 if(!response.ok)throw Error('Missing ROM')
 const bytes=await response.arrayBuffer()
 if(bytes.byteLength!==file.size)throw Error('Invalid size')
 if(crypto.subtle){
  const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),n=>n.toString(16).padStart(2,'0')).join('')
  if(hash!==file.sha256)throw Error('ROM checksum mismatch')
 }
 const rom=yetiArcade.unpack(bytes,ext)
 if(three){
  const mod=await WebAssembly.instantiate(await (await fetch('courses.wasm?v=yeti26b')).arrayBuffer())
  cpu=yetiArcade.course(ext,rom,mod.instance.exports)
  setupModes()
  if(ext==='exe'){
   const bytes=new DataView(rom).getUint32(0x34800,true)
   if(bytes&&bytes<=0x78000){
    soundtrack.data=new Uint8Array(rom,0x40800,bytes)
    $('song').textContent=game.course.song+' · instrumental loop'
    $('scoreMusic').hidden=false;$('volume').oninput=mix
   }
  }
 }else if(ext==='z64')cpu=studioCartridge(ext,rom)
 else cpu=yetiArcade.arcade(ext,rom,await (await fetch((more?'../brands/data/':'data/')+game.slug+'.json?v='+file.sha256)).json())
 canvas.width=cpu.width||256;canvas.height=cpu.height||224
 canvas.style.aspectRatio=canvas.width+'/'+canvas.height
 image=context.createImageData(canvas.width,canvas.height)
 reset(three?Math.max(0,Math.min(7,(Number(query.get('stage'))|0)-1)):0);$('start').disabled=false
 $('reset').onclick=()=>{if(cpu.mem[7]===0||confirm('Restart this game and clear your current run?'))reset(three?cpu.mem[9]-1:0);canvas.focus({preventScroll:true})}
 requestAnimationFrame(frame)
}
init().catch(fail)
