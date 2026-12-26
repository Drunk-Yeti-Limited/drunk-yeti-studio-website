import {studioClient, state, loadVotes} from '../store.js';
const authClient=await studioClient();
const portal = document.querySelector('#portal');
const sendForm = document.querySelector('#send');
const list = document.querySelector('#submissions');
const status = document.querySelector('#status');
const labels = { received: 'Received', changes_requested: 'Changes requested', approved: 'Approved', declined: 'Declined' };
const loginOptions = document.querySelector('#login-options');
let access = null;

async function call(action, input = {}) {
  const { data, error } = await authClient.rpc('dy_creator_portal', { p_action: action, p_input: input });
  if (error) throw new Error(error.message);
  return data;
}

function resetSession() {
  access = null;
  list.replaceChildren();
  sendForm.reset();
  portal.hidden = true;
  loginOptions.hidden = false;
}

function run(form, handler) {
  form.addEventListener('submit', async event => {
    event.preventDefault();
    const button = form.querySelector('button');
    button.disabled = true;
    status.textContent = '';
    try { await handler(Object.fromEntries(new FormData(form))); }
    catch (error) { status.textContent = error.message; status.scrollIntoView({block:'center'}); }
    finally { button.disabled = false; }
  });
}

function element(tag, text) {
  const node = document.createElement(tag);
  node.textContent = text;
  return node;
}

async function loadList() {
  const rows = await call('list');
  list.replaceChildren();
  if (rows.length === 0) list.append(element('p', 'No submissions yet.'));
  for (const entry of rows) {
    const card = element('article', '');
    card.append(element('h3', entry.title), element('p', labels[entry.status]), element('p', entry.controls));
    const phoneOnly=entry.desktop_supported===false;
    card.append(element('p','Device request · '+(phoneOnly?'Mobile only':entry.touch_claimed?'Desktop and mobile':'Desktop only')));
    const url = new URL(entry.play_url);
    if (url.protocol === 'https:' && !url.username && !url.password) {
      const link = element('a', 'Open submitted game');
      link.href = url.href;
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
      card.append(link);
    }
    if (entry.summary) card.append(element('p', entry.summary));
    if (entry.creator_credit) card.append(element('p', 'Credit: ' + entry.creator_credit));
    if (entry.published_at) {
      const live = element('a', 'Play in the arcade');
      const slug='creator-'+entry.id;
      live.href='/arcade/?game='+slug;
      const v=state.votes[slug];
      card.append(element('p', 'Published · '+(phoneOnly?'Mobile only':entry.touch_verified?'Desktop and mobile':'Desktop only')));
      card.append(element('p', 'Ad reporting ID · '+slug));
      if (v) card.append(element('p', v.likes+' likes · '+(v.count?v.average+' / 5 from '+v.count+' ratings':'No ratings yet')));
      card.append(live);
    }
    if (entry.feedback) card.append(element('p', 'Studio feedback: ' + entry.feedback));
    if (access.reviewer) {
      const form = element('form', '');
      const choice = element('select', '');
      choice.name = 'status';
      for (const value of ['changes_requested', 'approved', 'declined']) {
        const option = element('option', labels[value]);
        option.value = value;
        choice.append(option);
      }
      const decision = element('label', 'Decision');
      decision.append(choice);
      const feedback = element('label', 'Creator-facing feedback');
      const textarea = element('textarea', '');
      textarea.name = 'feedback';
      textarea.maxLength = 2000;
      feedback.append(textarea);
      form.append(decision, feedback, element('button', 'Save decision'));
      run(form, async values => {
        await call('review', { ...values, id: entry.id, previous_status: entry.status, previous_reviewed_at: entry.reviewed_at });
        status.textContent = 'Decision saved.';
        await loadList();
      });
      const preview = element('button', 'Test in arcade sandbox');
      preview.type = 'button';
      preview.addEventListener('click', () => {
        const frame = element('iframe', '');
        frame.title = entry.title;
        frame.setAttribute('sandbox', 'allow-scripts allow-pointer-lock');
        frame.allow = 'fullscreen; gamepad';
        frame.referrerPolicy = 'no-referrer';
        frame.src = url.href;
        const group=element('div','');
        group.className='tools';
        for (const [label,size] of [['Phone','390px'],['Tablet','768px'],['Desktop','100%']]) {
          const resize=element('button',label);
          resize.type='button';
          resize.onclick=()=>frame.setAttribute('data-width',size);
          group.append(resize);
        }
        const stop=element('button','Close game');
        stop.type='button';
        stop.onclick=()=>{group.remove();frame.replaceWith(preview);};
        group.append(stop);
        preview.replaceWith(group,frame);
      });
      card.append(preview, form);
      if (entry.status === 'approved' && entry.can_publish && entry.summary && entry.creator_credit) {
        const publication = element('form', '');
        const key = 'creator-' + entry.id;
        publication.append(element('p', 'Reporting ID: ' + key));
        if (!entry.published_at) {
          const report = element('label', 'Enter the registered Ad Manager arcade_game value after testing in the arcade sandbox');
          const registered = element('input', '');
          registered.name = 'registered_key';
          registered.required = true;
          registered.pattern = key;
          report.append(registered);
          const mobile = element('label', ' Touch controls verified');
          mobile.className = 'check';
          const checkbox = element('input', '');
          checkbox.type = 'checkbox';
          checkbox.name = 'touch_verified';
          checkbox.required = phoneOnly;
          mobile.prepend(checkbox);
          publication.append(report, mobile);
        }
        publication.append(element('button', entry.published_at ? 'Unpublish' : 'Publish to arcade'));
        run(publication, async values => {
          await call(entry.published_at ? 'unpublish' : 'publish', {
            id: entry.id, previous_reviewed_at: entry.reviewed_at,
            registered_key: values.registered_key, touch_verified: values.touch_verified === 'on'
          });
          status.textContent = entry.published_at ? 'Removed from the arcade.' : 'Published to the arcade.';
          await loadList();
        });
        card.append(publication);
      }
    }
    list.append(card);
  }
}

