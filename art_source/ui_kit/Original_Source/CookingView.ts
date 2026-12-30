import type { UI } from './UI';
import { h, btn, esc } from './dom';
import { icon } from './icons';
import { CookingSession, INGREDIENTS, PANTRY_ORDER, RECIPES, STEPS, TRAYS, type Quality } from '../minigames/cookingLogic';
import type { RecipeId } from '../data/ids';

/** Original ingredient illustrations (inline SVG). */
/** What identifies a control across re-renders: its accessible label, else its text. */
function focusKey(e: HTMLElement): string { return (e.getAttribute('aria-label') ?? e.textContent ?? '').trim(); }

function ingIcon(id: string, size = 46): string {
  const b: Record<string, string> = {
    flour: `<path d="M7 6h10l2 14H5z" fill="#f4ecdd" stroke="#c9b48e"/><path d="M8 4h8l1 2H7z" fill="#e2d3b4"/><text x="12" y="15.5" font-size="4.5" text-anchor="middle" fill="#a08660" font-weight="700">FLOUR</text>`,
    egg: `<ellipse cx="9" cy="13" rx="4.5" ry="6" fill="#fff8ea" stroke="#e0caa8"/><ellipse cx="16" cy="14" rx="4" ry="5.4" fill="#f7e3c6" stroke="#e0caa8"/>`,
    milk: `<path d="M7 8l2-3h6l2 3v12H7z" fill="#ffffff" stroke="#b9c7ee"/><rect x="7" y="11" width="10" height="5" fill="#9fc6e7"/><path d="M9 5h6v-1.5H9z" fill="#9fc6e7"/>`,
    bread: `<path d="M4 12c0-4 3.5-6 8-6s8 2 8 6v6H4z" fill="#e3a64e"/><path d="M6 12.5c0-2.5 2.5-4 6-4s6 1.5 6 4v5H6z" fill="#f6e0b4"/>`,
    butter: `<path d="M4 13l4-3h12v6l-4 3H4z" fill="#f7e08a" stroke="#d8b84e"/><path d="M4 13h12l4-3M16 13v6" stroke="#d8b84e" fill="none"/>`,
    fruit: `<path d="M12 7c4 0 6.5 2.5 6.5 5.5 0 4-4 7.5-6.5 8.5-2.5-1-6.5-4.5-6.5-8.5C5.5 9.5 8 7 12 7z" fill="#e8455e"/><path d="M9 6.5l3 1.5 3-1.5-1.5 2.5h-3z" fill="#5aa36e"/><g fill="#f7d36a"><circle cx="10" cy="12" r=".6"/><circle cx="14" cy="12" r=".6"/><circle cx="12" cy="15" r=".6"/><circle cx="10" cy="17" r=".6"/><circle cx="14" cy="17" r=".6"/></g>`,
    honey: `<rect x="6" y="8" width="12" height="12" rx="3" fill="#f2b84a"/><rect x="7" y="5" width="10" height="3.5" rx="1" fill="#c98a3c"/><path d="M6 12c2 1.5 4 1.5 6 0s4-1.5 6 0" stroke="#d8962e" fill="none"/>`,
    rice: `<path d="M4 12h16c0 4.5-3.5 8-8 8s-8-3.5-8-8z" fill="#9fc6e7"/><ellipse cx="12" cy="12" rx="8" ry="2.6" fill="#fffaf2"/><g fill="#efe6d6"><ellipse cx="9" cy="11.6" rx="1" ry=".5"/><ellipse cx="13" cy="11" rx="1" ry=".5"/><ellipse cx="15" cy="12.3" rx="1" ry=".5"/></g>`,
    tea: `<rect x="7" y="6" width="10" height="14" rx="2" fill="#8fb8a8"/><rect x="7" y="9" width="10" height="5" fill="#d9efe6"/><path d="M12 10.2c1.4 0 2 1.2 1.2 2.4-.5.6-1.2.9-1.2.9s-.7-.3-1.2-.9c-.8-1.2-.2-2.4 1.2-2.4z" fill="#5aa36e"/>`,
    yogurt: `<path d="M6 8h12l-1.5 12h-9z" fill="#fff" stroke="#e8c3d0"/><rect x="5.5" y="6" width="13" height="2.5" rx="1" fill="#f4a7bb"/><circle cx="12" cy="14" r="2" fill="#f4a7bb"/>`,
  };
  return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" aria-hidden="true">${b[id] ?? ''}</svg>`;
}

