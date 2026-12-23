const placement = document.querySelector('[data-studio-ad]');
const privacyButtons = document.querySelectorAll('[data-ad-privacy]');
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
  return /^[a-z0-9][a-z0-9-]{0,49}$/.test(pageGameId || '') ? pageGameId : undefined;
}

function checkAdEntitlement() {
  return new Promise(resolve => {
    const frame = document.createElement('iframe');
    frame.title = 'Ad entitlement';
    frame.hidden = true;
    frame.src = entitlementOrigin + '/ads/entitlement/';
    frame.referrerPolicy = 'origin';

    function finish(showAds) {
      clearTimeout(timer);
      window.removeEventListener('message', receive);
      frame.remove();
      resolve(showAds);
    }

    function receive(event) {
      if (event.origin !== entitlementOrigin || event.source !== frame.contentWindow) return;
      if (event.data?.type === 'drunk-yeti:ad-entitlement' && typeof event.data.showAds === 'boolean') {
        finish(event.data.showAds);
      }
    }

    const timer = setTimeout(() => finish(false), 8000);
    window.addEventListener('message', receive);
    document.body.appendChild(frame);
  });
}

async function startStudioAds() {
  if (!placement || !codes.has(placement.dataset.studioAd) || document.documentElement.clientWidth < 300 ||
      !placement.parentElement.getClientRects().length) return;
  const target = placement.querySelector('.studio-ad-slot');
  if (!target?.id || !await checkAdEntitlement()) return;
  const gpt = window.googletag ||= { cmd: [] };
  const cmp = window.googlefc ||= {};
  cmp.callbackQueue ||= [];
  cmp.callbackQueue.push({
    CONSENT_API_READY() {
      if (typeof cmp.showRevocationMessage !== 'function') return;
      for (const button of privacyButtons) {
        button.hidden = false;
        button.addEventListener('click', () => {
          placement.hidden = true;
          cmp.callbackQueue.push(cmp.showRevocationMessage);
        });
      }
    },
  });

  gpt.cmd.push(() => {
    gpt.setConfig({ safeFrame: { forceSafeFrame: true } });
    const ads = gpt.pubads();
    // GPT applies the published Google CMP's TCF signals to ad serving.
    ads.setPrivacySettings({ nonPersonalizedAds: true, restrictDataProcessing: true });
    const slot = gpt.defineSlot(`/23415879812/${placement.dataset.studioAd}`, [300, 250], target.id)?.addService(ads);
    if (!slot) return;
    const gameId = gameIdForPlacement(placement);
    if (gameId) slot.setConfig({ targeting: { arcade_game: gameId } });
    ads.addEventListener('slotRenderEnded', event => {
      if (event.slot !== slot) return;
      placement.hidden = event.isEmpty;
      placement.style.removeProperty('visibility');
    });
    gpt.enableServices();
    placement.style.visibility = 'hidden';
    placement.hidden = false;
    gpt.display(target.id);
  });

  const script = document.createElement('script');
  script.async = true;
  script.crossOrigin = 'anonymous';
  script.src = 'https://securepubads.g.doubleclick.net/tag/js/gpt.js';
  document.head.appendChild(script);
  document.documentElement.dataset.studioAds = 'allowed';
  document.dispatchEvent(new Event('studio-ads-allowed'));
}

void startStudioAds();
