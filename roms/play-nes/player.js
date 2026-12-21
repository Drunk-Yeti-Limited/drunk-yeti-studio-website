// AR3NA Circuit uses the same cartridge file as the ROM library download.
// The emulator is JSNES 3.1.0, distributed under Apache 2.0. See vendor/jsnes-LICENSE.txt.
'use strict';
const el = id => document.getElementById(id);
const canvas = document.querySelector('canvas');
const notice = el('notice');
const pause = el('pause');
const sound = el('sound');
const full = el('full');
const pad = el('pad');
const controls = document.querySelectorAll('[data-key], [data-dir]');
const keys = {
  ArrowUp: 'UP', ArrowDown: 'DOWN', ArrowLeft: 'LEFT', ArrowRight: 'RIGHT',
  KeyW: 'UP', KeyS: 'DOWN', KeyA: 'LEFT', KeyD: 'RIGHT',
  KeyZ: 'A', KeyJ: 'A', KeyX: 'B', KeyK: 'B',
  ShiftLeft: 'SELECT', ShiftRight: 'SELECT', Enter: 'START', NumpadEnter: 'START'
};
const frameMs = 1000 / 60.0988;
let nes, context, frameImage, pixels, tickId;
let ready = false, paused = false, previous = 0, elapsed = 0;

// Buffer two short frames of audio ahead of playback. Never run the game
// clock from audio callbacks, so muting or losing audio cannot change its speed.
let audio, gain, muted = false, nextSample = 0, sampleCount = 0;
const sampleRate = 48000;
const left = new Float32Array(1024);
const right = new Float32Array(1024);
function enableAudio() {
  if (muted || sound.disabled) return;
  try {
    if (!audio) {
      audio = new AudioContext({ latencyHint: 'interactive' });
      gain = audio.createGain();
      gain.gain.value = 0.55;
      gain.connect(audio.destination);
    }
    if (audio.state !== 'running') audio.resume().catch(() => {});
  } catch {
    sound.disabled = true;
    sound.title = 'Sound unavailable';
  }
}
function sample(l, r) {
  if (sampleCount < left.length) {
    left[sampleCount] = l;
    right[sampleCount++] = r;
  }
}
function playAudio() {
  if (!sampleCount || !audio || muted || audio.state !== 'running') return;
  const now = audio.currentTime;
  if (nextSample < now || nextSample > now + 0.12) nextSample = now + 0.04;
  const buffer = audio.createBuffer(2, sampleCount, sampleRate);
  buffer.copyToChannel(left.subarray(0, sampleCount), 0);
  buffer.copyToChannel(right.subarray(0, sampleCount), 1);
  const source = audio.createBufferSource();
  source.buffer = buffer;
  source.connect(gain);
  source.start(nextSample);
  nextSample += buffer.duration;
}
sound.addEventListener('click', () => {
  muted = !muted;
  if (!muted) enableAudio();
  if (gain) gain.gain.value = muted || paused ? 0 : 0.55;
  sound.classList.toggle('muted', muted);
  sound.title = muted ? 'Unmute sound' : 'Mute sound';
  sound.setAttribute('aria-label', sound.title);
  sound.blur();
});

// Keep held inputs independent. A short tap must survive until a frame reads it.
const held = new Map();
const taps = new Set();
const active = new Set();
function press(source, buttons) {
  held.set(source, buttons);
  buttons.forEach(key => taps.add(key));
}
function updatePad() {
  const wanted = new Set(taps);
  taps.clear();
  for (const buttons of held.values()) for (const key of buttons) wanted.add(key);
  for (const pair of [['UP','DOWN'], ['LEFT','RIGHT']]) {
    if (pair.every(key => wanted.has(key))) pair.forEach(key => wanted.delete(key));
  }
  for (const key of active) {
    if (!wanted.has(key)) {
      nes.buttonUp(1, jsnes.Controller['BUTTON_' + key]);
      active.delete(key);
    }
  }
  for (const key of wanted) {
    if (!active.has(key)) {
      nes.buttonDown(1, jsnes.Controller['BUTTON_' + key]);
      active.add(key);
    }
  }
  for (const button of controls) {
    button.classList.toggle('pressed', active.has(button.dataset.key || button.dataset.dir));
  }
}
function release() {
  held.clear();
  taps.clear();
  updatePad();
}
function togglePause() {
  if (!ready) return;
  paused = !paused;
  release();
  pause.textContent = paused ? 'Resume' : 'Pause';
  el('break').hidden = !paused;
  if (gain) gain.gain.value = paused || muted ? 0 : 0.55;
  if (paused) cancelAnimationFrame(tickId);
  else {
    enableAudio();
    previous = 0;
    nextSample = 0;
    tickId = requestAnimationFrame(tick);
  }
}
for (const button of [pause, el('resume')]) {
  button.addEventListener('click', () => { button.blur(); togglePause(); });
}
window.addEventListener('blur', () => { if (ready && !paused) togglePause(); });
document.addEventListener('visibilitychange', () => {
  if (document.hidden && ready && !paused) togglePause();
});
window.addEventListener('keydown', e => {
  if (!ready || e.ctrlKey || e.metaKey || e.altKey) return;
  if (e.target.closest('a,button') && (e.code === 'Space' || e.code === 'Enter')) return;
  const key = keys[e.code];
  if (!key && e.code !== 'Space') return;
  e.preventDefault();
  if (e.repeat) return;
  if (e.code === 'Space' || (paused && key === 'START')) return togglePause();
  if (paused) return;
  enableAudio();
  press(e.code, [key]);
});
window.addEventListener('keyup', e => held.delete(e.code));