function platePreview(recipe: RecipeId, deco: string | null, tray: string | null): string {
  const trayCol = tray === 'pink' ? '#f4b6c6' : tray === 'blue' ? '#a9c8ea' : tray === 'wood' ? '#d8a96a' : '#eee2d8';
  let food = '';
  if (recipe === 'pancakes') food = `<ellipse cx="100" cy="112" rx="52" ry="20" fill="#d9903e"/><ellipse cx="100" cy="102" rx="52" ry="20" fill="#e8a858"/><ellipse cx="100" cy="92" rx="52" ry="20" fill="#f0bb6c"/><ellipse cx="100" cy="86" rx="16" ry="6" fill="#fff2c0"/>`;
  else food = `<g transform="rotate(-8 100 100)"><rect x="58" y="62" width="70" height="64" rx="16" fill="#cf8a3e"/><rect x="64" y="68" width="58" height="52" rx="12" fill="#f3c27a"/><rect x="70" y="76" width="44" height="18" rx="6" fill="#fbe7a0" opacity=".9"/></g>`;
  let d = '';
  if (deco === 'strawberry') d = [[78, 84], [118, 80], [100, 74]].map(([x, y]) => `<path d="M${x} ${y + 6}c-6-5-6-10-1-11 2 0 3 2 3 2s1-2 3-2c5 1 5 6-1 11z" fill="#e8455e"/>`).join('');
  else if (deco === 'blueberry') d = `<g fill="#4a5ea8"><circle cx="86" cy="82" r="4"/><circle cx="114" cy="82" r="4"/>${[0, 1, 2, 3, 4].map((i) => `<circle cx="${82 + i * 9}" cy="${94 + Math.sin(i / 4 * Math.PI) * 6}" r="3.6"/>`).join('')}</g>`;
  else if (deco === 'honey') d = `<path d="M62 86c12 8 22-6 34 2s24-6 40 2" stroke="#e8a83a" stroke-width="5" fill="none" stroke-linecap="round" opacity=".9"/>`;
  else if (deco === 'heart') d = `<path d="M100 120c-22-14-24-30-12-34 6-2 12 4 12 4s6-6 12-4c12 4 10 20-12 34z" fill="#e8455e"/>`;
  else if (deco === 'star') d = [[80, 84, 9], [118, 96, 8], [96, 112, 7]].map(([x, y, r]) => `<path d="M${x} ${y - r}l${r * .3} ${r * .7} ${r * .75} .1-${r * .6} ${r * .45} ${r * .25} ${r * .75}-${r * .7}-${r * .45}-${r * .7} ${r * .45} ${r * .25}-${r * .75}-${r * .6}-${r * .45} ${r * .75}-.1z" fill="#f7d36a" stroke="#e2a83a"/>`).join('');
  else if (deco === 'fan') d = [0, 1, 2, 3, 4].map((i) => `<ellipse cx="${140}" cy="${100}" rx="22" ry="7" fill="${i % 2 ? '#f08a3c' : '#e8455e'}" transform="rotate(${-40 + i * 20} 120 100)"/>`).join('');
  return `<svg class="plate-preview" viewBox="0 0 200 200" role="img" aria-label="Your plate"><rect x="10" y="20" width="180" height="170" rx="26" fill="${trayCol}"/><circle cx="100" cy="102" r="76" fill="#fffdf8" stroke="#e8d8cc" stroke-width="3"/><circle cx="100" cy="102" r="62" fill="none" stroke="#f1e6dd" stroke-width="2"/>${food}${d}</svg>`;
}

