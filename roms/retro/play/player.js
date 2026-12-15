'use strict'
const $=id=>document.getElementById(id)
const canvas=document.querySelector('canvas'),context=canvas.getContext('2d'),image=context.createImageData(256,224)
const systems={sfc:'SNES',md:'Genesis',z64:'N64'},query=new URLSearchParams(location.search)
let cpu,game,ext,audio,muted=false,keys=new Map(),taps=0,last=0,time=0,paused=false,status=''
const keymap={ArrowUp:2048,ArrowDown:1024,ArrowLeft:512,ArrowRight:256,KeyW:2048,KeyS:1024,KeyA:512,KeyD:256,KeyZ:32768,KeyX:16384,Enter:4096,Space:4096}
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
function release(){keys.clear();taps=0;for(const b of pad)b.classList.remove('pressed')}
function blur(){release();if(cpu?.mem[7]===1)paused=true}
window.addEventListener('blur',blur)
document.addEventListener('visibilitychange',()=>{if(document.hidden)blur();last=0})
window.addEventListener('keydown',e=>{
 const key=keymap[e.code]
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
 const msg=systems[ext]+'  ·  '+['Press Start','Round '+cpu.mem[9]+' of 3','Round clear','Circuit won','Try again','Paused'][mode]
 if(status!==msg){$('start').textContent=label;$('status').textContent=status=msg}
}
function reset(){
 release();paused=false;time=last=0;cpu.mem.fill(0);cpu.run(0);render()
}
function fail(err){
 console.error(err);cpu=null;$('start').disabled=true;$('status').textContent='Could not run this cartridge. Reload the page or download the ROM.'
}
function frame(now){
 if(!cpu)return
 try{
  if(!paused){
   time+=Math.min(75,now-(last||now));last=now
   while(time>=1000/60){
    let mask=taps;taps=0
    for(const key of keys.values())mask|=key
    cpu.run(mask);if(cpu.mem[1]===6)chime(cpu.mem[2])
    time-=1000/60
   }
  }
  render();requestAnimationFrame(frame)
 }catch(e){fail(e)}
}
async function init(){
 const catalog=await (await fetch('../catalog.json')).json()
 game=catalog.find(g=>g.slug===query.get('game'))||catalog[0]
 ext=Object.hasOwn(systems,query.get('system'))?query.get('system'):'sfc'
 const file=game.files[ext]
 for(const [value,name] of Object.entries(systems))$('system').add(new Option(name,value,false,ext===value))
 for(const g of catalog)$('chooser').add(new Option(g.name,g.slug,false,g===game))
 function change(){location.href='?game='+$('chooser').value+'&system='+$('system').value}
 $('chooser').onchange=$('system').onchange=change
 $('title').textContent=game.name;document.title=game.name+' · '+systems[ext]+' | Drunk Yeti Studio'
 $('back').href='../#'+game.slug;$('download').href='../'+file.path
 $('genre').textContent=game.genre
 $('instructions').textContent=game.controls+(ext==='sfc'?' The second action uses X on SNES.':'')
 const response=await fetch('../'+file.path)
 if(!response.ok)throw Error('Missing ROM')
 const bytes=await response.arrayBuffer()
 if(bytes.byteLength!==file.size)throw Error('Invalid size')
 if(crypto.subtle){
  const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),n=>n.toString(16).padStart(2,'0')).join('')
  if(hash!==file.sha256)throw Error('ROM checksum mismatch')
 }
 cpu=studioCartridge(ext,bytes);reset();$('start').disabled=false
 $('reset').onclick=()=>{if(cpu.mem[7]===0||confirm('Restart this game and clear your current run?'))reset();canvas.focus({preventScroll:true})}
 requestAnimationFrame(frame)
}
init().catch(fail)
