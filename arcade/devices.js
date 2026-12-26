(() => {
  const coarse = matchMedia('(hover:none) and (pointer:coarse)');
  function apply() {
    const mobile = navigator.userAgentData?.mobile || /Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent) ||
      (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1) || coarse.matches;
    document.documentElement.toggleAttribute('data-dy-mobile',!!mobile);
  }
  apply();
  coarse.addEventListener('change', apply);
})();