type Action = {
  step: string; kind: 'hold' | 'band' | 'timing';
  v: number; holding: boolean; releases: number; tries: number; dir: number; done: boolean; message: string;
};

/**
 * Breakfast with Hana: recipe → gather → prepare (3 skill steps) → plate → result.
 * Keyboard (Space/Enter/E, arrows, Tab) and mouse; assist on every step; no failure state.
 */
export class CookingView {
  private session!: CookingSession;
  private practice = false;
  private body!: HTMLElement;
  private stepsEl!: HTMLElement;
  private act: Action | null = null;
  private actEl: HTMLElement | null = null;
  private lastView = '';
  private keyUp = (e: KeyboardEvent) => { if (this.isHoldKey(e)) this.release(); };
  private open_ = false;
  private hanaText = '';
  private feedbackText = '';

  constructor(private ui: UI) {}

  open(practice: boolean) {
    if (this.ui.has('cooking')) return;
    const g = this.ui.game;
    this.practice = practice;
    this.session = practice ? new CookingSession() : CookingSession.resume(g.state.cooking);
    this.act = null;
    this.feedbackText = '';
    this.hanaText = practice ? 'Cooking again? Wonderful. Pick whichever you like.' : this.session.stage === 'choose' ? 'Pick something from the recipe card.' : 'Right where we left off. Let’s carry on!';
    this.stepsEl = h('div', { class: 'cook-steps', 'aria-label': 'Cooking progress' });
    this.body = h('div', { class: 'modal-body' });
    this.ui.modal('cooking', practice ? 'Kitchen — just for fun' : 'Breakfast with Hana', this.body, {
      cls: 'cook', tabs: this.stepsEl, iconName: 'pan', escCloses: false,
      onKey: (e) => this.onKey(e),
      onClose: () => { this.open_ = false; window.removeEventListener('keyup', this.keyUp, true); g.director.afterModal(); },
    });
    this.open_ = true;
    window.addEventListener('keyup', this.keyUp, true);
    this.render();
  }

  private persist() { this.ui.game.director.cookingProgress(this.session.snapshot(), this.practice); }

  private async returnLater() {
    if (this.session.stage === 'result') { this.ui.pop('cooking'); return; }
    const ok = await this.ui.confirm('Return later?', this.practice ? 'This practice round won’t be kept.' : 'Your progress is saved — come back to the kitchen any time to carry on.', 'Return later', 'Keep cooking');
    if (ok) { this.persist(); this.ui.pop('cooking'); }
  }

  private renderSteps() {
    const st = this.session.stage;
    const order = ['choose', 'gather', 'prepare', 'plate', 'result'];
    const labels = ['Recipe', 'Gather', 'Cook', 'Plate'];
    const cur = order.indexOf(st);
    this.stepsEl.innerHTML = labels.map((l, i) => `<div class="st ${i === cur ? 'on' : i < cur ? 'done' : ''}">${i < cur ? '✓ ' : ''}${l}</div>`).join('');
  }

  private hana(text: string) { this.hanaText = text; }

