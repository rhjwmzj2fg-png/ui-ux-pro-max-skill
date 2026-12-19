// Movement sound: soft ticks at 5 beats per second, scheduled on the same epoch clock as the
// balance, plus clicks for the bezel. Audio starts only from the sound button.
export function createSound() {
  let ctx = null, out = null, noise = null, on = false, lastBeat = 0;

  function init() {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) throw new Error('Web Audio unavailable');
    ctx = new AC();
    out = ctx.createGain();
    out.gain.value = 0;
    out.connect(ctx.destination);
    const len = Math.floor(ctx.sampleRate * 0.03);
    noise = ctx.createBuffer(1, len, ctx.sampleRate);
    const d = noise.getChannelData(0);
    let seed = 7;
    for (let i = 0; i < len; i++) {
      seed = (seed * 16807) % 2147483647;
      d[i] = ((seed / 2147483647) * 2 - 1) * Math.pow(1 - i / len, 4);
    }
  }

  function click(at, freq, gain, q = 5, len = 0.022) {
    const src = ctx.createBufferSource();
    src.buffer = noise;
    const bp = ctx.createBiquadFilter();
    bp.type = 'bandpass'; bp.frequency.value = freq; bp.Q.value = q;
    const g = ctx.createGain();
    g.gain.setValueAtTime(gain, at);
    g.gain.exponentialRampToValueAtTime(0.0001, at + len);
    src.connect(bp); bp.connect(g); g.connect(out);
    src.start(at);
    src.stop(at + len + 0.01);
  }

  async function setEnabled(v) {
    if (v && !ctx) init();
    on = v;
    if (!ctx) return;
    if (v) await ctx.resume();
    out.gain.setTargetAtTime(v ? 0.6 : 0, ctx.currentTime, 0.04);
    lastBeat = 0;
  }

  // epoch: seconds since 1970 (float), the clock the balance runs on
  function update(epoch) {
    if (!on || !ctx || ctx.state !== 'running') return;
    const first = Math.ceil(epoch * 5), last = Math.floor((epoch + 0.2) * 5);
    for (let k = Math.max(first, lastBeat + 1); k <= last; k++) {
      const at = ctx.currentTime + (k / 5 - epoch) + 0.02;
      const tock = k % 2 === 1;
      click(at, tock ? 2900 : 3500, tock ? 0.32 : 0.4, 6);
      click(at + 0.004, 1400, 0.12, 3, 0.012);
      lastBeat = k;
    }
  }

  function bezelClick() {
    if (!on || !ctx || ctx.state !== 'running') return;
    click(ctx.currentTime + 0.005, 5400, 0.5, 2.5, 0.016);
  }

  return { setEnabled, update, bezelClick, get on() { return on; } };
}
