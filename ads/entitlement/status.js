import { createClient } from '@supabase/supabase-js';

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

async function mayShowAds() {
  try {
    const storedSession = localStorage.getItem(`sb-${project}-auth-token`);
    if (!storedSession) return true;
    const authOrigin = `https://${project}.supabase.co`;
    const client = createClient(authOrigin, publishableKey, {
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
  const showAds = await mayShowAds();
  window.parent.postMessage({ type: 'drunk-yeti:ad-entitlement', showAds }, parentOrigin);
}

void respond();