  private render() {
    const s = this.session;
    const g = this.ui.game;
    this.renderSteps();
    const b = this.body;
    // keyboard focus survives the re-render: same control, else the step's default control
    const view = `${s.stage}|${this.act?.step ?? ''}`;
    const sameView = view === this.lastView;
    this.lastView = view;
    const prev = document.activeElement instanceof HTMLElement && b.contains(document.activeElement) ? document.activeElement : null;
    const prevButtons = prev ? [...b.querySelectorAll<HTMLElement>('button')] : [];
    const prevKey = prev ? focusKey(prev) : null;
    const prevIdx = prev ? prevButtons.indexOf(prev) : -1;
    b.innerHTML = '';
    if (prev) queueMicrotask(() => {
      const now = [...b.querySelectorAll<HTMLElement>('button:not([disabled])')];
      const target = (sameView ? now.find((e) => focusKey(e) === prevKey) ?? (prevIdx >= 0 ? [...b.querySelectorAll<HTMLElement>('button')][prevIdx] : undefined) : undefined)
        ?? b.querySelector<HTMLElement>('[data-autofocus]:not([disabled])') ?? now[0];
      if (target && !target.hasAttribute('disabled')) target.focus({ preventScroll: true });
    });
    b.append(h('div', { class: 'hana-line', html: `${icon('blossom', 26)}<span><b>Hana:</b> ${esc(this.hanaText)}</span>` }));
    if (s.stage === 'choose') {
      const cards = h('div', { class: 'recipe-cards' });
      for (const r of Object.values(RECIPES)) {
        const c = h('button', { class: 'card-btn', type: 'button', 'data-autofocus': r.id === 'pancakes' ? '' : undefined });
        c.innerHTML = `<div style="display:flex;gap:.6em;align-items:center">${ingIcon(r.id === 'pancakes' ? 'flour' : 'bread', 52)}<div><div class="big">${esc(r.name)}</div><div class="muted">${esc(r.blurb)}</div></div></div>
          <div style="margin-top:.6em;display:flex;gap:.3em">${r.ingredients.map((i) => ingIcon(i, 34)).join('')}</div>
          <div class="muted" style="font-size:.88em;margin-top:.3em">${r.steps.map((x) => STEPS[x].name).join(' → ')} → plate</div>
          ${g.state.cooking.servedRecipes.includes(r.id) ? `<div style="font-size:.85em;color:#3d7f58;font-weight:800">${icon('check', 14)} Made today</div>` : ''}`;
        c.addEventListener('click', () => {
          s.chooseRecipe(r.id);
          g.audio.play('page');
          this.hana(`${r.name}! Lovely. We need ${r.ingredients.map((i) => INGREDIENTS[i].name.toLowerCase()).join(', ')}. Have a look in the pantry and the fridge.`);
          this.persist(); this.render();
        });
        cards.append(c);
      }
      b.append(cards);
    } else if (s.stage === 'gather') this.renderGather(b);
    else if (s.stage === 'prepare') this.renderPrepare(b);
    else if (s.stage === 'plate') this.renderPlate(b);
    else this.renderResult(b);
    if (s.stage !== 'result') b.append(h('div', { class: 'btn-row', style: 'justify-content:flex-end' }, btn('Return later', () => void this.returnLater(), 'small ghost')));
  }

  private renderGather(b: HTMLElement) {
    const s = this.session;
    const g = this.ui.game;
    const strip = h('div', { class: 'ing-strip', 'aria-label': 'Recipe ingredients' });
    for (const id of s.recipe!.ingredients) {
      const got = s.gathered.includes(id);
      strip.append(h('div', { class: `ing-slot ${got ? 'got' : ''}`, html: `${ingIcon(id, 40)}<div>${esc(INGREDIENTS[id].name)}${got ? ' ✓' : ''}</div>` }));
    }
    b.append(strip);
    const shelf = (label: string, where: 'pantry' | 'fridge') => {
      b.append(h('div', { class: 'shelf-label' }, label));
      const row = h('div', { class: 'shelf' });
      for (const id of PANTRY_ORDER.filter((i) => INGREDIENTS[i].where === where)) {
        const taken = s.gathered.includes(id);
        const el = h('button', { class: `ing ${taken ? 'taken' : ''}`, type: 'button', 'aria-label': `${INGREDIENTS[id].name}${taken ? ' (already gathered)' : ''}`, 'aria-disabled': taken ? 'true' : undefined });
        el.innerHTML = `${ingIcon(id)}<div>${esc(INGREDIENTS[id].name)}</div>`;
        el.addEventListener('click', () => {
          const r = s.pick(id);
          if (r === 'added') {
            g.audio.play('pop');
            this.feedbackText = `${INGREDIENTS[id].name} — got it!`;
            if (s.stage === 'prepare') { this.hana('Everything’s here. Now — what do we do first?'); g.audio.play('success'); }
            this.persist(); this.render();
          } else if (r === 'wrong') {
            g.audio.play('soft');
            el.classList.remove('shake'); void el.offsetWidth; el.classList.add('shake');
            this.setFeedback(`Hmm, ${INGREDIENTS[id].name.toLowerCase()} isn’t in ${s.recipe!.name}. Back on the shelf it goes!`);
          } else if (r === 'duplicate') this.setFeedback('Already got that one!');
        });
        row.append(el);
      }
      b.append(row);
    };
    shelf('Pantry shelf', 'pantry');
    shelf('Fridge', 'fridge');
    b.append(h('div', { class: 'feedback', role: 'status' }, this.feedbackText));
    this.feedbackText = '';
  }

