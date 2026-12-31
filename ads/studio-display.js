const placement = document.querySelector('[data-studio-ad]');
const privacyButtons = document.querySelectorAll('[data-ad-privacy]');
const studioPromo = document.querySelector('[data-studio-promo]');
const codes = new Set(['studio_content', 'arcade_catalog', 'arcade_play', 'websocket_lobby']);

const entitlementOrigin = 'https://www.drunkyetistudio.com';
const gameHosts = {
  'ar3na.drunkyetistudio.com': 'ar3na',
  'avalanca.drunkyetistudio.com': 'avalanca',
  'arocketsintensity.drunkyetistudio.com': 'a-rockets-intensity-arena',
  'xero.drunkyetistudio.com': 'xero',
  'mosswake.drunkyetistudio.com': 'mosswake',
};

function gameIdForPlacement(placement) {
  if (placement.dataset.studioAd === 'websocket_lobby') return gameHosts[location.hostname];
  if (placement.dataset.studioAd !== 'arcade_play') return undefined;
  const pageGameId = placement.dataset.gameId || /^\/play\/([a-z0-9-]+)\/?$/.exec(location.pathname)?.[1];
  if (pageGameId === 'creator' || pageGameId?.startsWith('creator-')) {
    const creator = /^creator-([a-f0-9]{32}|[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12})$/.exec(pageGameId);
    return creator ? 'creator-' + creator[1].replaceAll('-', '') : undefined;
  }
  return /^[a-z0-9][a-z0-9-]{0,49}$/.test(pageGameId || '') ? pageGameId : undefined;
}

function checkAdEntitlement(onRevoke) {
  return new Promise(resolve => {
    const frame = document.createElement('iframe');
    frame.title = 'Ad entitlement';
    frame.hidden = true;
    frame.src = entitlementOrigin + '/ads/entitlement/?v=3';
    frame.referrerPolicy = 'origin';

    function close() {
      clearTimeout(timer);
      window.removeEventListener('message', receive);
      frame.remove();
      resolve(null);
    }

    function receive(event) {
      if (event.origin !== entitlementOrigin || event.source !== frame.contentWindow) return;
      if (event.data?.type === 'drunk-yeti:ad-entitlement' && typeof event.data.showAds === 'boolean') {
        clearTimeout(timer);
        if (!event.data.showAds) {
          close();
          onRevoke();
        } else {
          // Retain the first-party frame to hear about sign-in on another origin.
          resolve(close);
        }
      }
    }

    const timer = setTimeout(close, 8000);
    window.addEventListener('message', receive);
    document.body.appendChild(frame);
  });
}

async function startStudioAds() {
  if (window.top !== window.self || !placement || !codes.has(placement.dataset.studioAd) || document.documentElement.clientWidth < 300 ||
      !placement.parentElement.getClientRects().length) return;
  const target = placement.querySelector('.studio-ad-slot');
  const gameId = gameIdForPlacement(placement);
  if (!target?.id || (!gameId && ['arcade_play', 'websocket_lobby'].includes(placement.dataset.studioAd))) return;
  let stopped = false;
  let closeFrame, displaySlot;
  function stop() {
    if (stopped) return;
    stopped = true;
    closeFrame?.();
    placement.hidden = true;
    if (studioPromo) studioPromo.hidden = true;
    delete document.documentElement.dataset.studioAds;
    document.dispatchEvent(new Event('studio-ads-stopped'));
    if (displaySlot) window.googletag?.destroySlots?.([displaySlot]);
  }
  window.addEventListener('storage', event => {
    if (event.key === null || /^sb-.*-auth-token$/.test(event.key)) stop();
  });
  window.addEventListener('studio-ads-revoke', stop, { once: true });
  closeFrame = await checkAdEntitlement(stop);
  if (!closeFrame || stopped || !placement.parentElement.getClientRects().length) {
    closeFrame?.();
    return;
  }
  const gpt = window.googletag ||= { cmd: [] };
  const cmp = window.googlefc ||= {};
  cmp.callbackQueue ||= [];
  cmp.callbackQueue.push({
    CONSENT_API_READY() {
      if (typeof cmp.showRevocationMessage !== 'function') return;
      for (const button of privacyButtons) {
        button.hidden = false;
        button.addEventListener('click', () => {
          stop();
          cmp.callbackQueue.push(cmp.showRevocationMessage);
        });
      }
    },
  });

  gpt.cmd.push(() => {
    if (stopped || !placement.parentElement.getClientRects().length) return;
    gpt.setConfig({ safeFrame: { forceSafeFrame: true } });
    const ads = gpt.pubads();
    // GPT applies the published Google CMP's TCF signals to ad serving.
    ads.setPrivacySettings({ nonPersonalizedAds: true, restrictDataProcessing: true });
    const slot = gpt.defineSlot(`/23415879812/${placement.dataset.studioAd}`, [300, 250], target.id)?.addService(ads);
    if (!slot) return;
    displaySlot = slot;
    if (gameId) slot.setConfig({ targeting: { arcade_game: gameId } });
    ads.addEventListener('slotRenderEnded', event => {
      if (event.slot !== slot || stopped) return;
      placement.hidden = event.isEmpty;
      placement.style.removeProperty('visibility');
      // First-party membership information only after a confirmed empty response.
      if (studioPromo) studioPromo.hidden = event.isEmpty !== true;
    });
    gpt.enableServices();
    placement.style.visibility = 'hidden';
    placement.hidden = false;
    gpt.display(target.id);
    if (!stopped) {
      document.documentElement.dataset.studioAds = 'allowed';
      document.dispatchEvent(new Event('studio-ads-allowed'));
    }
  });

  const script = document.createElement('script');
  script.async = true;
  script.onerror = stop;
  script.crossOrigin = 'anonymous';
  script.src = 'https://securepubads.g.doubleclick.net/tag/js/gpt.js';
  document.head.appendChild(script);
}

void startStudioAds();
