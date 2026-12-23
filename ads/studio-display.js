const placement = document.querySelector('[data-studio-ad]');
const privacyButtons = document.querySelectorAll('[data-ad-privacy]');
const codes = new Set(['studio_content', 'arcade_catalog', 'arcade_play', 'websocket_lobby']);

if (placement && codes.has(placement.dataset.studioAd) && placement.parentElement.clientWidth >= 300) {
  const gpt = window.googletag ||= { cmd: [] };
  const cmp = window.googlefc ||= {};
  cmp.callbackQueue ||= [];
  const target = placement.querySelector('.studio-ad-slot');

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
}
