// What moves in a component gets a slider below the model: the boom of a crane, the leaf of a door.
// The sliders are bound to parameters of the component, so the model, the drawing, the load chart and
// the download all show the same position.
import { handlesOf } from './core/motion.js';

/** `move(values)` puts the model in a position; `settle()` is called when the reader lets go. */
export function motionPanel({ el, tr, number, family, labelOf, range, move, settle }) {
  const handles = handlesOf(family);
  if (!handles.length) return null;
  let running = null;
  const stop = () => {
    if (!running) return;
    cancelAnimationFrame(running.frame);
    running.button.setAttribute('aria-pressed', 'false');
    running.button.textContent = tr('Afspelen');
    running = null;
    settle();
  };
  const rows = handles.map(({ joint, parameter, ...ends }) => {
    let { minimum, maximum } = ends;
    const reach = (values) => { [minimum, maximum] = range(parameter.name, values); [slider.min, slider.max] = [String(minimum), String(maximum)]; };
    const label = labelOf(parameter);
    const whole = parameter.kind === 'integer';
    // Round sizes: whole centimetres for a big movement, half degrees for a turn.
    const grid = parameter.unit === 'mm' ? (maximum - minimum > 2000 ? 10 : 1) : 0.5;
    const step = whole ? 1 : grid;
    const unit = parameter.unit === 'deg' ? '°' : parameter.unit === '1' ? '' : ` ${parameter.unit}`;
    const shown = el('output', {});
    const slider = el('input', { type: 'range', min: String(minimum), max: String(maximum), step: String(step), 'aria-label': label, oninput: () => { stop(); set(slider.valueAsNumber); }, onchange: () => settle() });
    const set = (value) => {
      const near = whole ? Math.round(value) : Math.round(value / grid) * grid;
      // A crane only lifts its boom on its outriggers: what the movement needs is switched on.
      move({ [parameter.name]: Math.min(maximum, Math.max(minimum, near)), ...(joint.needs ? { [joint.needs]: true } : {}) });
    };
    const play = el('button', { type: 'button', 'aria-pressed': 'false', 'aria-label': `${tr('Afspelen')}: ${label}`, onclick: () => {
      if (running?.button === play) { stop(); return; }
      stop();
      const span = maximum - minimum;
      const begin = performance.now();
      const at = Math.min(1, Math.max(0, (slider.valueAsNumber - minimum) / span));
      const me = { button: play };
      running = me;
      play.setAttribute('aria-pressed', 'true');
      play.textContent = tr('Stoppen');
      // To and fro in twelve seconds, slower at the ends.
      const phase = Math.acos(1 - 2 * at);
      const tick = (time) => {
        if (running !== me) return;
        if (!slider.isConnected) { running = null; return; }
        set(minimum + (span * (1 - Math.cos(phase + ((time - begin) / 12000) * 2 * Math.PI))) / 2);
        me.frame = requestAnimationFrame(tick);
      };
      me.frame = requestAnimationFrame(tick);
    } }, 'Afspelen');
    return { parameter, reach, slider, shown, unit, row: el('div', { class: 'handle' }, el('span', {}, label), slider, shown, play) };
  });
  const form = el('fieldset', { class: 'motion' }, el('legend', {}, 'Bewegen'), ...rows.map((r) => r.row));
  /** Follows the values of the model. */
  function show(values) {
    for (const { parameter, reach, slider, shown, unit } of rows) {
      reach(values);
      slider.value = String(values[parameter.name]);
      shown.textContent = `${number(values[parameter.name], parameter.unit === 'mm' || parameter.kind === 'integer' ? 0 : 1)}${unit}`;
    }
  }
  return { form, show, stop };
}
