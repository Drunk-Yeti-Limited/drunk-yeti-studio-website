import { studioClient, state, loadVotes } from '../store.js?v=10';

const $ = selector => document.querySelector(selector);
const login = $('#login-options');
const portal = $('#portal');
const send = $('#send');
const queue = $('#submissions');
const status = $('#status');
const labels = {received:'Received', changes_requested:'Changes requested', approved:'Approved', declined:'Declined'};
let account;
let client;
let access;
let generation = 0;
let pending = false;
let rows = [];

function node(tag, text, cls) {
  const el = document.createElement(tag);
  if (text) el.textContent = text;
  if (cls) el.className = cls;
  return el;
}

function message(text, error = false) {
  status.textContent = text;
  status.classList.toggle('error', error);
  if (text) status.focus();
}

function clearSession() {
  generation++;
  access = null;
  rows = [];
  closeReviewPreviews();
  queue.replaceChildren();
  $('#signed-actions').hidden = true;
  $('#shown').textContent = '';
  $('#lookup').value = $('#stage').value = '';
  clearBench();
  send.reset();
  portal.hidden = true;
  login.hidden = false;
}

async function call(action, input = {}) {
  const {data, error} = await client.rpc('dy_creator_portal', {p_action:action, p_input:input});
  if (error) throw new Error(error.message);
  return data;
}

function bind(form, handle) {
  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (pending) return;
    pending = true;
    const submit = form.querySelector('button[type=submit]');
    const active = generation;
    submit.disabled = true;
    form.setAttribute('aria-busy','true');
    message('');
    try {
      await handle(Object.fromEntries(new FormData(form)));
    } catch (error) {
      if (active === generation) message(error.message || 'Unable to complete the request. Please try again.', true);
    } finally {
      form.removeAttribute('aria-busy');
      submit.disabled = false;
      pending = false;
    }
  });
}

function gameLink(value) {
  let url;
  try { url = new URL(value); } catch {}
  if (!url || url.protocol !== 'https:' || url.username || url.password || url.href.length > 500) {
    throw new Error('Enter a public HTTPS play link of up to 500 characters without a username or password.');
  }
  return url.href;
}


// A build is requested only after the user explicitly opens a preview.
// No studio credentials, referrer, permission choices or RPCs are sent to that game.
function preview(container, { url, title, desktop = true, touch = true }, close) {
  const frame = node('iframe');
  frame.title = 'Arcade preview of ' + (title || 'your game');
  frame.setAttribute('sandbox','allow-scripts allow-pointer-lock');
  frame.allow = 'fullscreen; gamepad';
  frame.referrerPolicy = 'no-referrer';
  frame.src = gameLink(url);
  const controls = node('div','','tools');
  const dims = node('p','','size');
  const sizes = [];
  if (touch) sizes.push(['Small phone','320px'],['Phone','390px'],['Landscape','844px'],['Tablet','768px']);
  if (desktop) sizes.push(['Desktop','100%']);
  const choose = option => {
    frame.dataset.width = option.dataset.size;
    for (const btn of controls.querySelectorAll('[data-size]')) {
      btn.setAttribute('aria-pressed',String(btn===option));
    }
  };
  for (const [label,size] of sizes) {
    const option = node('button', label);
    option.type = 'button';
    option.dataset.size = size;
    option.addEventListener('click', () => choose(option));
    controls.append(option);
  }
  choose(controls.querySelector('[data-size="390px"]') || controls.firstElementChild);
  const stop = node('button','Close preview');
  stop.type = 'button';
  stop.addEventListener('click',close);
  controls.append(stop);
  const help = node('p','Layouts fit the available space. Check touch on a real device. A blank frame can mean the host blocks embedding.');
  container.replaceChildren(controls,help,dims,frame);
  container.hidden = false;
  const observer = new ResizeObserver(() => {
    dims.textContent = frame.clientWidth + ' × ' + frame.clientHeight + ' px';
  });
  observer.observe(frame);
  container.tabIndex = -1;
  container.focus();
  return () => {
    observer.disconnect();
    container.replaceChildren();
    container.hidden = true;
  };
}
const bench = $('#try');
let stopBench = null;
function clearBench() {
  stopBench?.();
  stopBench = null;
  $('#preview-error').textContent = '';
}
bench.elements.build.addEventListener('input',clearBench);
bench.addEventListener('submit',event => {
  event.preventDefault();
  clearBench();
  try {
    const link = gameLink(bench.elements.build.value);
    const stage = $('#try-stage');
    stopBench = preview(stage, {url:link}, () => {
      clearBench();
      bench.elements.build.focus();
    });
    if (access?.developer) {
      const use = node('button','Use in submission');
      use.type = 'button';
      use.addEventListener('click',() => {
        if (send.elements.play_url.value !== link) {
          send.elements.play_url.value = link;
          send.elements.play_url.dispatchEvent(new Event('input'));
        }
        clearBench();
        send.elements.title.focus();
      });
      stage.querySelector('.tools').append(use);
    }
  } catch(error) { $('#preview-error').textContent = error.message; }
});

