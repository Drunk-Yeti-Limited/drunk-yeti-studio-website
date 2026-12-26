// Regenerate the public, non-personalized game index after editing games.js.
import {games} from './games.js';
import fs from 'node:fs';
const base='https://www.drunkyetistudio.com/arcade/';
const file=new URL('index.html',import.meta.url);
const original=fs.readFileSync(file,'utf8');
const esc=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('"','&quot;');
const path=g=>'?game='+encodeURIComponent(g.id);
const schema={'@context':'https://schema.org','@type':'CollectionPage',url:base,name:'Drunk Yeti Arcade',
  publisher:{'@type':'Organization',name:'Drunk Yeti Studio',url:'https://www.drunkyetistudio.com/'},
  mainEntity:{'@type':'ItemList',numberOfItems:games.length,itemListElement:games.map((g,i)=>({
    '@type':'ListItem',position:i+1,name:g.title,url:base+path(g)
  }))}};
const index=games.map(g=>'<li'+(g.mobile?'':' data-arcade-desktop')+'><a href="/arcade/'+path(g)+'">'+esc(g.title)+'</a> · '+esc(g.edition)+'</li>').join('\n');
const output=original.replace(/<!-- game index -->[^]*?<!-- end index -->/,'<!-- game index -->\n'+index+'\n<!-- end index -->')
 .replace(/<script id="catalog-schema" type="application\/ld\+json">[^]*?<\/script>/,'<script id="catalog-schema" type="application/ld+json">'+JSON.stringify(schema).replaceAll('<','\\u003c')+'</script>');
if(!output.includes(index))throw Error('Missing index placeholder');
if(process.argv.includes('--check')){if(output!==original)throw Error('Arcade index needs rebuilding');}
else fs.writeFileSync(file,output);