  private setFeedback(t: string) { const f = this.body.querySelector('.feedback'); if (f) f.textContent = t; }

  private renderPrepare(b: HTMLElement) {
    const s = this.session;
    const g = this.ui.game;
    const exp = s.expectedStep()!;
    const done = s.recipe!.steps.slice(0, s.stepIndex);
    b.append(h('div', { class: 'muted', style: 'font-weight:700' }, `Step ${s.stepIndex + 1} of 3`));
    if (!this.act) {
      b.append(h('h3', {}, 'What comes next?'));
      const choices = h('div', { class: 'step-choices' });
      // fixed, non-sorted order so the correct answer isn't always first
      const shown = [...s.recipe!.steps].reverse();
      shown.forEach((id, i) => {
        const isDone = done.includes(id);
        const c = btn(`${isDone ? '✓ ' : ''}${esc(STEPS[id].name)}`, () => {
          if (isDone) return;
          const r = s.chooseStep(id);
          if (r === 'ok') { this.startAction(id); g.audio.play('click'); }
          else { g.audio.play('soft'); this.setFeedback(`Not yet — maybe we should ${STEPS[exp].name.toLowerCase()} first?`); this.hana(STEPS[exp].hana); this.ui.game.audio.play('soft'); }
        }, isDone ? 'small' : '', isDone ? { disabled: '' } : i === 0 ? { 'data-autofocus': '' } : {});
        choices.append(c);
      });
      b.append(choices, h('div', { class: 'feedback', role: 'status' }));
      return;
    }
    this.renderAction(b);
  }

  private startAction(step: string) {
    const def = STEPS[step];
    this.act = { step, kind: def.kind, v: 0, holding: false, releases: 0, tries: 0, dir: 1, done: false, message: def.verb };
    this.hana(def.hana);
    this.render();
  }

  private renderAction(b: HTMLElement) {
    const a = this.act!;
    const def = STEPS[a.step];
    const area = h('div', { class: 'action-area' });
    const left = h('div', { style: 'text-align:center' });
    left.innerHTML = this.actionArt(a);
    const right = h('div');
    right.append(h('h3', { style: 'margin-top:0' }, def.name), h('p', { class: 'muted' }, def.verb));
    const meter = h('div', { class: 'meter', role: 'progressbar', 'aria-valuemin': '0', 'aria-valuemax': '100' });
    if (a.kind === 'band') meter.innerHTML = `<div class="fill"></div><div class="band" style="left:55%;width:30%"></div><div class="band perfect" style="left:65%;width:10%"></div>`;
    else if (a.kind === 'timing') meter.innerHTML = `<div class="band" style="left:38%;width:24%"></div><div class="band perfect" style="left:46%;width:8%"></div><div class="marker"></div>`;
    else meter.innerHTML = `<div class="fill"></div>`;
    const key = this.ui.game.settings.bindings.interact[0].replace('Key', '');
    const actBtn = h('button', { class: 'btn primary', type: 'button', 'data-autofocus': '' }, a.kind === 'timing' ? `Now! (Space / ${key})` : `Hold (Space / ${key})`);
    actBtn.addEventListener('pointerdown', (e) => { e.preventDefault(); this.press(); });
    actBtn.addEventListener('pointerup', () => this.release());
    actBtn.addEventListener('pointerleave', () => this.release());
    actBtn.addEventListener('keydown', (e) => { if (e.code === 'Space' || e.code === 'Enter') e.preventDefault(); });
    const assist = btn(`${icon('blossom', 18)} Let Hana help`, () => this.finishAction('assisted'), 'small');
    right.append(meter, h('div', { class: 'btn-row', style: 'justify-content:flex-start' }, actBtn, assist), h('div', { class: 'feedback', role: 'status' }, a.message === def.verb ? '' : a.message));
    area.append(left, right);
    b.append(area);
    this.actEl = area;
    this.paintAction();
  }

