export const isRetro = g => /Genesis|Retro|Game Boy|NES|N64/.test(g.edition);
export const onPhone = (nav, coarse) => !!(nav.userAgentData?.mobile || /Android|iPhone|iPad|iPod|Mobile/i.test(nav.userAgent) ||
  (nav.platform === 'MacIntel' && nav.maxTouchPoints > 1) || coarse);
export const compatible = (game, mobile) => (mobile ? game.mobile : game.desktop) === true;
export const fold = s => s.normalize('NFD').replace(/[\u0300-\u036f'’]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
const words=s=>fold(s).replace(/\bar3na\b/g,'arena').replace(/\bclay karts?\b/g,'klay kart')
  .replace(/\bweb sockets?\b|\bwebsockets\b/g,'websocket').replace(/\bgameboy\b/g,'game boy');
const topics={
  'klay-karts':'racing racer kart driving',
  'yeti-brawl':'fighting fighter brawler retro',
  'sixfold-klondike':'solitaire patience',
  'sixfold-genesis':'solitaire patience',
  'flipper-riot':'pinball',
  'avalanca':'skiing snow downhill',
  'snowlight':'snowboarding downhill',
  'ar3na':'pvp brawler',
  'mosswake':'building gathering',
  'a-rockets-intensity-arena':'spaceship split screen',
  'a-rockets-intensity':'spaceship',
  'xero':'zero',
  'xero-endless-city-retro':'zero'
};
const couch=new Set(['block-battler','ar3na-foosball-circuit','rubberband-frenzy','chainfall',
  'cornerfall-chaos-circuit','flipper-riot','splinter-fuse-break-the-plan','nexus-wars','a-rockets-intensity-arena']);
export const localMultiplayer=g=>couch.has(g.id);
export const editionMatches=(g,edition)=>!edition || g.edition===edition ||
  (edition==='Retro 3D' && /Retro 3D|Ice Ring 3D/.test(g.edition));
export function pickNext(matches,mine,random=Math.random) {
  const unplayed=matches.filter(g=>!mine[g.id]?.plays);
  if(unplayed.length) return unplayed[Math.floor(random()*unplayed.length)];
  if(matches.length<2)return matches[0];
  const byDate=matches.slice().sort((a,b)=>Date.parse(mine[a.id].last_played)-Date.parse(mine[b.id].last_played));
  return byDate[Math.floor(random()*(byDate.length-1))];
}
// The studio and approved creator editions ship the same Mothlight WASM.
// Keep both URLs and their library records intact. Never merge games by title.
const mothStudio='mothlight-commons';
const mothCreator='creator-0282a157-e5b2-47e7-947c-87c4ba3cb95c';
export function reportingId(game) {
  if(!game)return;
  const id=game.id===mothStudio?mothCreator:game.id;
  return id.startsWith('creator-')?'creator-'+id.slice(8).replaceAll('-',''):id;
}
export function selectGames(games, mobile, {category='', search='', view='', order='', touch=false, fresh=false, edition='', local=false}, mine={}, votes={}) {
  const terms = words(search).split(' ');
  const matches = games.filter(g => {
    if (!compatible(g,mobile) || (touch && !compatible(g,true))) return false;
    if (!editionMatches(g,edition) || (local && !localMultiplayer(g))) return false;
    const row = mine[g.id];
    if(fresh && row?.plays)return false;
    if(fresh && (g.id===mothStudio || g.id===mothCreator) && (mine[mothStudio]?.plays || mine[mothCreator]?.plays))return false;
    if (view==='favorites' && !row?.favorite || view==='liked' && !row?.liked ||
      view==='recent' && !row?.plays || view==='rated' && !row?.rating) return false;
    if (category && category!=='All' && category!==g.genre && category!==g.edition &&
        !(category==='Retro' && isRetro(g))) return false;
    const hay = words([g.title,g.id,g.genre,g.edition,g.credit,g.about,g.mode,localMultiplayer(g)?'local multiplayer couch co op two players':'',topics[g.id],g.mobile?'touch mobile phone tablet':'',
      g.desktop?'desktop':'',g.edition==='Online'?'multiplayer websocket':'',isRetro(g)?'retro':''].join(' '));
    return terms.every(t=>hay.includes(t));
  });
  const studio=matches.findIndex(g=>g.id===mothStudio);
  const creator=matches.findIndex(g=>g.id===mothCreator);
  if(studio!==-1 && creator!==-1) {
    // A saved legacy entry must still open the version the player recognizes.
    const a=mine[mothStudio]||{},b=mine[mothCreator]||{};
    const preferCreator=view!=='recent' && !!a.favorite!==!!b.favorite ? !!b.favorite :
      (Date.parse(b.last_played)||0)>(Date.parse(a.last_played)||0);
    matches.splice(preferCreator?studio:creator,1);
  }
  const score = g => ({
    recent: Date.parse(mine[g.id]?.last_played)||0,
    likes: votes[g.id]?.likes||0,
    rating: votes[g.id]?.average||0,
    time: mine[g.id]?.seconds||0,
    personal: mine[g.id]?.rating||0,
    plays: mine[g.id]?.plays||0
  })[order]||0;
  return matches.sort((a,b)=>order==='az'?a.title.localeCompare(b.title):score(b)-score(a));
}
export function publicGame(row) {
  if (!/^creator-[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$/.test(row?.slug)) return;
  if (row.desktop!==true && row.mobile!==true) return;
  let u;
  try { u = new URL(row.play_url); } catch { return; }
  if(u.protocol!=='https:' || u.username || u.password || !row.creator_credit || !row.title) return;
  return {id:row.slug,title:row.title,edition:'Community',genre:'Community',credit:row.creator_credit,
    src:u.href,about:row.summary,desktop:row.desktop===true,mobile:row.mobile===true,community:true};
}
export function duration(sec) {
  return sec>=3600 ? Math.floor(sec/3600)+'h '+Math.floor(sec%3600/60)+'m' :
    sec>=60 ? Math.floor(sec/60)+'m '+Math.floor(sec%60)+'s' : Math.floor(sec||0)+'s';
}
export function guestChange(row={},action,value,run,now=new Date()) {
  const data={...row};
  if (action==='play' && run && data.run!==run) {
    data.plays=(data.plays||0)+1; data.last_played=now.toISOString();data.run=run;data.elapsed=0;
  } else if(action==='time' && data.run===run && value>data.elapsed) {
    data.seconds=(data.seconds||0)+value-data.elapsed; data.elapsed=value;
  } else if (['favorite','liked'].includes(action)) data[action]=!!value;
  else if(action==='rating' && Number.isInteger(value) && value>=0 && value<=5) data.rating=value;
  return data;
}