let stopTest;
function closeTest() { stopTest?.(); stopTest = null; }
$('#test-link').addEventListener('click', () => {
  closeTest();
  const fields = send.elements;
  if (!fields.play_url.reportValidity()) return;
  try {
    stopTest = preview($('#test-stage'), {
      url:fields.play_url.value, title:fields.title.value,
      desktop:fields.devices.value !== 'mobile',touch:fields.devices.value !== 'desktop'
    }, () => { closeTest(); $('#test-link').focus(); });
  } catch(error) { message(error.message,true); }
});
send.addEventListener('reset', closeTest);
send.elements.devices.addEventListener('change',closeTest);
send.elements.play_url.addEventListener('input', () => {
  closeTest();
  send.elements.permissions.checked = false;
  send.elements.can_publish.checked = false;
});

const previews = new Map();
function closeReviewPreviews() {
  for (const stop of previews.values()) stop();
  previews.clear();
}

function submitButton(label) {
  const btn = node('button',label);
  btn.type = 'submit';
  return btn;
}

function addReviewerControls(card, entry) {
  const test = node('button','Test in arcade sandbox','secondary');
  const stage = node('div');
  test.type = 'button';
  test.addEventListener('click', () => {
    const close = () => {
      previews.get(card)?.();
      previews.delete(card);
      test.hidden = false;
    };
    try {
      previews.set(card,preview(stage,{
        url:entry.play_url,title:entry.title,
        desktop:entry.desktop_supported !== false,
        touch:entry.touch_claimed || entry.desktop_supported === false
      }, () => { close(); test.focus(); }));
      test.hidden = true;
    } catch(error) { message(error.message,true); }
  });
  card.append(test, stage);

  const review = node('form');
  review.method = 'post';
  const decision = node('label','Decision');
  const choice = node('select');
  choice.name = 'status';
  choice.required = true;
  choice.append(new Option('Choose a decision',''));
  for (const value of ['changes_requested','approved','declined']) {
    choice.append(new Option(labels[value],value));
  }
  decision.append(choice);
  const feedback = node('label','Feedback for the creator');
  const comment = node('textarea');
  comment.name = 'feedback';
  comment.value = entry.feedback || '';
  comment.maxLength = 2000;
  feedback.append(comment);
  review.append(decision,feedback);
  if (entry.published_at) review.append(node('p','A new decision removes this game from the live arcade.'));
  review.append(submitButton('Save decision'));
  bind(review, async values => {
    if (entry.published_at && !confirm('Save this decision and remove the current public listing?')) return;
    await update('review', {...values, id:entry.id, previous_status:entry.status, previous_reviewed_at:entry.reviewed_at}, 'Decision saved.');
  });
  card.append(review);

  if (entry.status !== 'approved' || !(entry.can_publish && entry.summary && entry.creator_credit)) return;
  const publication = node('form');
  publication.method = 'post';
  const key = 'creator-' + entry.id.replaceAll('-', '');
  publication.append(node('p','Reporting ID ' + key));
  if (!entry.published_at) {
    const report = node('label','Enter the registered Ad Manager arcade_game value after testing in the sandbox');
    const registered = node('input');
    registered.name = 'registered_key';
    registered.required = true;
    registered.pattern = key;
    registered.autocomplete = 'off';
    report.append(registered);
    const mobile = node('label','Touch controls verified','check');
    const checkbox = node('input');
    checkbox.type = 'checkbox';
    checkbox.name = 'touch_verified';
    mobile.prepend(checkbox);
    checkbox.required = entry.desktop_supported === false;
    publication.append(report);
    if (entry.touch_claimed || checkbox.required) publication.append(mobile);
  }
  const action = entry.published_at ? 'Unpublish' : 'Publish to arcade';
  publication.append(submitButton(action));
  bind(publication, async values => {
    if (!confirm(action + ' — ' + entry.title + '?')) return;
    await update(entry.published_at ? 'unpublish' : 'publish', {
      id:entry.id, previous_reviewed_at:entry.reviewed_at,
      registered_key:values.registered_key, touch_verified:values.touch_verified === 'on'
    }, entry.published_at ? 'Removed from the arcade.' : 'Published to the arcade.');
  });
  card.append(publication);
}