  private actionArt(a: Action): string {
    const r = this.session.recipe!.id;
    if (a.step === 'mix') return `<svg class="ring" viewBox="0 0 120 120"><circle cx="60" cy="60" r="50" fill="#fff" stroke="#ecd3cb" stroke-width="8"/><circle class="ringfill" cx="60" cy="60" r="50" fill="none" stroke="#e8849f" stroke-width="8" stroke-dasharray="0 314" transform="rotate(-90 60 60)" stroke-linecap="round"/><ellipse cx="60" cy="66" rx="34" ry="22" fill="#f6e6b8"/><path class="whisk" d="M60 20 L60 62" stroke="#a89a90" stroke-width="4" stroke-linecap="round"/></svg>`;
    if (a.step === 'pour' || a.step === 'flip') return `<svg class="ring" viewBox="0 0 120 120"><circle cx="56" cy="70" r="40" fill="#5b5560"/><circle cx="56" cy="70" r="31" fill="#3f3a44"/><ellipse class="cake" cx="56" cy="70" rx="0" ry="0" fill="#f0bb6c"/><rect x="92" y="64" width="26" height="9" rx="4" fill="#8a5a3c"/></svg>`;
    if (a.step === 'prepare') return `<svg class="ring" viewBox="0 0 120 120"><rect x="22" y="40" width="76" height="56" rx="12" fill="#f2e6dc" stroke="#d8c3b4" stroke-width="3"/><rect class="toast" x="40" y="22" width="40" height="44" rx="10" fill="#f6e0b4"/><rect x="30" y="44" width="60" height="6" rx="3" fill="#3f3a44"/></svg>`;
    return `<div style="max-width:180px;margin:auto">${platePreview(r, a.step === 'plate' ? 'fan' : null, null)}</div>`;
  }

  private paintAction() {
    const a = this.act, el = this.actEl;
    if (!a || !el) return;
    const fill = el.querySelector<HTMLElement>('.meter .fill');
    if (fill) fill.style.width = `${Math.round(a.v * 100)}%`;
    const marker = el.querySelector<HTMLElement>('.meter .marker');
    if (marker) marker.style.left = `${a.v * 100}%`;
    el.querySelector('.meter')?.setAttribute('aria-valuenow', String(Math.round(a.v * 100)));
    const ring = el.querySelector('.ringfill');
    if (ring) ring.setAttribute('stroke-dasharray', `${(a.v * 314).toFixed(0)} 314`);
    const whisk = el.querySelector('.whisk');
    if (whisk) whisk.setAttribute('transform', `rotate(${Math.sin(a.v * 40) * (a.holding ? 18 : 4)} 60 62)`);
    const cake = el.querySelector('.cake');
    if (cake) { const r = a.step === 'pour' ? a.v * 30 : 26; cake.setAttribute('rx', String(r)); cake.setAttribute('ry', String(r * (a.step === 'flip' ? 0.35 + 0.65 * Math.abs(Math.cos(a.v * 3)) : 1))); }
    const toast = el.querySelector('.toast');
    if (toast) { const k = Math.min(1, a.v / 0.7); toast.setAttribute('fill', `rgb(${246 - 40 * k},${224 - 90 * k},${180 - 120 * k})`); toast.setAttribute('y', String(22 + (a.holding ? 14 : 0))); }
  }

