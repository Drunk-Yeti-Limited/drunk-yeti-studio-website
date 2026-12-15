// Interpreter for the studio's 48 original cartridge builds. A frame starts
// after the controller poll. Browser video/audio replace device-specific I/O.
// Only the native instructions generated for these releases are supported.
(function(root){
'use strict'
function cartridge(ext,buffer){
 const rom=new Uint8Array(buffer), d=new DataView(buffer)
 const word=i=>d.getUint16(i,ext==='sfc')
 const mem=new Uint16Array(128), screen=new Uint16Array(896)
 const art={sfc:0xaa00,md:0x12a00,z64:0x20000}[ext]
 if(!art)throw Error('Unknown cartridge')
 const colors=[]
 if(ext!=='z64')for(let j=0;j<16;j++){
  const sn=ext==='sfc',v=word(sn?(rom[0x104]|rom[0x109]<<8)+2*j:0x33c+j*8)
  colors.push(sn?[v&31,v>>5&31,v>>10&31].map(n=>Math.round(n*255/31)):
   [v>>1&7,v>>5&7,v>>9&7].map(n=>Math.round(n*255/7)))
 }
 const tiles=[]
 function decode(id){
  const pixels=new Uint8ClampedArray(256),offset=art+id*(ext==='z64'?128:32)
  for(let i=0;i<64;i++){
   let rgb
   if(ext==='z64'){
    const v=word(offset+i*2)
    rgb=[v>>11,v>>6&31,v>>1&31].map(c=>Math.round(c*255/31))
   }else if(ext==='sfc'){
    let c=0
    for(let k=0;k<4;k++)c|=(rom[offset+(i>>3)*2+(k>>1)*16+(k&1)]>>(7-i%8)&1)<<k
    rgb=colors[c]
   }else rgb=colors[rom[offset+(i>>1)]>>(i%2?0:4)&15]
   pixels.set(rgb,4*i);pixels[4*i+3]=255
  }
  return pixels
 }
 function blit(address){for(let i=0;i<896;i++)screen[i]=word(address+i*2)}
 function snes(){
  let a=0,x=0,c=0,pc=0x1ac
  const w=()=>{pc+=2;return word(pc-2)},m=()=>mem[rom[pc++]>>1]
  for(let guard=0;guard<150000;guard++){
   const op=rom[pc++]
   switch(op){
    case 0xa5:a=m();break
    case 0xa9:a=w();break
    case 0x85:mem[rom[pc++]>>1]=a;break
    case 0x18:case 0x38:break
    case 0x65:a+=m();break
    case 0x69:a+=w();break
    case 0xe5:a-=m();break
    case 0xe9:a-=w();break
    case 0x25:a&=m();break
    case 0x29:a&=w();break
    case 0x05:a|=m();break
    case 0x09:a|=w();break
    case 0x45:a^=m();break
    case 0x49:a^=w();break
    case 0xc5:c=a-m();break
    case 0xc9:c=a-w();break
    case 0x0a:a<<=1;break
    case 0x4a:a>>>=1;break
    case 0xaa:x=a;break
    case 0x9d:screen[(w()+x-4096)>>1]=a;break
    case 0xbd:a=screen[(w()+x-4096)>>1];break
    case 0xa2:blit(w());pc+=9;break
    case 0x4c:pc=w()-32768;break
    case 0xf0:case 0xd0:case 0xb0:case 0x90:{
     const step=rom[pc++]
     if(op===0xf0?!c:op===0xd0?c:op===0xb0?c>=0:c<0)pc+=step
     break
    }
    case 0xe2:return
    default:throw Error('SNES instruction '+op.toString(16))
   }
   a&=65535
  }
  throw Error('SNES frame timeout')
 }
 function genesis(){
  let a=0,x=0,c=0,pc=0x4d0
  const w=()=>{pc+=2;return word(pc-2)},m=()=>mem[w()>>1]
  for(let guard=0;guard<100000;guard++){
   const op=w()
   if((op&0xf000)===0x6000){
    const offset=d.getInt16(pc)
    if(op===0x6000||op===0x6700&&!c||op===0x6600&&c||op===0x6500&&c<0||op===0x6400&&c>=0)pc+=offset
    else pc+=2
    if(pc<0x4d0)return
    continue
   }
   switch(op){
    case 0x303c:a=w();break
    case 0x302d:a=m();break
    case 0x3b40:mem[w()>>1]=a;break
    case 0x0640:a+=w();break
    case 0xd06d:a+=m();break
    case 0x0440:a-=w();break
    case 0x906d:a-=m();break
    case 0x0240:a&=w();break
    case 0xc06d:a&=m();break
    case 0x0040:a|=w();break
    case 0x806d:a|=m();break
    case 0x0a40:a^=w();break
    case 0x322d:a^=m();pc+=2;break
    case 0x0c40:c=a-w();break
    case 0xb06d:c=a-m();break
    case 0x3400:x=a;pc+=2;break
    case 0x3980:screen[x+((w()&255)>>1)]=a;break
    case 0x3034:a=screen[x+((w()&255)>>1)];break
    case 0x207c:blit(d.getUint32(pc));pc+=16;break
    default:
     if((op&0xf000)!==0xe000)throw Error('Genesis instruction '+op.toString(16))
     a=op&256?a<<((op>>9&7)||8):a>>>((op>>9&7)||8)
   }
   a&=65535
  }
  throw Error('Genesis frame timeout')
 }
 const r=new Uint32Array(32)
 function n64(){
  let pc=0x1254
  r.fill(0);r[16]=0x180000;r[17]=0x181000;r[18]=0xf400
  for(let guard=0;guard<200000;guard++){
   const v=d.getUint32(pc),op=v>>>26,s=v>>>21&31,t=v>>>16&31,rd=v>>>11&31,n=v&65535,imm=(v<<16)>>16
   pc+=4
   if(!v)continue
   if(v===0x96080002)return // AI cue dispatch at the draw boundary
   const addr=r[s]+imm
   switch(op){
    case 4:case 5:
     if((r[s]===r[t])===(op===4))pc+=imm*4
     break
    case 9:r[t]=addr;break
    case 12:r[t]=r[s]&n;break
    case 13:r[t]=r[s]|n;break
    case 35:r[t]=d.getUint32(addr+0xc00);break
    case 43:screen[(addr-0x181000)>>1]=r[t]>>>16;screen[((addr-0x181000)>>1)+1]=r[t];break
    case 37:r[t]=addr>=0x181000?screen[(addr-0x181000)>>1]:mem[(addr-0x180000)>>1];break
    case 41:if(addr>=0x181000)screen[(addr-0x181000)>>1]=r[t];else mem[(addr-0x180000)>>1]=r[t];break
    case 0:
     switch(v&63){
      case 0:r[rd]=r[t]<<(v>>6&31);break
      case 2:r[rd]=r[t]>>>(v>>6&31);break
      case 33:r[rd]=r[s]+r[t];break
      case 35:r[rd]=r[s]-r[t];break
      case 36:r[rd]=r[s]&r[t];break
      case 37:r[rd]=r[s]|r[t];break
      case 38:r[rd]=r[s]^r[t];break
      case 43:r[rd]=Number(r[s]<r[t]);break
      default:throw Error('N64 register instruction')
     }
     break
    default:throw Error('N64 instruction '+v.toString(16))
   }
  }
  throw Error('N64 frame timeout')
 }
 const frame={sfc:snes,md:genesis,z64:n64}[ext]
 function run(keys){mem[0]=keys;frame();return screen}
 function draw(image){
  for(let i=0;i<896;i++){
   const id=screen[i],tile=tiles[id]||(tiles[id]=decode(id))
   const start=(i>>5)*8192+(i&31)*32
   for(let j=0;j<8;j++)image.data.set(tile.subarray(32*j,32*j+32),start+j*1024)
  }
 }
 return {run,screen,mem,draw}
}
root.studioCartridge=cartridge
})(globalThis)
