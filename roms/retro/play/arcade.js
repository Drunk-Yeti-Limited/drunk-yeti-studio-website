// Public game player. It reads the shipped graphics, tables and course data from
// verified studio ROMs. Other than classic N64, this is a native web adaptation,
// using the same game program, not a general-purpose CPU or system emulator.
(function(root){
'use strict'
function unpack(bytes,ext){
 if(ext!=='exe')return bytes
 const z=new DataView(bytes)
 if(z.getUint32(0,true)!==0x04034b50||z.getUint16(8,true)!==0||![0x20800,0xc0800].includes(z.getUint32(22,true)))throw Error('Invalid PS1 package')
 const start=30+z.getUint16(26,true)+z.getUint16(28,true)
 const rom=bytes.slice(start,start+z.getUint32(22,true))
 if(new TextDecoder().decode(rom.slice(0,8))!=='PS-X EXE')throw Error('Missing PS1 program')
 return rom
}
function course(ext,bytes,w){
 const mem=new Uint16Array(128),pixels=new Uint16Array(w.memory.buffer,w.video(),320*240)
 new Uint8Array(w.memory.buffer,w.config(),16384).set(new Uint8Array(bytes,ext==='exe'?0x30800:0x60000,16384))
 function reset(stage=0,variant=0,rule=0){w.init(stage);w.selectMode(variant,rule);mem.fill(0)}
 function run(keys){
  w.second(keys>>>16);mem[2]=w.step(keys&65535);mem[12]=w.position(26);mem[13]=w.position(27);mem[14]=w.position(28);mem[1]=mem[2]?6:0
  const s=w.status();mem[7]=s&15;mem[9]=(s>>12)+1;mem[10]=w.position(24);mem[11]=w.position(16)+([2,3].includes(mem[7])?0:w.position(17))
 }
 function draw(image){
  const dest=image.data
  for(let i=0;i<76800;i++){
   const v=pixels[i],j=i*4
   dest[j]=(v>>>11)*255/31;dest[j+1]=(v>>6&31)*255/31;dest[j+2]=(v>>1&31)*255/31;dest[j+3]=255
  }
 }
 return {run,draw,reset,mem,width:320,height:240}
}
function arcade(ext,bytes,meta){
 const rom=new Uint8Array(bytes),d=new DataView(bytes)
 const gb=ext==='gb'||ext==='gbc',small=gb||ext==='gg',sms=ext==='sms',gba=ext==='gba',snes=ext==='sfc',md=ext==='md'
 const portable=gba||ext==='exe',base=gba?0x8000:0x8800
 const width=small?160:gba?240:256,height=small?144:gba?160:sms?192:224
 const table=portable?base+0x6000:gb?0xc000:md?0x10000:0x8000
 const source=new Uint16Array(bytes,table,5376)
 const maps=md?source.map(v=>v>>8|(v&255)<<8):source
 const code=portable?new Uint16Array(bytes,base,0x3000):new Uint16Array(Uint8Array.from(atob(meta.code),c=>c.charCodeAt(0)).buffer)
 const mem=new Uint16Array(128),screen=new Uint16Array(896),lcd=new Uint16Array(360)
 const {colors,vars,lcd:ui}=meta
 let angle=0,zoom=0,prev=0
 function reset(){angle=zoom=prev=0;mem.fill(0);screen.fill(0)}
 function run(keys){
  if(snes){
   angle=(angle+((keys&16)?1:0)-((keys&32)?1:0))&255
   if(keys&~prev&8192)zoom^=1
   if((keys&48)===48){angle=zoom=0}else if(!(keys&48)&&(angle<=3||angle>=253))angle=0
   prev=keys
  }
  mem[0]=keys
  let a=0,x=0,cmp=0,pc=0
  for(let guard=0;guard<80000;guard++){
   let op=code[pc++],v=code[pc++]
   if(op&128){op&=127;v=mem[v]}
   switch(op){
    case 0:a=v;break
    case 1:mem[v]=a;break
    case 2:a+=v;break
    case 3:a-=v;break
    case 4:a<<=v;break
    case 5:a>>>=v;break
    case 6:a&=v;break
    case 7:a|=v;break
    case 8:a^=v;break
    case 9:cmp=a-v;break
    case 10:if(!cmp)pc=v;break
    case 11:if(cmp)pc=v;break
    case 12:if(cmp<0)pc=v;break
    case 13:if(cmp>=0)pc=v;break
    case 14:pc=v;break
    case 15:screen.set(maps.subarray(v,v+896));break
    case 16:x=a;break
    case 17:screen[x+v]=a;break
    case 18:a=screen[x+v];break
    case 19:return screen
    default:throw Error('Invalid program')
   }
   a&=65535
  }
  throw Error('Game frame timeout')
 }
 function compact(){
  lcd.fill(0)
  const put=(x,y,v)=>lcd[x+20*y]=v
  const glyph=(c,p)=>ui.glyphs[p][Math.max(0,ui.chars.indexOf(c))]
  const print=(s,x,y,p=0)=>{for(let j=0;j<s.length;j++)put(x+j,y,glyph(s[j],p))}
  const lines=(s,y,p=0)=>{
   if(!gb)s=s.trim().replace(/ +/g,' ')
   for(let j=0;j<2&&s;j++){
    let n=s.length<=20?s.length:s.lastIndexOf(' ',20);if(n<=0)n=20
    print(s.slice(0,n),(20-n)>>1,y+j,p);s=s.slice(n).trim()
   }
  }
  const num=(key,x,y)=>put(x,y,glyph('0',2)+mem[vars[key]])
  const row=(x,y)=>screen[x+y*32]
  lines(ui.title,0,1);lines(ui.line1,14,1);lines(ui.line2,16)
  if(mem[7]===0){
   lines(ui.sub,3,2);lines('PRESS START',10,2);lines('DRUNK YETI STUDIO',12,1)
   ui.icons.forEach((v,i)=>put(6+4*i,7,v))
  }else if(mem[7]!==1){
   lines(['STAGE CLEAR','CIRCUIT WON','TRY AGAIN','PAUSED'][mem[7]-2],5,2);lines('SCORE',8,1);lines('PRESS START',11,2)
   for(let j=0;j<3;j++)put(8+j,9,row(17+j,14))
  }else{
   print('HP',0,2);num('hp',2,2);print('LV',4,2);num('stage',6,2);num('count',8,2);print('/',9,2);num('goal',10,2)
   for(let j=0;j<3;j++)put(16+j,2,row(27+j,3))
   for(let y=0;y<9;y++)for(let x=0;x<14;x++)put(x+3,y+4,row(2+x*2,5+y*2))
   const climb=ui.rule==='CLIMB'
   if(climb){num('pile',11,5);for(let j=0;j<5;j++)put(5+j*2,9,row(7+j*4,16))}
   if(climb||ui.rule==='SUITS')for(let j=0;j<6;j++)put((climb?5:4)+j*2,10,row((climb?6:4)+j*4,18))
  }
 }
 const pack=(r,g,b)=>(255<<24)|(Math.round(b)<<16)|(Math.round(g)<<8)|Math.round(r)
 const bgr=v=>pack((v&31)*255/31,(v>>5&31)*255/31,(v>>10&31)*255/31)
// DYS3 cartridges. Decode the hardware tile planes once. Game state stays
 // in logical coordinates, including tiles that are transparent on screen.
 if((md||gba||snes)&&rom.length===262144&&d.getUint32(0x30000)===0x44595333){
  const count=d.getUint16(0x30004,true),moving=md&&rom[0x30006]!==0
  const ink=Array.from({length:md?64:snes?128:256},(_,i)=>{
   const rgb=[0,1,2].map(c=>rom[0x30010+i*3+c])
   return pack(...rgb.map(v=>md?(v>>5)*255/7:(v>>3)*255/31))
  })
  function decode(n,tiles,map,stride,back){
   const buf=new Uint32Array(n*64)
   for(let t=0;t<n;t++){
    const a=t+(back&&gba?2*Math.floor(t/30):0)
    const bank=d.getUint16(map+2*a,!md)>>(md?13:gba?12:10)
    for(let j=0;j<64;j++){
     const row=j>>3,col=j&7,off=tiles+32*t
     let idx
     if(snes){
      idx=0
      for(let p=0;p<4;p++)idx|=((rom[off+2*row+(p&1)+(p>>1)*16]>>(7-col))&1)<<p
     }else idx=rom[off+(j>>1)]>>(md?(col&1?0:4):(col&1?4:0))&15
     const addr=back?((t/stride|0)*8+row)*width+t%stride*8+col:t*64+j
     buf[addr]=idx?ink[bank*16+idx]:0
    }
   }
   return buf
  }
  const actors=decode(count,md?0x12a00:gba?0x13000:0xaa00,md?0x1f000:gba?0x21000:0x1f800,32,false)
  const scene=decode(gba?600:896,md?0x20000:0x18000,md?0x27000:gba?0x20000:0x1f000,width/8,true)
  const horizon=snes?Uint32Array.from({length:224},(_,y)=>{
   const v=[0,1,2].map(i=>Math.min(31,(rom[0x38000+256*i+y+1+(y>=112?1:0)]&31)+(rom[0x30010+i]>>3)))
   return bgr(v[0]|v[1]<<5|v[2]<<10)
  }):null
  function paint(image){
   const dst=new Uint32Array(image.data.buffer,image.data.byteOffset,width*height)
   const spin=snes&&(angle||zoom),rot=(angle+zoom*256)*2
   const co=spin?d.getInt16(0x6000+rot,true):256,si=spin?d.getInt16(0x6400+rot,true):0
   for(let y=0;y<height;y++){
    const shift=moving&&y>=40&&y<184?d.getInt16(0x28000+2*((mem[5]&255)+y-40)):0
    const row=gba?d.getUint16((mem[7]===1?0x23200:0x23000)+y*2,true):y
    for(let x=0;x<width;x++){
     const sx=spin?128+((co*(x-128)+si*(y-112))>>8):x+(gba?8:0)
     const sy=spin?112+((co*(y-112)-si*(x-128))>>8):row
     const tile=screen[(sy>>3)*32+(sx>>3)]
     const v=sx<0||sy<0||sx>=256||sy>=224?0:actors[tile*64+(sy&7)*8+(sx&7)]
     dst[y*width+x]=v||(spin?horizon[y]:scene[y*width+(md?(x-shift)&255:x)])
    }
   }
  }
  return {mem,screen,run,draw:paint,reset,width,height}
 }

 const enhanced=(snes||md||gba)&&meta.enhanced
 const pal=(enhanced&&(md||snes)?Array.from({length:64},(_,i)=>colors[i%16]):colors).map(([r,g,b],i)=>{
  if(snes)return bgr(d.getUint16(0xaa00+2*i,true))
  if(md){const v=d.getUint16((enhanced?.mdPalette||0x33c)+i*8);return pack((v>>1&7)*255/7,(v>>5&7)*255/7,(v>>9&7)*255/7)}
  return pack(...[r,g,b].map(c=>sms?(c>>6)*85:(c>>4)*17))
 })
 const mono=[pack(8,20,23),pack(80,111,86),pack(154,185,110),pack(220,239,169)]
 const gbcPal=meta.gbcPal.map(row=>pack(...row.map(c=>(c>>3)*255/31)))
 const atlas=new Uint32Array(512*64)
 for(let id=0;id<(enhanced?.count||meta.n);id++)for(let j=0;j<64;j++){
  const at=id*64+j
  if(portable)atlas[at]=bgr(d.getUint16(base+0xb000+2*at,true))
  else if(snes)atlas[at]=pal[rom[0x10001+rom[0x7800+id]*128+j*2]]
  else if(md){
   const index=rom[0x12a00+(at>>1)]>>(j&1?0:4)&15
   const bank=enhanced&&index?(d.getUint16(0x1f000+id*2)>>>13)&3:0
   atlas[at]=pal[bank*16+index]
  }
  else{
   const count=gb?2:4,idx=gb?rom[0x9000+2*id]:id,off=(gb?0x8000:0xc000)+count*(idx*8+(j>>3))
   let v=0
   for(let k=0;k<count;k++)v|=((rom[off+k]>>(7-j%8))&1)<<k
   atlas[at]=gb?(ext==='gb'?mono[v]:gbcPal[4*rom[0x9001+2*id]+v]):pal[v]
  }
 }
 function draw(image){
  if(small)compact()
  const data=new Uint32Array(image.data.buffer),src=small?lcd:screen,stride=small?20:32
  const ab=angle+zoom*256,co=snes?d.getInt16(0x6000+ab*2,true):256,si=snes?d.getInt16(0x6400+ab*2,true):0
  let j=0
  for(let y=0;y<height;y++){
   const shift=md&&y>=48&&y<184?d.getInt16(0x18000+2*((mem[5]+254)%255+y-48)):0
   const row=gba?(y<28?y+4:y<136?40+Math.floor((y-28)*4/3):y+56):sms?(y<176?y+8:y<184?y+16:y+24):y
   for(let x=0;x<width;x++){
    let sx=x+(gba?8:0)-shift,sy=row
    if(snes&&(angle||zoom)){
     sx=128+((co*(x-128)+si*(y-112))>>8)
     sy=112+((co*(y-112)-si*(x-128))>>8)
    }
    data[j++]=sx<0||sx>=stride*8||sy<0||sy>=224?pal[0]:atlas[64*src[(sy>>3)*stride+(sx>>3)]+(sy&7)*8+(sx&7)]
   }
  }
 }
 return {mem,screen,run,draw,reset,width,height}
}
root.yetiArcade={unpack,course,arcade}
})(globalThis)