function render() {
  closeReviewPreviews();
  queue.replaceChildren();
  $('.search-submissions').hidden = rows.length === 0;
  for (const entry of rows) {
    const card = node('article');
    card.append(node('h3',entry.title),
      node('span',entry.published_at ? 'Published' : labels[entry.status],'badge'));
    const date = new Date(entry.submitted_at);
    if (!isNaN(date)) card.append(node('p','Submitted ' + date.toLocaleDateString(undefined,{dateStyle:'medium'}),'fine'));
    if (entry.summary) card.append(node('p',entry.summary));
    if (entry.creator_credit) card.append(node('p','By ' + entry.creator_credit));
    if (entry.feedback) card.append(node('h4','Studio feedback'),node('p',entry.feedback));
    const phoneOnly = entry.desktop_supported === false;
    card.append(node('p','Requested devices · ' + (phoneOnly ? 'Mobile only' : entry.touch_claimed ? 'Desktop and mobile' : 'Desktop only')));
    const details = node('details');
    details.append(node('summary','Controls and permissions'),node('p',entry.controls),
      node('p',entry.touch_verified ? 'Touch verified' : entry.touch_claimed ? 'Touch support claimed' : 'Desktop controls'),
      node('p',entry.can_publish ? 'Permission to publish granted' : 'Private review only'));
    const links = node('div','','actions');
    try {
      const open = node('a','Open submitted build →');
      open.href = gameLink(entry.play_url);
      open.target = '_blank';
      open.rel = 'noopener noreferrer';
      links.append(open);
    } catch { links.append(node('p','This play link is invalid.')); }
    if (entry.published_at) {
      const play = node('a','Play in arcade →');
      const slug = 'creator-' + entry.id;
      play.href = '/arcade/?game=' + encodeURIComponent(slug);
      const votes = state.votes[slug];
      card.append(node('p','Live on ' + (phoneOnly ? 'mobile only' : entry.touch_verified ? 'desktop and mobile' : 'desktop only')));
      card.append(node('p','Ad reporting ID · creator-' + entry.id.replaceAll('-', '')));
      if (votes) card.append(node('p',votes.likes+' likes · '+(votes.count ? votes.average+' / 5 from '+votes.count+' ratings' : 'No ratings yet')));
      links.append(play);
    }
    card.append(details,links);
    if (access.reviewer) addReviewerControls(card,entry);
    queue.append(card);
  }
  filterRows();
}