function steer(e) {
  const rect = pad.getBoundingClientRect();
  const x = 2 * (e.clientX - rect.left) / rect.width - 1;
  const y = 2 * (e.clientY - rect.top) / rect.height - 1;
  const dirs = [];
  if (Math.abs(x) > Math.max(0.18, Math.abs(y) * 0.42)) dirs.push(x < 0 ? 'LEFT' : 'RIGHT');
  if (Math.abs(y) > Math.max(0.18, Math.abs(x) * 0.42)) dirs.push(y < 0 ? 'UP' : 'DOWN');
  press(e.pointerId, dirs);
}
for (const control of [pad, ...document.querySelectorAll('[data-key]')]) {
  control.addEventListener('pointerdown', e => {
    if (!ready || e.button !== 0) return;
    e.preventDefault();
    if (paused) {
      if (control.dataset.key === 'START') togglePause();
      return;
    }
    enableAudio();
    control.setPointerCapture(e.pointerId);
    if (control === pad) steer(e);
    else press(e.pointerId, [control.dataset.key]);
  });
  for (const type of ['pointerup', 'pointercancel', 'lostpointercapture']) {
    control.addEventListener(type, e => held.delete(e.pointerId));
  }
  control.addEventListener('contextmenu', e => e.preventDefault());
  control.addEventListener('click', e => {
    // Keyboard and assistive activation of a control has no pointerdown.
    control.blur();
    if (!ready || e.detail !== 0 || !control.dataset.key) return;
    if (paused) { if (control.dataset.key === 'START') togglePause(); return; }
    enableAudio();
    taps.add(control.dataset.key);
  });
}
pad.addEventListener('pointermove', e => {
  if (!paused && pad.hasPointerCapture(e.pointerId)) steer(e);
});

if (document.fullscreenEnabled) {
  full.hidden = false;
  full.addEventListener('click', async () => {
    full.blur();
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else await document.documentElement.requestFullscreen();
    } catch { full.hidden = true; }
  });
  document.addEventListener('fullscreenchange', () => {
    full.title = document.fullscreenElement ? 'Exit full screen' : 'Full screen';
    full.setAttribute('aria-label', full.title);
  });
}

function draw(buffer) {
  for (let i = 0; i < pixels.length; i++) pixels[i] = buffer[i] | 0xff000000;
}
function tick(now) {
  if (!ready || paused) return;
  if (!previous) previous = now;
  elapsed += Math.min(now - previous, frameMs * 3);
  previous = now;
  try {
    if (elapsed >= frameMs) {
      while (elapsed >= frameMs) {
        updatePad();
        sampleCount = 0;
        nes.frame();
        playAudio();
        elapsed -= frameMs;
      }
      context.putImageData(frameImage, 0, 0);
    }
    tickId = requestAnimationFrame(tick);
  } catch (error) { fail(error); }
}
function fail(error) {
  console.error(error);
  ready = false;
  pause.disabled = sound.disabled = true;
  notice.hidden = false;
  notice.innerHTML = '<p>AR3NA Circuit could not run in this tab.</p>' +
    '<button id="reload">Try again</button><a href="/roms/ar3na-circuit.nes" download>Download the NES ROM</a>';
  el('reload').onclick = () => location.reload();
}
async function load() {
  const response = await fetch('/roms/ar3na-circuit.nes?v=yeti26b');
  if (!response.ok) throw new Error('ROM request failed: ' + response.status);
  const rom = new Uint8Array(await response.arrayBuffer());
  if (rom.length !== 24592 || rom[0] !== 78 || rom[1] !== 69 || rom[2] !== 83 || rom[3] !== 26) {
    throw new Error('Unexpected AR3NA cartridge data');
  }
  context = canvas.getContext('2d', { alpha: false });
  frameImage = context.createImageData(canvas.width, canvas.height);
  pixels = new Uint32Array(frameImage.data.buffer);
  nes = new jsnes.NES({onFrame: draw, onAudioSample: sample, sampleRate});
  nes.loadROM(rom);
  // Finish the cartridge's power-on sequence before enabling Start or Select.
  for (let i = 0; i < 24; i++) nes.frame();
  context.putImageData(frameImage, 0, 0);
  notice.hidden = true;
  ready = true;
  pause.disabled = false;
  sound.disabled = !window.AudioContext;
  tickId = requestAnimationFrame(tick);
}
load().catch(fail);
