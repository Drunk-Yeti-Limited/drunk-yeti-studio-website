import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';

const origin = 'https://www.drunkyetistudio.com';
const source = readFileSync(new URL('../ads/entitlement/status.js', import.meta.url), 'utf8');
const browserClient = "import('/arcade/supabase-2.118.0.js')";
const settle = () => new Promise(resolve => setImmediate(resolve));

async function visit({stored = true, active = false, referrer = 'https://xero.drunkyetistudio.com/', blocked = false} = {}) {
  const events = {}, timers = new Map(), messages = [];
  let calls = 0;
  const parent = {postMessage(data, target) {
    assert.equal(target, new URL(referrer).origin);
    assert.deepEqual(Object.keys(data).sort(), ['showAds', 'type']);
    assert.equal(data.type, 'drunk-yeti:ad-entitlement');
    messages.push(data.showAds);
  }};
  const listen = (name, fn) => { events[name] = fn; };
  const api = {createClient: () => ({auth:{getSession: async () => ({
    data:{session:{access_token:'test-token'}}
  })}})};
  const ctx = {
    window: {parent, addEventListener:listen}, document: {referrer, hidden:false, addEventListener:listen},
    location:{origin}, URL, AbortSignal, api,
    localStorage:{getItem(){ if (blocked) throw Error('blocked'); return stored ? 'present' : null; }},
    setTimeout(fn, ms){timers.set(ms, fn);return ms;}, clearTimeout(ms){timers.delete(ms);},
    async fetch(url, opts){
      calls++;
      assert.ok(url.endsWith('/rpc/dy_subscription_status'));
      assert.equal(opts.headers.Authorization, 'Bearer test-token');
      return {ok:true,json:async()=>({active})};
    }
  };
  assert.ok(source.includes(browserClient));
  vm.runInNewContext(source.replace(browserClient, 'Promise.resolve(api)'), ctx);
  await settle();
  return {events, messages, timers, calls:()=>calls, activate(){active=true;}};
}

test('Guests get no account query and signing in on the studio immediately retires the visit', async()=>{
  const v=await visit({stored:false});
  assert.deepEqual(v.messages,[true]);
  assert.equal(v.calls(),0);
  v.events.storage({key:'dy.arcade.guest.1'});
  assert.deepEqual(v.messages,[true]);
  v.events.storage({key:'sb-rgafawpucqdhjrzodayl-auth-token'});
  v.events.visibilitychange();
  await settle();
  assert.deepEqual(v.messages,[true,false]);
});
test('Active or uncertain memberships stay ad-free and unknown origins receive no decision',async()=>{
  for(const opts of [{active:true},{active:null},{blocked:true}]) {
    const v=await visit(opts);
    assert.deepEqual(v.messages,[false]);
    assert.equal(v.timers.size,0);
  }
  const unrelated=await visit({referrer:'https://example.com/'});
  assert.deepEqual(unrelated.messages,[]);
  assert.equal(unrelated.calls(),0);
});
test('A server-side upgrade retires eligible ads on a timer, tab return or history restore', async()=>{
  for(const trigger of ['poll','visible','history']){
    const v=await visit();
    assert.deepEqual(v.messages,[true]);
    v.activate();
    if(trigger==='poll')v.timers.get(60000)();
    if(trigger==='visible')v.events.visibilitychange();
    if(trigger==='history')v.events.pageshow({persisted:true});
    await settle();
    assert.deepEqual(v.messages,[true,false]);
    assert.equal(v.calls(),2);
    assert.equal(v.timers.size,0);
  }
});
