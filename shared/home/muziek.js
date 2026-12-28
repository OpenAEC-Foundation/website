// Rustige muziek die in de browser zelf wordt gemaakt: zachte akkoorden met losse tonen erboven. Geen bestand, geen rechten.
export function muziek() {
  let ctx, uit, klok, maat = 0, volgende = 0;
  const hz = n => 440 * 2 ** ((n - 69) / 12), AKKOORD = [[38, 57, 60, 64, 65], [34, 53, 57, 60, 62], [41, 55, 57, 60, 64], [36, 55, 59, 62, 64]], LADDER = [74, 76, 77, 79, 81, 84, 86];
  const toon = (f, van, duur, sterkte, vorm, doel, aanzet) => { const o = ctx.createOscillator(), g = ctx.createGain(); o.type = vorm; o.frequency.value = f; o.detune.value = Math.random() * 10 - 5; g.gain.setValueAtTime(0, van); g.gain.linearRampToValueAtTime(sterkte, van + aanzet); g.gain.exponentialRampToValueAtTime(.0001, van + duur); o.connect(g).connect(doel); o.start(van); o.stop(van + duur + .1); };
  const plan = () => { while (volgende < ctx.currentTime + 1.5) { const a = AKKOORD[maat % 4], M = 5.6;
      a.forEach((n, i) => { toon(hz(n), volgende, M + 2.6, i ? .034 : .085, i ? 'sawtooth' : 'triangle', uit.zacht, 1.7); if (i) toon(hz(n) * 1.004, volgende, M + 2.6, .024, 'sawtooth', uit.zacht, 2.1); });
      for (let k = 0; k < 8; k++) if (Math.random() < (k % 2 ? .34 : .62)) toon(hz(LADDER[(maat * 3 + k * 2 + (Math.random() * 3 | 0)) % LADDER.length]), volgende + k * M / 8, 1.6, .05, 'sine', uit.echo, .008);
      volgende += M; maat++; } };
  return {
    aan: false,
    async wissel() {
      this.aan = !this.aan;
      if (!ctx) { ctx = new AudioContext(); const m = ctx.createGain(), f = ctx.createBiquadFilter(), lfo = ctx.createOscillator(), lg = ctx.createGain(), d = ctx.createDelay(1.5), terug = ctx.createGain(), e = ctx.createGain(); m.gain.value = 0; m.connect(ctx.destination); f.type = 'lowpass'; f.frequency.value = 620; f.Q.value = .6; lfo.frequency.value = .045; lg.gain.value = 260; lfo.connect(lg).connect(f.frequency); lfo.start(); f.connect(m); d.delayTime.value = .525; terug.gain.value = .46; e.connect(m); e.connect(d); d.connect(terug).connect(d); d.connect(m); uit = { m, zacht: f, echo: e }; volgende = ctx.currentTime + .1; }
      const g = uit.m.gain, nu = ctx.currentTime;
      if (this.aan) { await ctx.resume(); volgende = Math.max(volgende, ctx.currentTime + .05); plan(); clearInterval(klok); klok = setInterval(plan, 500); g.cancelScheduledValues(ctx.currentTime); g.setTargetAtTime(.8, ctx.currentTime, .6); }
      else { g.cancelScheduledValues(nu); g.setTargetAtTime(0, nu, .25); clearInterval(klok); setTimeout(() => { if (!this.aan) ctx.suspend(); }, 1500); }
      return this.aan;
    },
    demp(ja) { if (ctx && this.aan) ja ? ctx.suspend() : ctx.resume(); }
  };
}
