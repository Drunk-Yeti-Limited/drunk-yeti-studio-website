const placement = document.querySelector('[data-studio-ad]');
const privacyButtons = document.querySelectorAll('[data-ad-privacy]');
const codes = new Set(['studio_content', 'arcade_catalog', 'arcade_play', 'websocket_lobby']);

if (placement && codes.has(placement.dataset.studioAd)) {
  const gpt = window.googletag ||= { cmd: [] };
  const cmp = window.googlefc ||= {};
  cmp.callbackQueue ||= [];
  const target = placement.querySelector('.studio-ad-slot');
  let permitted = false;
  let slot;
  let requested = false;

  function requestAd() {
    if (!permitted || !slot || requested || placement.parentElement.clientWidth < 300) return;
    requested = true;
    placement.hidden = false;
    gpt.pubads().refresh([slot]);
  }

  function updatePermission(value) {
    permitted = value;
    if (!value) placement.hidden = true;
    else gpt.cmd.push(requestAd);
  }

  cmp.callbackQueue.push({
    CONSENT_API_READY() {
      if (typeof cmp.showRevocationMessage !== 'function') return;
      for (const button of privacyButtons) {
        button.hidden = false;
        button.addEventListener('click', () => {
          updatePermission(false);
          cmp.callbackQueue.push(cmp.showRevocationMessage);
        });
      }
    },
    CONSENT_DATA_READY() {
      if (typeof window.__tcfapi !== 'function') return;
      window.__tcfapi('addEventListener', 2.2, (data, success) => {
        if (!success || !data) return;
        if (data.gdprApplies === false) updatePermission(true);
        else if (['tcloaded', 'useractioncomplete'].includes(data.eventStatus)) {
          updatePermission(data.purpose?.consents?.[1] === true);
        }
      });
    },
    CONSENT_MODE_DATA_READY() {
      const value = cmp.getGoogleConsentModeValues?.().adStoragePurposeConsentStatus;
      const statuses = cmp.ConsentModePurposeStatusEnum;
      if (!statuses) return;
      if (value === (statuses.NOT_APPLICABLE ?? statuses.CONSENT_MODE_PURPOSE_STATUS_NOT_APPLICABLE) && value !== undefined) updatePermission(true);
      else if (value === (statuses.DENIED ?? statuses.CONSENT_MODE_PURPOSE_STATUS_DENIED) && value !== undefined) updatePermission(false);
    },
  });

  gpt.cmd.push(() => {
    gpt.setConfig({ disableInitialLoad: true, collapseDiv: 'BEFORE_FETCH', safeFrame: { forceSafeFrame: true } });
    const ads = gpt.pubads();
    ads.setPrivacySettings({ nonPersonalizedAds: true, restrictDataProcessing: true });
    slot = gpt.defineSlot(`/23415879812/${placement.dataset.studioAd}`, [300, 250], target.id)?.addService(ads);
    if (!slot) return;
    ads.addEventListener('slotRenderEnded', event => {
      if (event.slot === slot) placement.hidden = event.isEmpty || !permitted;
    });
    gpt.enableServices();
    gpt.display(target.id);
    requestAd();
  });

  const script = document.createElement('script');
  script.async = true;
  script.crossOrigin = 'anonymous';
  script.src = 'https://securepubads.g.doubleclick.net/tag/js/gpt.js';
  document.head.appendChild(script);
}
