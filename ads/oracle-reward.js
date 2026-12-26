const offer = document.querySelector('[data-oracle-reward]');

if (offer) {
  const load = offer.querySelector('[data-load-reward]');
  const watch = offer.querySelector('[data-watch-reward]');
  const cancel = offer.querySelector('[data-cancel-reward]');
  const message = offer.querySelector('[role="status"]');
  const unit = '/23415879812/oracle_games_rewarded';
  let started = false;
  let attempt = 0;
  let finishOffer;
  let readinessTimer;

  function report(text) {
    message.textContent = text;
  }

  function requestReward(tag) {
    if (!started) return;
    const slot = tag.defineOutOfPageSlot(unit, tag.enums.OutOfPageFormat.REWARDED);
    if (!slot) {
      finishOffer('Rewards are unavailable on this device.');
      return;
    }

    const service = tag.pubads();
    slot.addService(service);
    if (/^[a-z0-9-]{1,48}$/.test(offer.dataset.gameId || '')) {
      slot.setConfig({ targeting: { arcade_game: offer.dataset.gameId } });
    }

    let granted = false;
    let shown = false;
    const listeners = {
      rewardedSlotReady(event) {
        if (event.slot !== slot || !started || shown) return;
        clearTimeout(readinessTimer);
        watch.hidden = false;
        watch.onclick = () => {
          watch.hidden = true;
          cancel.hidden = true;
          shown = event.makeRewardedVisible();
          if (!shown) finishOffer('The ad could not open. You can keep playing.');
        };
        report('An ad is ready. Watch it to unlock the Aurora frame for this visit.');
      },
      rewardedSlotGranted(event) {
        if (event.slot !== slot || !started || !shown || granted) return;
        granted = true;
        document.body.classList.add('aurora-frame');
        report('Aurora frame unlocked for this visit.');
      },
      rewardedSlotClosed(event) {
        if (event.slot !== slot) return;
        finishOffer(granted ? 'Aurora frame unlocked for this visit.' : 'The ad closed before a reward was earned.');
      },
      slotRenderEnded(event) {
        if (event.slot === slot && event.isEmpty) finishOffer('No reward ad is available right now.');
      },
    };

    for (const [name, listener] of Object.entries(listeners)) {
      service.addEventListener(name, listener);
    }

    const waiting = finishOffer;
    finishOffer = (text) => {
      for (const [name, listener] of Object.entries(listeners)) {
        service.removeEventListener(name, listener);
      }
      tag.destroySlots([slot]);
      waiting(text);
    };
    tag.display(slot);
  }

  load.addEventListener('click', () => {
    if (started || document.documentElement.dataset.studioAds !== 'allowed') return;
    const tag = window.googletag;
    if (!tag) return;
    started = true;
    const request = ++attempt;
    load.disabled = true;
    cancel.hidden = false;
    report('Checking for an ad…');
    readinessTimer = setTimeout(() => {
      finishOffer('No reward ad is available right now.');
    }, 12000);
    finishOffer = (text) => {
      clearTimeout(readinessTimer);
      started = false;
      watch.hidden = true;
      watch.onclick = null;
      cancel.hidden = true;
      load.disabled = document.body.classList.contains('aurora-frame');
      report(text);
    };
    tag.cmd.push(() => {
      if (!started || request !== attempt) return;
      try { requestReward(tag); }
      catch { finishOffer('Rewards are unavailable. You can keep playing.'); }
    });
  });

  cancel.addEventListener('click', () => {
    if (started) finishOffer('Reward offer dismissed.');
  });

  function showIfAllowed() {
    if (document.documentElement.dataset.studioAds === 'allowed') offer.hidden = false;
  }

  document.addEventListener('studio-ads-allowed', showIfAllowed, { once: true });
  document.addEventListener('studio-ads-stopped', () => {
    offer.hidden = true;
    if (started) finishOffer('Ad preferences changed.');
  });
  showIfAllowed();
}
