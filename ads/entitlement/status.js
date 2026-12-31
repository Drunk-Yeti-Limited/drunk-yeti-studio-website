const accountOrigin = 'https://www.drunkyetistudio.com';
const siteOrigins = new Set([
  accountOrigin,
  'https://drunkyetistudio.com',
  'https://arcade.drunkyetistudio.com',
  'https://drunkyeti-arcade.pages.dev',
  'https://ar3na.drunkyetistudio.com',
  'https://avalanca.drunkyetistudio.com',
  'https://arocketsintensity.drunkyetistudio.com',
  'https://xero.drunkyetistudio.com',
  'https://mosswake.drunkyetistudio.com',
]);
const project = 'rgafawpucqdhjrzodayl';
const publishableKey = 'sb_publishable_1cU8zRpm6Rcn5iWBs2bvgQ_Nrej-tsy';

const sessionKey = `sb-${project}-auth-token`;
let client;
async function mayShowAds() {
  try {
    const storedSession = localStorage.getItem(sessionKey);
    if (!storedSession) return true;
    const authOrigin = `https://${project}.supabase.co`;
    // Use the same pinned module as the arcade, only for signed-in players.
    client ??= (await import('/arcade/supabase-2.118.0.js')).createClient(authOrigin, publishableKey, {
      auth: {
        flowType: 'pkce',
        detectSessionInUrl: false,
        persistSession: true,
        autoRefreshToken: false,
      },
    });
    // getSession refreshes an expired browser session. The authenticated RPC
    // determines membership from the refreshed token on the server.
    const { data, error } = await client.auth.getSession();
    const accessToken = data?.session?.access_token;
    if (error || !accessToken) return false;

    const response = await fetch(`${authOrigin}/rest/v1/rpc/dy_subscription_status`, {
      method: 'POST',
      headers: {
        apikey: publishableKey,
        Authorization: `Bearer ${accessToken}`,
        'Content-Type': 'application/json',
      },
      body: '{}',
      cache: 'no-store',
      signal: AbortSignal.timeout(4000),
    });
    if (!response.ok) return false;
    return (await response.json())?.active === false;
  } catch {
    return false;
  }
}

async function respond() {
  if (location.origin !== accountOrigin || window.parent === window || !document.referrer) return;
  const parentOrigin = new URL(document.referrer).origin;
  if (!siteOrigins.has(parentOrigin)) return;
  // Only this origin can observe account changes made on the studio website.
  // Send a boolean only. A revoked visit must never be re-enabled by a late reply.
  let stopped = false, checking = false, timer;
  function send(showAds) {
    if (stopped) return;
    if (!showAds) {
      stopped = true;
      clearTimeout(timer);
    }
    window.parent.postMessage({ type: 'drunk-yeti:ad-entitlement', showAds }, parentOrigin);
  }
  async function check() {
    if (stopped || checking) return;
    checking = true;
    clearTimeout(timer);
    timer = setTimeout(() => send(false), 7500);
    const allowed = await mayShowAds();
    clearTimeout(timer);
    checking = false;
    if (stopped) return;
    send(allowed);
    // A pass can change on the server without a sign-in or a storage event.
    if (allowed && client && !document.hidden) timer = setTimeout(check, 60000);
  }
  window.addEventListener('storage', event => {
    if (event.key === null || event.key === sessionKey) send(false);
  });
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden) void check();
  });
  window.addEventListener('pageshow', event => { if (event.persisted) void check(); });
  await check();
}

void respond();
