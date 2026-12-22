// Movement sound: soft ticks at 5 beats per second, scheduled on the same epoch clock as the
// balance, plus clicks for the bezel. Under water everything is muffled and a low murmur comes up.
// Audio starts only from the sound button.
export function createSound() {
  let ctx = null, out = null, noise = null, tone = null, murmur = null, on = false, lastBeat = 0, lastDeep = -1, offset = null;

  function init() {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) throw new Error('Web Audio unavailable');
    ctx = new AC();
    out = ctx.createGain();
    out.gain.value = 0;
    out.connect(ctx.destination);
    tone = ctx.createBiquadFilter(); tone.type = 'lowpass'; tone.frequency.value = 18000; tone.Q.value = 0.4; tone.connect(out);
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
    src.connect(bp); bp.connect(g); g.connect(tone);
    src.start(at);
    src.stop(at + len + 0.01);
  }

  // brown noise through a low filter that opens and closes slowly
  function startMurmur() {
    const n = ctx.sampleRate * 6, b = ctx.createBuffer(1, n, ctx.sampleRate), d = b.getChannelData(0); let v = 0, seed = 11;
    for (let i = 0; i < n; i++) { seed = (seed * 16807) % 2147483647; v = v * 0.996 + ((seed / 2147483647) * 2 - 1) * 0.06; d[i] = v; }
    for (let i = 0; i < 4000; i++) { const k = i / 4000; d[i] = d[i] * k + d[n - 4000 + i] * (1 - k); } // no click where it loops
    const src = ctx.createBufferSource(), lp = ctx.createBiquadFilter(), lfo = ctx.createOscillator(), depth = ctx.createGain();
    src.buffer = b; src.loop = true; src.loopEnd = (n - 4000) / ctx.sampleRate; lp.type = 'lowpass'; lp.frequency.value = 260; lfo.frequency.value = 0.11; depth.gain.value = 90;
    murmur = ctx.createGain(); murmur.gain.value = 0;
    lfo.connect(depth); depth.connect(lp.frequency); src.connect(lp); lp.connect(murmur); murmur.connect(out); src.start(); lfo.start();
  }

  async function setEnabled(v) {
    if (v && !ctx) init();
    on = v;
    if (!ctx) return;
    if (v) await ctx.resume();
    out.gain.setTargetAtTime(v ? 0.6 : 0, ctx.currentTime, 0.04);
    lastBeat = 0; offset = null;
  }

  // one beat of a lever escapement: the pallet unlocks, gives its impulse, and the tooth drops onto the other pallet
  function beat(at, tock) {
    const k = tock ? 0.86 : 1, g = tock ? 0.8 : 1;
    click(at, 5200 * k, 0.9 * g, 4, 0.006);
    click(at + 0.0034, 3600 * k, 1.5 * g, 5, 0.012);
    click(at + 0.0098, 2700 * k, 3.4 * g, 7, 0.026);
    click(at + 0.0098, 1150 * k, 1.5 * g, 9, 0.034); // the case rings with it
  }

  // epoch: seconds since 1970 (float), the clock the balance runs on; deep: 0 in the air .. 1 under water
  function update(epoch, deep = 0) {
    if (!on || !ctx || ctx.state !== 'running') return;
    if (Math.abs(deep - lastDeep) > 0.01) {
      lastDeep = deep; if (deep > 0.02 && !murmur) startMurmur();
      tone.frequency.setTargetAtTime(18000 * Math.pow(620 / 18000, deep), ctx.currentTime, 0.08);
      if (murmur) murmur.gain.setTargetAtTime(0.09 * deep, ctx.currentTime, 0.2);
    }
    // the audio clock against the watch's: smoothed, so that the beats stay even when frames do not
    const d = ctx.currentTime - epoch;
    offset = offset === null || Math.abs(d - offset) > 0.06 ? d : offset + (d - offset) * 0.05;
    const first = Math.ceil(epoch * 5), last = Math.floor((epoch + 0.4) * 5);
    for (let k = Math.max(first, lastBeat + 1); k <= last; k++) { beat(k / 5 + offset + 0.02, k % 2 === 1); lastBeat = k; }
  }

  function bezelClick() {
    if (!on || !ctx || ctx.state !== 'running') return;
    click(ctx.currentTime + 0.005, 5400, 0.5, 2.5, 0.016);
  }

  return { setEnabled, update, bezelClick, get on() { return on; } };
}