  private isHoldKey(e: KeyboardEvent) {
    return e.code === 'Space' || e.code === 'Enter' || this.ui.game.settings.bindings.interact.includes(e.code);
  }

  private onKey(e: KeyboardEvent): boolean {
    if (e.key === 'Escape') { void this.returnLater(); return true; }
    if (this.act && !this.act.done && this.isHoldKey(e)) {
      const focus = document.activeElement as HTMLElement | null;
      if (focus && focus.tagName === 'BUTTON' && !focus.classList.contains('primary') && (e.code === 'Enter' || e.code === 'Space')) return false; // let other buttons work
      if (!e.repeat) this.press();
      return true;
    }
    return false;
  }

  private press() {
    const a = this.act;
    if (!a || a.done) return;
    const g = this.ui.game;
    if (a.kind === 'timing') {
      const v = a.v;
      if (v >= 0.46 && v <= 0.54) this.finishAction('perfect');
      else if (v >= 0.38 && v <= 0.62) this.finishAction('ok');
      else {
        a.tries++;
        g.audio.play('soft');
        a.message = a.tries >= 3 ? 'So close! Try again, or let Hana help — no shame in teamwork.' : v < 0.38 ? 'A little early — wait for the golden band!' : 'A tiny bit late — next time!';
        this.render();
      }
      return;
    }
    a.holding = true;
    g.audio.play(a.step === 'mix' ? 'whisk' : a.step === 'prepare' ? 'sizzle' : 'pop', 0.7);
  }

  private release() {
    const a = this.act;
    if (!a || a.done || !a.holding) return;
    a.holding = false;
    if (a.kind === 'hold') { if (a.v < 1) a.releases++; return; }
    if (a.kind === 'band') {
      if (a.v < 0.55) { a.message = 'A little more!'; this.render(); return; }
      if (a.v <= 0.85) this.finishAction(a.v >= 0.65 && a.v <= 0.75 ? 'perfect' : 'ok');
    }
  }

  private finishAction(q: Quality) {
    const a = this.act;
    if (!a || a.done) return;
    a.done = true;
    const g = this.ui.game;
    const def = STEPS[a.step];
    g.audio.play(q === 'perfect' ? 'success' : 'match');
    this.session.completeStep(q);
    this.hana(q === 'assisted' ? 'There we go — teamwork!' : q === 'perfect' ? `Perfect! ${def.tsuki === 'Hup!' ? 'What a flip!' : 'Beautifully done.'}` : 'Lovely, well done.');
    this.ui.bark(def.tsuki);
    this.persist();
    const next = () => {
      this.act = null; this.actEl = null;
      if (this.session.stage === 'plate') this.hana('Now make it pretty. Pick a topping and a tray, then we serve!');
      this.render();
    };
    if (g.settings.reduceMotion) next(); else setTimeout(next, 650);
  }

  update(dt: number) {
    const a = this.act;
    if (!this.open_ || !a || a.done) return;
    if (a.kind === 'timing') {
      const speed = 0.62;
      a.v += a.dir * dt * speed;
      if (a.v > 1) { a.v = 1; a.dir = -1; } else if (a.v < 0) { a.v = 0; a.dir = 1; }
    } else if (a.holding) {
      if (a.kind === 'hold') {
        a.v = Math.min(1, a.v + dt / 1.6);
        if (a.v >= 1) this.finishAction(a.releases === 0 ? 'perfect' : 'ok');
      } else {
        a.v = Math.min(1, a.v + dt * 0.42);
        if (a.v > 0.86) { a.message = 'Whoops, a touch much — Hana steadies your hand.'; a.v = 0.8; a.holding = false; this.finishAction('ok'); }
      }
    }
    this.paintAction();
  }

