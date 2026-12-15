const viewer = document.querySelector('#rom-viewer');
const clips = document.querySelectorAll('.rom-card video');
function stopOthers(active) {
  for (const clip of clips) if (clip !== active) clip.pause();
}
for (const clip of clips) clip.addEventListener('play', () => stopOthers(clip));
if (viewer.showModal) {
  for (const link of document.querySelectorAll('.rom-shots a')) {
    link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      stopOthers();
      const image = viewer.querySelector('img');
      image.src = link.href;
      image.alt = link.querySelector('img').alt;
      viewer.querySelector('p').textContent = image.alt;
      viewer.showModal();
    });
  }
  viewer.addEventListener('click', event => {
    if (event.target === viewer) viewer.close();
  });
}
