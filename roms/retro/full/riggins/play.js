/* The browser and the cartridge run one set of game rules. */
'use strict';
(async function(){
 const ui=document.querySelector('.desk'), q=s=>ui.querySelector(s), canvas=q('canvas'), context=canvas.getContext('2d',{alpha:false});
 const info=q('[role=status]'), audio=q('.sound'), pause=q('.pause'), title=ui.dataset.game, key='dy-saves-v1:'+title;
 const bindings={ArrowUp:[0,1],ArrowDown:[0,2],ArrowLeft:[0,4],ArrowRight:[0,8],KeyZ:[0,16],KeyX:[0,32],KeyC:[0,64],Enter:[0,128],KeyW:[1,1],KeyS:[1,2],KeyA:[1,4],KeyD:[1,8],KeyF:[1,16],KeyG:[1,32],KeyH:[1,64],KeyR:[1,128]};
 let e,picture,view,screen,ram,colors,pix,frame,clock=0,paused=false,muted=false,actx,voices=[],preserve=true;
 let backdrop;
 const pressed=new Map(),pulse=[0,0];
 function enable(){
  if(!window.AudioContext||muted)return;
  if(!actx){
   actx=new AudioContext();
   for(let i=0;i<3;i++){
    const tone=actx.createOscillator(),amp=actx.createGain();
    tone.type='square';amp.gain.value=0;tone.connect(amp).connect(actx.destination);tone.start();
    voices.push({tone,amp});
   }
  }
  if(actx.state==='suspended')actx.resume().catch(()=>{});
 }
 function mix(){
  voices.forEach(({tone,amp},i)=>{
   const value=e.note(i),p=value&1023,v=value>>>10;
   tone.frequency.value=p?Math.min(13000,111861/p):80;
   amp.gain.setTargetAtTime(paused||muted||!p||v>=15?0:0.055*Math.pow(10,-v/10),actx.currentTime,.006);
  });
 }
 const photo=q('.photo');
 if(photo)photo.onclick=()=>{
  if(!e||(title==='patch'&&![7,8].includes(e.peek(0)))||(title==='moth'&&e.peek(0)!==3))return;
  const a=document.createElement('a');a.download=(title==='patch'?'pocket-patch-'+(e.peek(13)+1):title==='mine'?'yeti-below':title==='moth'?'mothlight-commons':'odd-fixes')+'.png';
  a.href=canvas.toDataURL('image/png');a.click();canvas.focus({preventScroll:true});
 };
 let scene=-1;
 function loadRoom(){scene=e.scene();pix=new Uint8Array(e.memory.buffer,e.pixels());
  colors=Uint32Array.from(new Uint16Array(e.memory.buffer,e.colors(),64),c=>{
   const ch=k=>Math.round(((c>>k)&7)*255/7);return 0xff000000|ch(9)<<16|ch(5)<<8|ch(1);
  });
  if(e.backdrop){
   const map=new Uint16Array(e.memory.buffer,e.backdrop(),1120);
   backdrop=new Uint32Array(320*224);
   for(let y=0;y<224;y++)for(let x=0;x<320;x++){
    const cell=map[(y>>3)*40+(x>>3)];
    const pair=pix[(cell&2047)*32+(y&7)*4+((x&7)>>1)];
    backdrop[y*320+x]=colors[((cell>>13)&3)*16+((x&1)?pair&15:pair>>4)];
   }
  }
 }
 function show(){
  if(scene!==e.scene())loadRoom();
  if(photo)photo.hidden=(title==='patch'&&![7,8].includes(e.peek(0)))||(title==='moth'&&e.peek(0)!==3);
  for(let a=0;a<1120;a++){
   const t=screen[a],bank=(t>>>13&3)*16;
   let k=(t&2047)*32,d=(a%40)*8+((a/40)|0)*2560;
   for(let row=0;row<8;row++,d+=312){
    for(let i=0;i<4;i++){
     const pair=pix[k++];
     view[d]=(pair>>4 || !backdrop)?colors[bank+(pair>>4)]:backdrop[d];d++;
     view[d]=(pair&15 || !backdrop)?colors[bank+(pair&15)]:backdrop[d];d++;
    }
   }
  }
  const sat=new Uint16Array(e.memory.buffer,e.sprites(),128);
  const count=e.peek(19);
  for(let n=count-1;n>=0;n--){
   const i=n*4,t=sat[i+2],w=(sat[i+1]>>10&3)+1,h=(sat[i+1]>>8&3)+1;
   const sx=sat[i+3]-128,sy=sat[i]-128,bank=(t>>13&3)*16;
   for(let y=0;y<h*8;y++)for(let x=0;x<w*8;x++){
    const dx=sx+(t&2048?w*8-1-x:x),dy=sy+y;
    if(dx<0||dx>=320||dy<0||dy>=224)continue;
    const row=((t&2047)+(x>>3)*h+(y>>3))*32+(y&7)*4;
    const c=(pix[row+((x&7)>>1)]>>(x&1?0:4))&15;
    if(c)view[dy*320+dx]=colors[bank+c];
   }
  }
  context.putImageData(picture,0,0);mix();
  if(e.modified()&&preserve){
   try{localStorage.setItem(key,btoa(String.fromCharCode(...ram)))}
   catch{preserve=false;info.textContent='Storage is unavailable. Progress lasts until this page closes.'}
  }
 }
 function read(){
  let p=[...pulse];pulse.fill(0);
  for(const [n,v] of pressed.values())p[n]|=v;
  let n=0;
  try{
   for(const pad of navigator.getGamepads?.()||[]){
    if(!pad||n>1)continue;
    const axis=pad.axes,btn=i=>pad.buttons[i]?.pressed;
    p[n++]|=(axis[1]<-.55||btn(12)?1:0)|(axis[1]>.55||btn(13)?2:0)|(axis[0]<-.55||btn(14)?4:0)|(axis[0]>.55||btn(15)?8:0)|(btn(0)?16:0)|(btn(1)?32:0)|(btn(2)?64:0)|(btn(9)?128:0);
   }
  }catch{}
  return p;
 }
 function loop(now){
  if(paused)return;
  let count=0;
  while(clock<=now&&count++<5){e.step(...read());clock+=1000/60}
  if(clock<=now)clock=now+1000/60;
  if(count)show();
  frame=requestAnimationFrame(loop);
 }
 function setPause(on){
  if(!e)return;
  paused=on;pressed.clear();pulse.fill(0);cancelAnimationFrame(frame);
  pause.textContent=on?'Resume':'Pause';
  info.textContent=on?'Paused':preserve?'':'Storage unavailable. This session only.';
  if(!on){enable();clock=performance.now();loop(clock);canvas.focus({preventScroll:true})}else mix();
 }
 function action(id,b){
  if(!e||paused)return;
  enable();pulse[b[0]]|=b[1];pressed.set(id,b);
 }
 window.addEventListener('keydown',ev=>{
  if(ev.metaKey||ev.ctrlKey||ev.altKey||!e||ev.target.closest('a,input,select,textarea,summary')||ev.target.closest('button')&&ev.code==='Enter')return;
  if(ev.code==='KeyP'&&!ev.repeat){setPause(!paused);return}
  const b=bindings[ev.code];if(b&&!paused){ev.preventDefault();if(!ev.repeat)action(ev.code,b)}
 });
 window.addEventListener('keyup',ev=>pressed.delete(ev.code));
 window.addEventListener('blur',()=>{if(e)setPause(true)});
 document.addEventListener('visibilitychange',()=>{if(document.hidden&&e)setPause(true)});
 for(const btn of ui.querySelectorAll('[data-pad]')){
  btn.addEventListener('pointerdown',ev=>{ev.preventDefault();btn.setPointerCapture(ev.pointerId);action(ev.pointerId,[+q('select').value,+btn.dataset.pad])});
  for(const name of ['pointerup','pointercancel','lostpointercapture'])btn.addEventListener(name,ev=>pressed.delete(ev.pointerId));
  btn.addEventListener('click',ev=>{if(ev.detail===0){action('accessible',[+q('select').value,+btn.dataset.pad]);pressed.delete('accessible')}});
 }
 audio.onclick=()=>{muted=!muted;if(!muted)enable();audio.textContent=muted?'Sound off':'Sound on';audio.setAttribute('aria-pressed',String(!muted));if(e)mix();canvas.focus({preventScroll:true})};
 pause.onclick=()=>setPause(!paused);
 q('.expand').onclick=async()=>{
  try{if(document.fullscreenElement)await document.exitFullscreen();else await ui.requestFullscreen()}
  catch{ui.classList.toggle('maximized')}
 };
 try{
  const logo=new Image();
  logo.src='/roms/retro/full/play.boot.png';
  const load=fetch(title+'.wasm?v=art25');
  try{
   await logo.decode();context.drawImage(logo,0,0);
   canvas.dataset.boot='Drunk Yeti Studio';
   await new Promise(done=>setTimeout(done,1050));
  }catch{info.textContent='Drunk Yeti Studio'}
  const result=await load;
  if(!result.ok)throw Error(result.status);
  const web=await WebAssembly.instantiate(await result.arrayBuffer(),{});e=web.instance.exports;
  ram=new Uint8Array(e.memory.buffer,e.storage(),['bell','six','brass'].includes(title)?8192:title==='chain'?2048:title==='lid'?4096:1024);
  try{
   const s=atob(localStorage.getItem(key)||'');
   if(s.length===ram.length)ram.set(Array.from(s,c=>c.charCodeAt(0)));
  }catch{preserve=false}
  const day=new Date();e.init((title==='mine'||title==='fix')?Math.floor(Date.now()/1000):(title==='parcel'||title==='dark'||title==='light'||title==='bell'||title==='snow')?day.getUTCFullYear()*10000+(day.getUTCMonth()+1)*100+day.getUTCDate():day.getFullYear()*10000+(day.getMonth()+1)*100+day.getDate());
  picture=context.createImageData(320,224);view=new Uint32Array(picture.data.buffer);
  screen=new Uint16Array(e.memory.buffer,e.board(),1120);loadRoom();
  info.textContent=preserve?'':'Storage unavailable. This session only.';
  canvas.onpointerdown=enable;
  clock=performance.now();loop(clock);
 }catch{e=null;info.textContent='Could not start the web player. Reload the page or download the Genesis ROM below.'}
})();