  private renderPlate(b: HTMLElement) {
    const s = this.session;
    const g = this.ui.game;
    const area = h('div', { class: 'action-area' });
    const left = h('div', { html: platePreview(s.recipe!.id, s.decoration, s.tray) });
    const right = h('div');
    right.append(h('h3', { style: 'margin-top:0' }, 'Topping'));
    const deco = h('div', { class: 'step-choices' });
    s.recipe!.decorations.forEach((d, i) => deco.append(btn(esc(d.name), () => { s.setDecoration(d.id); g.audio.play('pop'); this.render(); }, s.decoration === d.id ? 'primary small' : 'small', i === 0 && !s.decoration ? { 'data-autofocus': '', 'aria-pressed': 'false' } : { 'aria-pressed': String(s.decoration === d.id) })));
    right.append(deco, h('h3', {}, 'Tray'));
    const trays = h('div', { class: 'step-choices' });
    for (const t of TRAYS) trays.append(btn(esc(t.name), () => { s.setTray(t.id); g.audio.play('pop'); this.render(); }, s.tray === t.id ? 'primary small' : 'small', { 'aria-pressed': String(s.tray === t.id) }));
    right.append(trays);
    const serve = btn(`${icon('heart', 20)} Serve!`, () => this.serve(), 'primary', s.canServe() ? (s.decoration && s.tray ? { 'data-autofocus': '' } : {}) : { disabled: '', title: 'Choose a topping and a tray first' });
    right.append(h('div', { class: 'btn-row', style: 'justify-content:flex-start' }, serve), h('div', { class: 'muted', style: 'font-size:.85em' }, s.canServe() ? '' : 'Choose a topping and a tray first.'));
    area.append(left, right);
    b.append(area);
  }

  private result: ReturnType<CookingSession['serve']> = null;

  private serve() {
    const r = this.session.serve();
    if (!r) return;
    this.result = r;
    this.ui.game.audio.play('success');
    this.hana(r.stars >= 3 ? 'Look at that! I couldn’t have made it better myself.' : r.stars === 2 ? 'Beautiful. You’re a natural, chef.' : 'It looks delicious — and we made it together. That’s the best part.');
    this.render();
  }

  private renderResult(b: HTMLElement) {
    const r = this.result!;
    const s = this.session;
    const box = h('div', { style: 'text-align:center' });
    box.innerHTML = `<div class="stars" aria-label="${r.stars} of 3 stars">${'★'.repeat(r.stars)}<span style="opacity:.25">${'★'.repeat(3 - r.stars)}</span></div>
      <h2 style="margin:.2em 0">${esc(RECIPES[r.recipeId].name)}</h2>
      <p><b>Tsuki:</b> ${r.stars >= 3 ? 'Perfect! Not even a tiny mess. Professional fox chef!' : r.stars === 2 ? 'I did it! And I only made a tiny mess.' : 'I did it! It’s a bit wonky, but it’s definitely breakfast.'}</p>
      <div style="max-width:220px;margin:0 auto">${platePreview(r.recipeId, r.decoration, s.tray)}</div>
      <p class="muted">Ingredients: ${r.gathered.map((i) => esc(INGREDIENTS[i].name)).join(', ')} · ${s.wrongPicks === 0 && s.wrongSteps === 0 ? 'Tidy chef bonus ★' : 'Lots of enthusiasm'} · ${s.qualities.filter((q) => q === 'perfect').length >= 2 ? 'Skilful hands ★' : 'Steady hands'}${r.assisted ? ' · Teamwork with Hana' : ''}</p>`;
    b.append(box, h('div', { class: 'btn-row' }, btn(this.practice ? 'Serve it' : 'Take it to the table', () => this.finish(), 'primary', { 'data-autofocus': '' })));
  }

  private finish() {
    const r = this.result;
    if (!r) return;
    const practice = this.practice;
    this.result = null;
    this.ui.pop('cooking');
    this.ui.game.director.serve(r, practice);
  }
}
