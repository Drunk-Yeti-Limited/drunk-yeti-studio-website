'use strict'
const $=id=>document.getElementById(id)
const canvas=document.querySelector('canvas'),context=canvas.getContext('2d')
let image,three=false,stick=0,lastMask=0,stats={},saveKey='',previousState=-1
function records(){
 const cleared=Object.keys(stats.wins||{}).length
 $('records').textContent=cleared+' / 8 stages cleared   ·   Best score '+(stats.high||0)
}
function journal(){
 if(!three)return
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
function sound(){
 if(!window.AudioContext||muted)return
 if(!audio)audio=new AudioContext()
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
 const key=keymap[e.code]
 if((key===32||key===16||key===8192)&&!three&&ext!=='sfc')return
 if(!key||e.altKey||e.metaKey||e.ctrlKey||e.target.tagName==='SELECT'||(key===4096&&['BUTTON','A'].includes(e.target.tagName)))return
 e.preventDefault();if(!e.repeat)press(e.code,key)
})
window.addEventListener('keyup',e=>keys.delete(e.code))
for(const b of pad){
 b.onpointerdown=e=>{e.preventDefault();b.setPointerCapture(e.pointerId);b.classList.add('pressed');press(e.pointerId,+b.dataset.key)}
 b.onlostpointercapture=b.onpointercancel=b.onpointerup=e=>{keys.delete(e.pointerId);b.classList.remove('pressed')}
 b.oncontextmenu=e=>e.preventDefault()
 b.onclick=e=>{if(!e.detail){press('click',+b.dataset.key);keys.delete('click')}}
}
$('start').onclick=()=>{press('start',4096);keys.delete('start');canvas.focus({preventScroll:true})}
$('mute').onclick=()=>{muted=!muted;$('mute').textContent=muted?'Sound off':'Sound on';$('mute').setAttribute('aria-pressed',String(muted));sound();canvas.focus({preventScroll:true})}
$('full').hidden=!document.fullscreenEnabled
$('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():$('unit').requestFullscreen().catch(()=>{})
document.addEventListener('fullscreenchange',()=>{$('full').textContent=document.fullscreenElement?'Exit':'Full screen';canvas.focus({preventScroll:true})})
function render(){
 cpu.draw(image);context.putImageData(image,0,0)
 const mode=paused?5:cpu.mem[7],label=['Start','Pause','Next round','Title','Retry','Resume'][mode]
 journal()
 const stage=cpu.mem[9]
 const msg=three?([game.course.levels[stage-1],'Stage '+stage+' of 8 · '+game.course.levels[stage-1],'Stage clear','Campaign won','Try again','Paused'][mode]+' · '+['Standard','Practice','Expert'][cpu.mem[10]]):systems[ext]+'  ·  '+['Press Start','Round '+stage+' of 3','Round clear','Circuit won','Try again','Paused'][mode]
 if(status!==msg){$('start').textContent=three&&mode===2?'Next stage':label;$('status').textContent=status=msg}
}
function reset(stage=0){
 release();paused=false;time=last=0;cpu.mem.fill(0);cpu.reset?.(stage);previousState=-1;cpu.run(0);render()
}
function fail(err){
 console.error(err);cpu=null;$('start').disabled=true;$('status').textContent='Could not run this cartridge. Reload the page or download the ROM.'
}
function frame(now){
 if(!cpu)return
 try{
  const gamepad=navigator.getGamepads?.().find(g=>g?.mapping==='standard')
  let next=0
  if(gamepad){
   const k=gamepad.buttons
   for(const [button,key] of [[12,2048],[13,1024],[14,512],[15,256],[0,32768],[1,16384],[2,32],[3,8192],[4,32],[5,16],[8,8192],[9,4096]])if(k[button]?.pressed)next|=key
   const [x,y]=gamepad.axes
   next|=(x<-.4?512:x>.4?256:0)|(y<-.4?2048:y>.4?1024:0)
  }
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
async function init(){
 const catalog=await (await fetch('../catalog.json?v=3d2')).json()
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
 function change(){location.href='?game='+$('chooser').value+'&system='+$('system').value+(query.get('mode')==='arcade'?'&mode=arcade':'')}
 $('chooser').onchange=$('system').onchange=change
 $('title').textContent=game.name;document.title=game.name+' · '+systems[ext]+' | Drunk Yeti Studio'
 $('back').href='../#'+game.slug;$('download').href='../'+file.path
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
  sfc:'Mode 7 · Hold Q or E to rotate and press C to zoom. On SNES use A, X, L, R and Select.',
  md:'Genesis · Animated line scroll and PSG sound. A or C is the first action and B is the second.',
  sms:'Master System · Press console Pause to start. Use 1 and 2 for actions.',
  gg:'Game Gear · 160 × 144 display. Use buttons 1 and 2.',
  gba:'Game Boy Advance · 240 × 160 bitmap display.',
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
 const response=await fetch('../'+file.path+(three?'?v=3d2':''))
 if(!response.ok)throw Error('Missing ROM')
 const bytes=await response.arrayBuffer()
 if(bytes.byteLength!==file.size)throw Error('Invalid size')
 if(crypto.subtle){
  const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),n=>n.toString(16).padStart(2,'0')).join('')
  if(hash!==file.sha256)throw Error('ROM checksum mismatch')
 }
 const rom=yetiArcade.unpack(bytes,ext)
 if(three){
  const mod=await WebAssembly.instantiate(await (await fetch('courses.wasm?v=3d2')).arrayBuffer())
  cpu=yetiArcade.course(ext,rom,mod.instance.exports)
 }else if(ext==='z64')cpu=studioCartridge(ext,rom)
 else cpu=yetiArcade.arcade(ext,rom,await (await fetch('data/'+game.slug+'.json?v=9')).json())
 canvas.width=cpu.width||256;canvas.height=cpu.height||224
 canvas.style.aspectRatio=canvas.width+'/'+canvas.height
 image=context.createImageData(canvas.width,canvas.height)
 reset(three?Math.max(0,Math.min(7,(Number(query.get('stage'))|0)-1)):0);$('start').disabled=false
 $('reset').onclick=()=>{if(cpu.mem[7]===0||confirm('Restart this game and clear your current run?'))reset(three?cpu.mem[9]-1:0);canvas.focus({preventScroll:true})}
 requestAnimationFrame(frame)
}
init().catch(fail)