async function openPortal() {
  try {
    access = await call('access');
    sendForm.hidden = !access.developer;
    document.querySelector('#list-title').textContent = access.reviewer ? 'Review queue' : 'Your submissions';
    await loadVotes().catch(()=>{});
    await loadList();
    loginOptions.hidden = true;
    portal.hidden = false;
    status.textContent = 'Signed in.';
  } catch (error) {
    // An arcade access error must leave the studio account session intact.
    resetSession();
    throw error;
  }
}

async function restoreSession() {
  try {
    const { data, error } = await authClient.auth.getSession();
    if (error) throw error;
    if (data.session) await openPortal();
    else status.textContent = "";
  } catch (error) {
    status.textContent = error.message==='account_deletion_pending'
      ? 'Creator access is paused while account deletion is pending. Check your studio account for details.'
      : error.message==='account_suspended' ? 'Creator access is unavailable for this account.'
      : 'The studio could not load your submissions. Check your account or try again later.';
  }
}

run(sendForm, async values => {
  const url = new URL(values.play_url);
  if (url.protocol !== 'https:' || url.username || url.password) throw new Error('Enter a public HTTPS play link.');
  const {devices,...fields}=values;
  const controls=({'desktop':'[Desktop only] ','mobile':'[Mobile only] ','both':'[Desktop and mobile] '})[devices]+values.controls.trim();
  if(!values.controls.trim())throw Error('Enter the game controls.');
  await call('submit', { ...fields, controls, desktop_supported: devices!=='mobile', play_url: url.href, permissions: values.permissions === 'on', can_publish: values.can_publish === 'on', touch_claimed: devices!=='desktop' });
  sendForm.reset();
  status.textContent = 'Received. The review status will appear below.';
  await loadList();
});

authClient.auth.onAuthStateChange(event=>{
  if(event==='SIGNED_OUT'){resetSession();status.textContent='Signed out.';}
});
restoreSession();
