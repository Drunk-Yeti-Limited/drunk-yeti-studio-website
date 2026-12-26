import { guestChange, publicGame } from './core.js?v=10';
const project='rgafawpucqdhjrzodayl';
const base='https://'+project+'.supabase.co';
const apiKey='sb_publishable_1cU8zRpm6Rcn5iWBs2bvgQ_Nrej-tsy';
const guestKey='dy.arcade.guest.1';
const authKey='sb-'+project+'-auth-token';
export const state={mine:{},votes:{},member:false,persistent:true};
let client, userId;
export async function studioClient() {
  const {createClient}=await import('./supabase-2.118.0.js');
  return createClient(base,apiKey,{auth:{flowType:'pkce',detectSessionInUrl:false,persistSession:true}});
}
function localData() {
  try {
    const data=JSON.parse(localStorage.getItem(guestKey)||'{}');
    if (data && typeof data==='object' && !Array.isArray(data)) return data;
  } catch {state.persistent=false;}
  return {};
}
async function rpc(name,payload={}) {
  const response=await fetch(base+'/rest/v1/rpc/'+name,{method:'POST',headers:{apikey:apiKey,'Content-Type':'application/json'},
    credentials:'omit',body:JSON.stringify(payload),cache:'no-store',signal:AbortSignal.timeout(7000)});
  if(!response.ok)throw Error('Service unavailable');
  return response.json();
}
export async function community(slug=null) {
  return (await rpc('dy_arcade_catalog',{p_slug:slug??'@devices'})).map(publicGame).filter(Boolean);
}
export async function loadVotes(){state.votes=await rpc('dy_arcade_votes');}
async function sync(p_op,p_game=null,p_value=null,p_run=null) {
  const session=await client.auth.getSession();
  if(!userId || userId!==session.data.session?.user.id)throw Error('Account changed');
  const {data,error}=await client.rpc('dy_arcade_library',{p_op,p_game,p_value,p_run}).abortSignal(AbortSignal.timeout(7000));
  if(error)throw error;
  return data;
}
export async function initialize() {
  try {
    state.guestMode=sessionStorage.getItem('dy.arcade.mode')==='guest';
    state.signed=!!localStorage.getItem(authKey);
    if(state.signed && !state.guestMode){
      client=await studioClient();
      const session=await client.auth.getSession();
      userId=session.data.session?.user.id;
      if(userId){
        const data=await sync('read');
        state.mine=data;state.member=true;
        client.auth.onAuthStateChange((event,session)=>{
          if(userId!==session?.user.id)location.reload();
        });
        return;
      }
    }
  }catch(error){
    state.unavailable=true;
    state.paused=['account_suspended','account_deletion_pending','account_deleted'].includes(error?.message);
  }
  state.mine=localData();
}
window.addEventListener('storage',event=>{
  if(event.key===authKey){
    let next;
    try{next=JSON.parse(event.newValue)?.user?.id;}catch{}
    if(!state.guestMode && next!==userId)location.reload();
  } else if(!state.member && state.persistent && (event.key===guestKey || event.key===null)) {
    state.mine=localData();document.dispatchEvent(new Event('libraryupdate'));
  }
});
let chain=Promise.resolve();
export function change(action,id=null,value=null,run=null) {
  const result=chain.then(async()=>{
    if(state.member){
      const data=await sync(action,id,value,run);
      if(action==='clear') state.mine={};
      else if(data) state.mine[id]=data;
    }else{
      if(state.persistent)state.mine=localData();
      if(action==='clear')state.mine={};
      else state.mine[id]=guestChange(state.mine[id],action,value,run);
      try {localStorage.setItem(guestKey,JSON.stringify(state.mine));}
      catch{state.persistent=false;}
    }
  });
  chain=result.catch(()=>{});
  return result;
}
