import type { UI } from './UI';
import { h, btn, esc } from './dom';
import { ACTION_LABELS, DEFAULT_BINDINGS, DEFAULT_SETTINGS, bindingConflicts, keyLabel, type Action, type Settings } from '../data/settings';

type Tab = 'display' | 'controls' | 'audio' | 'access' | 'keys';
const TABS: [Tab, string][] = [['display', 'Display'], ['controls', 'Controls'], ['audio', 'Audio'], ['access', 'Accessibility'], ['keys', 'Key bindings']];

/** Settings: persisted globally (separate from the save) and applied live. */
export class SettingsView {
  private tab: Tab = 'display';
  private body!: HTMLElement;
  private tabsEl!: HTMLElement;
  private listening: Action | null = null;

  constructor(private ui: UI) {}

  private get s(): Settings { return this.ui.game.settings; }

  open() {
    if (this.ui.has('settings')) return;
    this.tabsEl = h('div', { class: 'tabs', role: 'tablist' });
    for (const [id, label] of TABS) {
      const t = h('button', { class: 'tab', role: 'tab', type: 'button', 'aria-selected': String(id === this.tab), id: `st-${id}` }, label);
      t.addEventListener('click', () => { this.tab = id; for (const el of this.tabsEl.children) el.setAttribute('aria-selected', String(el.id === `st-${id}`)); this.render(); });
      this.tabsEl.append(t);
    }
    this.body = h('div', { class: 'modal-body tab-panel' });
    this.ui.modal('settings', 'Settings', this.body, {
      tabs: this.tabsEl, iconName: 'gear',
      onKey: (e) => {
        if (!this.listening) return false;
        e.preventDefault();
        if (e.key === 'Escape') { this.listening = null; this.render(); return true; }
        if (!/^[A-Za-z0-9]{1,20}$/.test(e.code)) return true;
        this.s.bindings[this.listening] = [e.code, ...this.s.bindings[this.listening].filter((k) => k !== e.code)].slice(0, 2);
        this.listening = null;
        this.commit();
        return true;
      },
    });
    this.render();
  }

  private commit(rerender = true) {
    const g = this.ui.game;
    g.app.settings = this.s;
    g.app.applySettings();
    g.audio.applySettings(this.s);
    g.clock.pace = { off: 0, slow: 1 / 30, normal: 1 / 20 }[this.s.clockPace];
    this.ui.applyTextScale();
    const r = g.store.saveSettings(this.s);
    if (!r.ok && r.error) this.ui.toast(r.error, 'warn');
    if (rerender) this.render();
  }

  private row(label: string, control: HTMLElement, help?: string, id?: string): HTMLElement[] {
    const cid = id ?? `set-${label.replace(/\W+/g, '-').toLowerCase()}`;
    control.id = cid;
    const out: HTMLElement[] = [h('label', { for: cid }, label), control];
    if (help) out.push(h('div', { class: 'help' }, help));
    return out;
  }

  private range(get: () => number, set: (v: number) => void, min: number, max: number, step: number, fmt: (v: number) => string = (v) => String(v)): HTMLElement {
    const wrap = h('div', { style: 'display:flex;gap:.6em;align-items:center' });
    const input = h('input', { type: 'range', min: String(min), max: String(max), step: String(step), value: String(get()) }) as HTMLInputElement;
    const out = h('span', { style: 'min-width:3.2em;font-weight:800' }, fmt(get()));
    input.addEventListener('input', () => { set(Number(input.value)); out.textContent = fmt(Number(input.value)); });
    input.addEventListener('change', () => this.commit(false));
    wrap.append(input, out);
    (wrap as HTMLElement & { focusTarget?: HTMLElement }).focusTarget = input;
    return wrap;
  }

  private check(get: () => boolean, set: (v: boolean) => void): HTMLInputElement {
    const c = h('input', { type: 'checkbox' }) as HTMLInputElement;
    c.checked = get();
    c.addEventListener('change', () => { set(c.checked); this.commit(false); });
    return c;
  }