function filterRows() {
  const term = $('#lookup').value.trim().toLowerCase();
  const stage = $('#stage').value;
  let count = 0;
  rows.forEach((entry,index) => {
    const match = (entry.title+' '+(entry.creator_credit || '')).toLowerCase().includes(term) &&
      (!stage || stage === entry.status || (stage === 'live' && entry.published_at));
    const card = queue.children[index];
    card.hidden = !match;
    if (match) count++;
    else if (previews.has(card)) {
      previews.get(card)();
      previews.delete(card);
      card.querySelector('button[type=button]').hidden = false;
    }
  });
  $('#shown').textContent = rows.length === 0 ? 'No submissions yet.' : count === 0 ? 'No matching submissions.' :
    'Showing ' + count + ' of ' + rows.length + (rows.length === 100 ? ' most recent submissions' : '');
}
$('#lookup').addEventListener('input',filterRows);
$('#stage').addEventListener('change',filterRows);

async function loadList() {
  const active = generation;
  const [entries] = await Promise.all([call('list'),loadVotes().catch(()=>{})]);
  if (active !== generation || !access) return;
  rows = entries;
  render();
}

async function update(action, input, done) {
  const active = generation;
  await call(action,input);
  if (active !== generation || !access) return;
  if (action === 'submit') {
    send.reset();
    $('#lookup').value = $('#stage').value = '';
  }
  message(done);
  try { await loadList(); }
  catch {
    if (active === generation) message(done + ' Could not refresh the list. Use Refresh to check the result.',true);
  }
}

$('#refresh').addEventListener('click', async event => {
  if (pending) return;
  const button = event.currentTarget;
  button.disabled = true;
  try { await loadList(); }
  catch { message('Could not refresh the list. Please try again.',true); }
  finally { button.disabled = false; }
});


bind(send, async values => {
  for (const key of ['title','controls','summary','creator_credit']) {
    values[key] = values[key].trim();
    if (!values[key]) throw new Error('Complete the game title, testing notes, description and credit.');
  }
  const {devices,...fields} = values;
  const label = {desktop:'Desktop only', mobile:'Mobile only',both:'Desktop and mobile'}[devices];
  await update('submit',{...fields,play_url:gameLink(values.play_url),
    controls:'[' + label + '] ' + fields.controls,desktop_supported:devices !== 'mobile',
    permissions:values.permissions === 'on',can_publish:values.can_publish === 'on',
    touch_claimed:devices !== 'desktop'
  },'Received. You can follow the review in your submissions.');
});

async function restoreSession() {
  const active = generation;
  try {
    const {data,error} = await client.auth.getSession();
    if (error) throw error;
    if (active !== generation) return;
    if (!data.session) { message(''); return; }
    account = data.session.user.id;
    const checks = await call('access');
    if (active !== generation) return;
    access = checks;
    send.hidden = !access.developer;
    $('#list-title').textContent = access.reviewer ? 'Review queue' : 'Your submissions';
    await loadList();
    if (active !== generation) return;
    login.hidden = true;
    portal.hidden = false;
    $('#signed-actions').hidden = false;
    message('');
  } catch (error) {
    if (active !== generation) return;
    // Portal errors must never log a player out of the studio account.
    clearSession();
    message(error.message === 'account_deletion_pending'
      ? 'Creator access is paused while account deletion is pending. Check your studio account for details.'
      : error.message === 'account_suspended' ? 'Creator access is unavailable for this account.'
      : 'The studio could not load submissions. Check your account or try again later.', true);
  }
}

async function start() {
  try {
    client = await studioClient();
    client.auth.onAuthStateChange((event,session) => {
      const next = session?.user.id;
      if (event === 'INITIAL_SESSION') { account = next; return; }
      if (event === 'SIGNED_OUT') { account = undefined; clearSession(); message('Signed out.'); }
      else if (event === 'SIGNED_IN' && next !== account) {
        account = next;
        clearSession();
        setTimeout(restoreSession,0);
      }
    });
    await restoreSession();
  } catch {
    message('Your studio account is unavailable. You can still preview a game or use standalone submissions.',true);
  }
}
start();