  private select<T extends string>(get: () => T, set: (v: T) => void, opts: [T, string][]): HTMLSelectElement {
    const s = h('select') as HTMLSelectElement;
    for (const [v, l] of opts) s.append(h('option', { value: v, selected: v === get() }, l));
    s.addEventListener('change', () => { set(s.value as T); this.commit(false); });
    return s;
  }

  private render() {
    const s = this.s;
    const b = this.body;
    b.innerHTML = '';
    const grid = h('div', { class: 'settings-grid' });
    const add = (...els: HTMLElement[]) => grid.append(...els);
    const pct = (v: number) => `${Math.round(v * 100)}%`;
    if (this.tab === 'display') {
      add(...this.row('Graphics quality', this.select(() => s.graphics, (v) => (s.graphics = v), [['low', 'Low (no shadows)'], ['medium', 'Medium'], ['high', 'High']]), 'Low turns off shadows and lowers resolution — try it if the game stutters.'));
      add(...this.row('Render scale', this.range(() => s.renderScale, (v) => (s.renderScale = v), 0.5, 1.5, 0.05, pct)));
      add(...this.row('Field of view', this.range(() => s.fov, (v) => (s.fov = v), 50, 80, 1, (v) => `${v}°`)));
      const fs = btn(document.fullscreenElement ? 'Exit fullscreen' : 'Enter fullscreen', async () => {
        try { if (document.fullscreenElement) await document.exitFullscreen(); else await document.documentElement.requestFullscreen(); } catch { this.ui.toast('Fullscreen was refused by the browser.', 'warn'); }
        setTimeout(() => this.render(), 200);
      }, 'small');
      add(...this.row('Fullscreen', fs));
      add(...this.row('Show HUD', this.check(() => s.showHud, (v) => (s.showHud = v))));
    } else if (this.tab === 'controls') {
      add(...this.row('Mouse sensitivity', this.range(() => s.mouseSensitivity, (v) => (s.mouseSensitivity = v), 0.2, 3, 0.05, (v) => v.toFixed(2))));
      add(...this.row('Invert Y', this.check(() => s.invertY, (v) => (s.invertY = v))));
      add(...this.row('Camera', this.select(() => s.cameraMode, (v) => (s.cameraMode = v), [['third', 'Third person'], ['first', 'First person']])));
      add(...this.row('Camera distance', this.range(() => s.cameraDistance, (v) => (s.cameraDistance = v), 1.6, 3.5, 0.05, (v) => `${v.toFixed(1)} m`)));
      add(...this.row('Toggle jog', this.check(() => s.sprintToggle, (v) => (s.sprintToggle = v)), 'Tap the jog key instead of holding it.'));
      add(...this.row('Tap to finish chores', this.check(() => s.tapToComplete, (v) => (s.tapToComplete = v)), 'Off: hold the interact key until little tasks are done.'));
    } else if (this.tab === 'audio') {
      add(...this.row('Mute all', this.check(() => s.muted, (v) => (s.muted = v))));
      add(...this.row('Master volume', this.range(() => s.volumes.master, (v) => (s.volumes.master = v), 0, 1, 0.05, pct)));
      add(...this.row('Music', this.range(() => s.volumes.music, (v) => (s.volumes.music = v), 0, 1, 0.05, pct)));
      add(...this.row('Ambience', this.range(() => s.volumes.ambience, (v) => (s.volumes.ambience = v), 0, 1, 0.05, pct)));
      add(...this.row('Sound effects', this.range(() => s.volumes.sfx, (v) => (s.volumes.sfx = v), 0, 1, 0.05, pct)));
      grid.append(h('div', { class: 'help' }, 'All audio is original and synthesised live. Nothing in the game depends on hearing it.'));
    } else if (this.tab === 'access') {
      add(...this.row('Text size', this.range(() => s.textScale, (v) => (s.textScale = v), 0.9, 1.5, 0.05, pct)));
      add(...this.row('Text speed', this.range(() => s.textSpeed, (v) => (s.textSpeed = v), 10, 200, 5, (v) => `${v} cps`)));
      add(...this.row('Instant text', this.check(() => s.instantText, (v) => (s.instantText = v))));
      add(...this.row('Auto-advance dialogue', this.check(() => s.autoAdvance, (v) => (s.autoAdvance = v))));
      add(...this.row('Reduce motion', this.check(() => s.reduceMotion, (v) => (s.reduceMotion = v)), 'Calmer camera, fewer particles, instant transitions.'));
      add(...this.row('High-contrast prompts', this.check(() => s.highContrastPrompts, (v) => (s.highContrastPrompts = v))));
      add(...this.row('Memory game assist', this.check(() => s.memoryAssist, (v) => (s.memoryAssist = v)), 'Cards stay face-up longer after a mismatch, and every board starts with a peek.'));
      add(...this.row('Clock pace', this.select(() => s.clockPace, (v) => (s.clockPace = v), [['off', 'Off — time moves only with the story'], ['slow', 'Slow (1 min / 30 s)'], ['normal', 'Gentle (1 min / 20 s)']]), 'The clock never forces anything: chapters only change when their main task is done.'));
    } else {
      const conflicts = bindingConflicts(s.bindings);
      for (const a of Object.keys(ACTION_LABELS) as Action[]) {
        const keys = s.bindings[a].map(keyLabel).join(' / ');
        const conflict = conflicts.find(([x, y]) => x === a || y === a);
        const rowEl = h('div', { class: 'bind-row' },
          h('span', {}, ACTION_LABELS[a], conflict ? h('span', { class: 'conflict' }, ` — shares ${keyLabel(conflict[2])} with ${ACTION_LABELS[conflict[0] === a ? conflict[1] : conflict[0]]}`) : null),
          btn(this.listening === a ? 'Press a key…' : esc(keys), () => { this.listening = a; this.render(); }, `small bind-btn ${this.listening === a ? 'listening' : ''}`, { 'aria-label': `Rebind ${ACTION_LABELS[a]}, currently ${keys}` }),
          btn('Reset', () => { s.bindings[a] = [...DEFAULT_BINDINGS[a]]; this.commit(); }, 'small ghost'));
        b.append(rowEl);
      }
      b.append(h('p', { class: 'muted' }, 'Enter, Space and the arrow keys always work in menus and dialogue.'));
      b.append(btn('Restore all default keys', () => { s.bindings = structuredClone(DEFAULT_BINDINGS); this.commit(); }, 'small'));
      return;
    }
    b.append(grid);
    b.append(h('div', { class: 'btn-row', style: 'justify-content:flex-start' }, btn('Restore defaults for this tab', () => this.resetTab(), 'small')));
  }

  private resetTab() {
    const s = this.s, d = structuredClone(DEFAULT_SETTINGS);
    if (this.tab === 'display') { s.graphics = d.graphics; s.renderScale = d.renderScale; s.fov = d.fov; s.showHud = d.showHud; }
    else if (this.tab === 'controls') { s.mouseSensitivity = d.mouseSensitivity; s.invertY = d.invertY; s.cameraMode = d.cameraMode; s.cameraDistance = d.cameraDistance; s.sprintToggle = d.sprintToggle; s.tapToComplete = d.tapToComplete; }
    else if (this.tab === 'audio') { s.volumes = d.volumes; s.muted = d.muted; }
    else if (this.tab === 'access') { s.textScale = d.textScale; s.textSpeed = d.textSpeed; s.instantText = d.instantText; s.autoAdvance = d.autoAdvance; s.reduceMotion = d.reduceMotion; s.highContrastPrompts = d.highContrastPrompts; s.memoryAssist = d.memoryAssist; s.clockPace = d.clockPace; }
    this.commit();
  }
}
