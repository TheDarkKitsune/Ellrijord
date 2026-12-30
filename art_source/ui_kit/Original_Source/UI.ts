import './styles.css';
import type { Game } from '../gameplay/Game';
import { h, btn, focusables, esc, fmtTime } from './dom';
import { icon } from './icons';
import { keyLabel } from '../data/settings';
import { CHAPTER_NAMES, formatClock } from '../gameplay/Clock';
import { QUEST_BY_ID, STICKERS, MEMORY_BY_ID } from '../data/quests';
import { PLUSH_IDS, CHORE_IDS, type QuestId } from '../data/ids';
import { PLUSH_INFO } from '../world/plush';
import { ROOM_BY_ID } from '../world/layout';
import { RECIPES } from '../minigames/cookingLogic';
import { DialogueView } from './DialogueView';
import { JournalView } from './JournalView';
import { MapView } from './MapView';
import { SettingsView } from './SettingsView';
import { CookingView } from './CookingView';
import { PCView } from './PCView';

export interface Layer {
  id: string;
  el: HTMLElement;
  modal: boolean;
  /** Return true when the key was handled. */
  onKey?(e: KeyboardEvent): boolean;
  onClose?(): void;
  restoreFocus?: Element | null;
  /** Escape closes this layer (default true). */
  escCloses?: boolean;
}

/**
 * DOM overlay UI. A stack of layers (title, pause, journal, dialogue, minigames…) with focus
 * trapping and keyboard routing; plus the non-modal HUD, prompt, toasts, barks and fades.
 */
export class UI {
  readonly root: HTMLElement;
  private layers: Layer[] = [];
  private hud: HTMLElement;
  private hudTime!: HTMLElement; private hudChapter!: HTMLElement; private hudRoom!: HTMLElement; private hudPhase!: HTMLElement;
  private hudObj!: HTMLElement; private hudPlush!: HTMLElement; private hudKeys!: HTMLElement; private hudCarry!: HTMLElement;
  private prompt: HTMLElement;
  private toasts: HTMLElement;
  private fadeEl: HTMLElement;
  private vignetteEl: HTMLElement;
  private barkEl: HTMLElement | null = null;
  private barkTimer = 0;
  private captionEl: HTMLElement | null = null;
  private tutorialEl: HTMLElement | null = null;
  private tutorialTimer = 0;
  private loadingEl: HTMLElement | null = null;
  private hudHidden = false;
  private last: Record<string, string> = {};
  readonly dialogueView: DialogueView;
  readonly journal: JournalView;
  readonly map: MapView;
  readonly settingsView: SettingsView;
  readonly cooking: CookingView;
  readonly pc: PCView;
  private announcer: HTMLElement;

  constructor(readonly game: Game) {
    this.root = document.getElementById('ui')!;
    this.root.innerHTML = '';
    this.hud = h('div', { class: 'layer hud hidden', 'aria-hidden': 'true' });
    this.buildHud();
    this.prompt = h('div', { class: 'prompt hidden', role: 'status' });
    this.toasts = h('div', { class: 'toasts', 'aria-live': 'polite' });
    this.vignetteEl = h('div', { class: 'vignette' });
    this.fadeEl = h('div', { class: 'fade' });
    this.announcer = h('div', { class: 'sr-only', 'aria-live': 'polite' });
    this.root.append(this.vignetteEl, this.hud, this.prompt, this.toasts, this.fadeEl, this.announcer);
    this.dialogueView = new DialogueView(this);
    this.journal = new JournalView(this);
    this.map = new MapView(this);
    this.settingsView = new SettingsView(this);
    this.cooking = new CookingView(this);
    this.pc = new PCView(this);
    window.addEventListener('keydown', (e) => this.onKeyDown(e), true);
    game.bus.on('toast', (t) => this.toast(t.text, t.kind, t.icon));
    this.applyTextScale();
  }

  // ================================================================== layers & focus
  push(layer: Layer) {
    layer.restoreFocus = document.activeElement;
    this.layers.push(layer);
    this.root.append(layer.el);
    if (layer.modal) this.pauseGameplay();
    requestAnimationFrame(() => {
      const auto = layer.el.querySelector<HTMLElement>('[data-autofocus]') ?? focusables(layer.el)[0];
      auto?.focus({ preventScroll: true });
    });
    this.game.audio.play('open');
  }

  pop(id?: string) {
    const i = id ? this.layers.findIndex((l) => l.id === id) : this.layers.length - 1;
    if (i < 0) return;
    const [l] = this.layers.splice(i, 1);
    l.el.remove();
    l.onClose?.();
    const rf = l.restoreFocus as HTMLElement | null;
    if (rf && document.contains(rf) && typeof rf.focus === 'function') rf.focus({ preventScroll: true });
    else if (document.activeElement && document.activeElement !== document.body) (document.activeElement as HTMLElement).blur?.();
    if (!this.anyModal()) this.resumeGameplay();
  }

  has(id: string) { return this.layers.some((l) => l.id === id); }
  anyModal() { return this.layers.some((l) => l.modal); }
  top() { return this.layers[this.layers.length - 1]; }

  pauseGameplay() {
    const app = this.game.app;
    app.paused = true;
    app.input.setGameplayActive(false);
    app.input.exitPointerLock();
  }

  resumeGameplay() {
    const g = this.game;
    if (g.mode !== 'play' || this.anyModal() || g.dialogue.active || g.director.sequence) return;
    g.app.paused = false;
    g.app.input.setGameplayActive(true);
  }

  private onKeyDown(e: KeyboardEvent) {
    const top = this.top();
    if (!top) return;
    if (e.key === 'Tab') {
      const f = focusables(top.el);
      if (f.length) {
        const i = f.indexOf(document.activeElement as HTMLElement);
        const n = e.shiftKey ? (i <= 0 ? f.length - 1 : i - 1) : (i + 1) % f.length;
        f[n].focus(); e.preventDefault(); e.stopPropagation();
      }
      return;
    }
    if (top.onKey && top.onKey(e)) { e.preventDefault(); e.stopPropagation(); return; }
    if (e.key === 'Escape' && top.escCloses !== false) { e.preventDefault(); e.stopPropagation(); this.game.audio.play('close'); this.pop(top.id); }
  }

  /** Standard modal frame: backdrop + panel with title and close button. */
  modal(id: string, title: string, body: HTMLElement, opts: { cls?: string; tabs?: HTMLElement; iconName?: string; onKey?: Layer['onKey']; onClose?: () => void; width?: string; escCloses?: boolean; noClose?: boolean } = {}): Layer {
    const close = opts.noClose ? null : btn(icon('close', 18), () => { this.game.audio.play('close'); this.pop(id); }, 'icon-btn ghost', { 'aria-label': 'Close' });
    const panel = h('div', { class: `panel modal ${opts.cls ?? ''}`, role: 'dialog', 'aria-modal': 'true', 'aria-label': title },
      h('div', { class: 'modal-head' }, opts.iconName ? h('span', { html: icon(opts.iconName, 30) }) : null, h('h2', {}, title), close),
      opts.tabs ?? null,
      body);
    if (opts.width) panel.style.width = opts.width;
    const el = h('div', { class: 'layer' }, h('div', { class: 'backdrop', onclick: () => { if (!opts.noClose) this.pop(id); } }), h('div', { class: 'modal-wrap' }, panel));
    (el.querySelector('.modal-wrap') as HTMLElement).addEventListener('click', (e) => { if (e.target === e.currentTarget && !opts.noClose) this.pop(id); });
    const layer: Layer = { id, el, modal: true, onKey: opts.onKey, onClose: opts.onClose, escCloses: opts.escCloses };
    this.push(layer);
    return layer;
  }

  confirm(title: string, text: string, yes = 'Yes', no = 'Cancel'): Promise<boolean> {
    return new Promise((resolve) => {
      let done = false;
      const finish = (v: boolean) => { if (done) return; done = true; this.pop('confirm'); resolve(v); };
      const card = h('div', { class: 'panel stitched confirm', role: 'alertdialog', 'aria-modal': 'true', 'aria-label': title },
        h('h2', {}, title), h('p', { class: 'muted' }, text),
        h('div', { class: 'btn-row' }, btn(esc(yes), () => finish(true), 'primary', { 'data-autofocus': '' }), btn(esc(no), () => finish(false))));
      const el = h('div', { class: 'layer' }, h('div', { class: 'backdrop' }), h('div', { class: 'modal-wrap' }, card));
      this.push({ id: 'confirm', el, modal: true, onClose: () => { if (!done) { done = true; resolve(false); } } });
    });
  }

  // ================================================================== loading
  showLoading() {
    this.loadingEl = h('div', { class: 'loading interactive' },
      h('div', { class: 'loading-card' },
        h('div', { class: 'loading-ears', html: icon('fox', 64) }),
        h('div', { style: 'font-weight:900;font-size:1.4em' }, 'Tsuki’s Day Off'),
        h('div', { class: 'loading-bar' }, h('div')),
        h('div', { class: 'loading-label' }, 'Preparing the Kuzunoha home…')));
    this.root.append(this.loadingEl);
  }
  setLoading(label: string, f: number) {
    if (!this.loadingEl) return;
    (this.loadingEl.querySelector('.loading-bar > div') as HTMLElement).style.width = `${Math.round(Math.max(0.02, Math.min(1, f)) * 100)}%`;
    const friendly: Record<string, string> = { 'Building the Kuzunoha house': 'Preparing the Kuzunoha home…', 'Loading Tsuki': 'Finding Tsuki’s things…', 'Warming up shaders': 'Fluffing the cushions…', Ready: 'Ready!' };
    (this.loadingEl.querySelector('.loading-label') as HTMLElement).textContent = `${friendly[label] ?? label} ${Math.round(f * 100)}%`;
  }
  hideLoading() {
    const el = this.loadingEl; this.loadingEl = null;
    if (!el) return;
    el.style.opacity = '0';
    setTimeout(() => el.remove(), 650);
  }
  loadingError(msg: string, retry: () => void) {
    const el = this.loadingEl ?? h('div', { class: 'loading interactive' });
    el.innerHTML = '';
    el.append(h('div', { class: 'loading-card panel', style: 'padding:1.4em' },
      h('h2', {}, 'Something went wrong'), h('p', { class: 'muted' }, msg),
      h('div', { class: 'btn-row' }, btn('Try again', retry, 'primary'), btn('Try low quality', () => { this.game.settings.graphics = 'low'; this.game.store.saveSettings(this.game.settings); retry(); }))));
    if (!this.loadingEl) { this.loadingEl = el; this.root.append(el); }
  }

  // ================================================================== title
  showTitle() {
    const g = this.game;
    g.mode = 'title';
    this.hud.classList.add('hidden');
    const has = g.store.hasSave();
    const corrupt = !has && g.store.hasCorruptSave();
    const saved = has ? g.store.load() : null;
    const finished = saved?.state.day.finished;
    const cont = btn(`${icon('moon', 22)} Continue`, () => this.onContinue(), '', has ? {} : { disabled: '', title: 'No saved day yet' });
    const newDay = btn(`${icon('sun', 22)} New Day`, () => void this.onNewDay(has), 'primary', { 'data-autofocus': '' });
    const sub = saved ? `${finished ? 'Day finished' : `${CHAPTER_NAMES[saved.state.day.chapter]} · ${formatClock(saved.state.day.minute)}`} · ${saved.state.collectedIds.length}/5 plushies` : '';
    const el = h('div', { class: 'layer' },
      h('div', { class: 'title-screen' },
        h('div', { class: 'title-inner' },
          h('div', { class: 'title-kicker', html: `${icon('paw', 18)} Enderfall · an Ellrijord slice-of-life` }),
          h('h1', { class: 'title-logo', html: 'Tsuki’s <span>Day Off</span>' }),
          h('div', { class: 'title-sub' }, 'No school, no plans — just one cosy day at home with the Kuzunoha family… and five plushies who have wandered off.'),
          h('div', { class: 'title-buttons' }, has ? cont : newDay, has ? newDay : cont,
            btn(`${icon('gear', 22)} Settings`, () => this.settingsView.open()),
            btn(`${icon('heart', 22)} Credits`, () => this.openCredits())),
          saved ? h('div', { class: 'title-note muted' }, `Saved day: ${sub}`) : null,
          corrupt ? h('div', { class: 'title-note' }, 'Your previous save could not be read, so a fresh day is ready. (Settings were kept.)') : null,
          g.store.available ? null : h('div', { class: 'title-note' }, 'Browser storage is unavailable: progress will last for this session only.'),
          g.app.avatar.kind === 'placeholder'
            ? h('div', { class: 'title-note', 'data-placeholder-note': '' }, `Tsuki’s character model (assets/characters/Tsuki.glb) could not be loaded, so a simple stand-in figure is shown. Everything else plays normally. (${g.app.avatar.status.replace(/^Placeholder avatar — /, '')})`)
            : null),
        h('div', { class: 'title-foot' }, `v${__APP_VERSION__} · Made with care by Enderfall · Original procedural art & audio`)));
    this.push({ id: 'title', el, modal: true, escCloses: false });
    g.audio.setMood('title');
  }

  private unlockAudio() { this.game.audio.unlock(); this.game.audio.applySettings(this.game.settings); }

  private async onNewDay(hasSave: boolean) {
    this.unlockAudio();
    if (hasSave && !(await this.confirm('Start a new day?', 'This replaces your saved day. Settings and your memory-game best are kept.', 'New Day', 'Cancel'))) return;
    this.pop('title');
    this.game.newGame();
  }

  private onContinue() {
    this.unlockAudio();
    const r = this.game.store.load();
    if (!r) { this.toast('No valid save found.', 'warn'); return; }
    this.pop('title');
    this.game.continueGame(r.state);
    if (r.fromBackup) this.toast('Your last save was damaged — restored the previous good save.', 'warn');
    if (r.state.day.finished) { this.game.mode = 'ending'; this.openSummary(); }
  }

  openCredits() {
    const body = h('div', { class: 'modal-body credits' });
    body.innerHTML = `
      <p><b>Tsuki’s Day Off</b> — a standalone Enderfall game set in the world of Ellrijord.</p>
      <p><b>Characters:</b> Tsuki Kuzunoha, Hana and the Kuzunoha family belong to Enderfall. Tsuki’s 3D model is the user-supplied, fully covered game-ready asset (<code>assets/characters/Tsuki.glb</code>), used unmodified.</p>
      <p><b>House:</b> rebuilt from Enderfall’s labelled floor plan and room references.</p>
      <p><b>Art:</b> all furniture, plushies, textures, icons and screens are original procedural creations made for this game.</p>
      <p><b>Audio:</b> all music and sound effects are synthesised live in your browser (WebAudio) — no recorded assets.</p>
      <p><b>Engine:</b> Three.js (MIT), TypeScript, Vite.</p>
      <p class="muted">Hana and the sibling have no supplied 3D models yet, so they appear through dialogue, notes and the things they leave around the house.</p>`;
    this.modal('credits', 'Credits', body, { iconName: 'heart', width: 'min(640px, 94vw)' });
  }

  // ================================================================== HUD
  private buildHud() {
    this.hudPhase = h('div', { class: 'phase' });
    this.hudTime = h('div', { class: 'hud-time' });
    this.hudChapter = h('div', { class: 'hud-chapter' });
    this.hudRoom = h('div', { class: 'hud-room' });
    const clock = h('div', { class: 'panel hud-clock' }, this.hudPhase, h('div', {}, this.hudChapter, this.hudTime, this.hudRoom));
    this.hudObj = h('div', { class: 'panel hud-obj' });
    this.hudPlush = h('div', { class: 'panel hud-plush', title: 'Plushies found' });
    this.hudKeys = h('div', { class: 'hud-keys' });
    this.hudCarry = h('div', { class: 'panel hud-carry' });
    this.hud.append(h('div', { class: 'hud-left' }, clock, this.hudObj), h('div', { class: 'hud-right' }, this.hudPlush, this.hudKeys, this.hudCarry));
  }

  private set(el: HTMLElement, key: string, html: string) {
    if (this.last[key] === html) return;
    this.last[key] = html;
    el.innerHTML = html;
  }

  /** Called every frame (cheap: DOM writes only on change). */
  update(dt: number) {
    const g = this.game;
    const app = g.app;
    this.dialogueView.update(dt);
    this.cooking.update(dt);
    this.pc.update(dt);
    if (this.barkEl) { this.barkTimer -= dt; if (this.barkTimer <= 0) { const b = this.barkEl; this.barkEl = null; b.classList.add('out'); setTimeout(() => b.remove(), 400); } }
    if (this.tutorialEl) {
      // wide window: right of the clock/objective column and below the plushie/key hints;
      // narrow window (the card spans the width): below both HUD columns
      const right = this.hudPlush.parentElement!.getBoundingClientRect().bottom;
      const top = Math.round(innerWidth < 900 ? Math.max(this.hudObj.getBoundingClientRect().bottom, right) + 10 : Math.max(innerHeight * 0.18, right + 10));
      if (this.tutorialEl.style.top !== `${top}px`) this.tutorialEl.style.top = `${top}px`;
    }
    if (this.tutorialEl) { this.tutorialTimer -= dt; if (this.tutorialTimer <= 0 || (g.app.input.pressed('interact') && this.tutorialTimer < 8)) this.closeTutorial(); }

    const playing = g.mode === 'play';
    const showHud = playing && g.settings.showHud && !this.hudHidden && !g.director.busy;
    this.hud.classList.toggle('hidden', !showHud);
    if (playing) {
      const s = g.state;
      const minute = g.clock.minute;
      const dusk = app.lighting.sample.dusk;
      const phase = dusk > 0.6 ? 'moon' : minute > 16 * 60 + 20 ? 'sun' : 'sun';
      this.set(this.hudPhase, 'phase', icon(phase, 30));
      this.hudPhase.style.background = dusk > 0.6 ? '#3d3a66' : minute > 16 * 60 + 20 ? '#f7d3a8' : '#cfe3f4';
      this.set(this.hudTime, 'time', formatClock(minute));
      this.set(this.hudChapter, 'chapter', esc(CHAPTER_NAMES[g.clock.chapter]));
      const room = g.lastRoom ? ROOM_BY_ID[g.lastRoom].name : '';
      this.set(this.hudRoom, 'room', esc(room));
      const pin = s.pinnedQuest as QuestId | null;
      if (pin && QUEST_BY_ID[pin]) {
        const d = QUEST_BY_ID[pin];
        const prog = d.target > 1 ? `<div class="obj-prog">${g.quests.progress(pin)}/${d.target}</div>` : '';
        const stage = pin === 'breakfast_together' ? `<div class="obj-prog">${esc(this.breakfastStage())}</div>` : '';
        this.set(this.hudObj, 'obj', `${icon('pin', 18)}<div><div class="obj-title">${esc(d.title)}</div><div class="obj-prog">${esc(d.desc)}</div>${prog}${stage}</div>`);
        this.hudObj.style.display = '';
      } else { this.hudObj.style.display = 'none'; this.last.obj = ''; }
      const dots = PLUSH_IDS.map((p) => `<span class="dot ${g.collected(p) ? 'got' : ''}">${g.collected(p) ? icon(p, 18) : ''}</span>`).join('');
      this.set(this.hudPlush, 'plush', `<span class="dots">${dots}</span><span>${g.plushCount}/5</span><span class="sr-only">plushies found</span>`);
      const b = g.settings.bindings;
      this.set(this.hudKeys, 'keys', `<kbd>${keyLabel(b.journal[0])}</kbd> Journal · <kbd>${keyLabel(b.map[0])}</kbd> Map · <kbd>${keyLabel(b.hint[0])}</kbd> Hint · <kbd>${keyLabel(b.pause[0])}</kbd> Menu`);
      const carry = s.world.props.carry;
      this.set(this.hudCarry, 'carry', carry ? `${icon(carry === 'can' ? 'leaf' : 'book', 18)} Carrying: ${carry === 'can' ? 'watering can' : 'Hana’s book'}` : '');
      this.hudCarry.style.display = carry ? '' : 'none';
      this.updatePrompt();
      if (!app.paused && !g.director.busy) this.gameplayKeys();
    } else this.prompt.classList.add('hidden');
  }

  private breakfastStage(): string {
    const g = this.game;
    const c = g.state.cooking;
    if (!g.flag('breakfast.invited')) return 'Talk to Hana in the kitchen.';
    if (c.stage === 'none') return 'Choose a recipe.';
    if (c.stage === 'gather') return `Gather ingredients (${c.gathered.length}/3).`;
    if (c.stage === 'prepare') return `Cook: step ${c.stepIndex + 1} of 3.`;
    if (c.stage === 'plate') return 'Plate it up and serve!';
    return 'Breakfast is on the table!';
  }

  private updatePrompt() {
    const g = this.game;
    const t = g.interactor.current;
    const a = g.action;
    const key = keyLabel(g.settings.bindings.interact[0]);
    const playing = !g.app.paused && !g.director.busy;
    if (a) {
      const k = Math.min(1, a.t / a.dur);
      const ring = `<svg class="ring" viewBox="0 0 36 36"><circle cx="18" cy="18" r="16" fill="none" stroke="#f7d3dc" stroke-width="3"/><circle cx="18" cy="18" r="16" fill="none" stroke="#e8849f" stroke-width="3" stroke-dasharray="${(k * 100.5).toFixed(1)} 100.5"/></svg>`;
      this.prompt.innerHTML = `<span class="key">${ring}${key}</span><span>${esc(a.label)}…${a.hold ? ' <span class="reason">(hold)</span>' : ''}</span>`;
      this.prompt.classList.remove('hidden', 'blocked');
      this.last.prompt = '';
      return;
    }
    if (!t || !playing) { this.prompt.classList.add('hidden'); this.last.prompt = ''; return; }
    const html = t.blocked
      ? `<span class="key">${key}</span><span>${esc(t.label)} <span class="reason">— ${esc(t.blocked)}</span></span>`
      : `<span class="key">${key}</span><span>${esc(t.label)}</span>`;
    this.prompt.classList.toggle('blocked', !!t.blocked);
    this.prompt.classList.toggle('hc', g.settings.highContrastPrompts);
    if (this.last.prompt !== html) { this.prompt.innerHTML = html; this.last.prompt = html; }
    this.prompt.classList.remove('hidden');
  }

  private gameplayKeys() {
    const g = this.game;
    const input = g.app.input;
    if (input.pressed('pause')) return this.openPause();
    if (input.pressed('journal')) return this.journal.open('today');
    if (input.pressed('collection')) return this.journal.open('plushies');
    if (input.pressed('map')) return this.map.open();
    if (input.pressed('hint')) g.director.hint();
    if (input.pressed('recenter')) g.app.cam.recenterSmooth(g.player.yaw);
    if (input.pressed('hideHud')) { this.hudHidden = !this.hudHidden; this.toast(this.hudHidden ? 'HUD hidden — press again to show' : 'HUD shown', 'info'); }
    if (input.pressed('camera')) {
      g.settings.cameraMode = g.settings.cameraMode === 'third' ? 'first' : 'third';
      g.app.cam.mode = g.settings.cameraMode;
      if (g.settings.cameraMode === 'third') g.app.cam.recenter(g.player.yaw);
      g.store.saveSettings(g.settings);
      this.toast(g.settings.cameraMode === 'first' ? 'First-person view' : 'Third-person view', 'info');
    }
  }

  // ================================================================== toasts, barks, cards, fades
  toast(text: string, kind: 'info' | 'collect' | 'memory' | 'task' | 'warn' = 'info', iconName?: string) {
    const el = h('div', { class: `toast ${kind}` });
    el.innerHTML = `${iconName ? icon(iconName, 22) : kind === 'warn' ? '' : icon(kind === 'task' ? 'check' : kind === 'memory' ? 'sparkle' : 'paw', 20)}<span>${esc(text)}</span>`;
    this.toasts.append(el);
    while (this.toasts.children.length > 4) this.toasts.firstElementChild?.remove();
    this.announcer.textContent = text;
    const life = kind === 'warn' ? 5200 : 3200;
    setTimeout(() => { el.classList.add('out'); setTimeout(() => el.remove(), 420); }, life);
  }

  bark(text: string) {
    if (this.dialogueView.isOpen) return;
    if (this.barkEl) this.barkEl.remove();
    this.barkEl = h('div', { class: 'bark', role: 'status' });
    this.barkEl.innerHTML = `<span class="who">Tsuki:</span>${esc(text)}`;
    this.root.insertBefore(this.barkEl, this.fadeEl);
    this.barkTimer = Math.min(6.5, 2.4 + text.length * 0.045);
    // a line Tsuki says wins over the welcome card if they would cover each other (short or
    // large-text windows); the same keys stay listed in the HUD hint bar
    if (this.tutorialEl) {
      const a = this.barkEl.getBoundingClientRect(), b = this.tutorialEl.getBoundingClientRect();
      if (a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom) this.closeTutorial();
    }
    this.announcer.textContent = `Tsuki: ${text}`;
  }

  chapterCard(name: string, time: string) {
    const el = h('div', { class: 'chapter-card' }, h('div', { class: 'c1' }, time), h('div', { class: 'c2' }, name));
    this.root.insertBefore(el, this.fadeEl);
    this.announcer.textContent = `${name}, ${time}`;
    setTimeout(() => el.remove(), 3700);
  }

  endCard(text: string): Promise<void> {
    return new Promise((res) => {
      const el = h('div', { class: 'end-card' }, h('div', {}, text));
      this.root.append(el);
      setTimeout(() => { el.remove(); res(); }, this.game.settings.reduceMotion ? 1200 : 3000);
    });
  }

  fade(to: number, ms: number): Promise<void> {
    const el = this.fadeEl;
    el.style.transitionDuration = `${ms}ms`;
    el.classList.toggle('block', to > 0.5);
    // force style flush so the transition runs from the current value
    void el.offsetWidth;
    el.style.opacity = String(to);
    return new Promise((r) => setTimeout(r, ms + 20));
  }

  clearBark() { if (this.barkEl) { this.barkEl.remove(); this.barkEl = null; } }

  vignette(on: boolean) { this.vignetteEl.classList.toggle('on', on); }

  caption(text: string | null, action = 'Continue') {
    this.captionEl?.remove();
    this.captionEl = null;
    if (!text) return;
    this.captionEl = h('div', { class: 'panel caption' },
      h('div', { class: 'cap-text' }, text),
      h('div', { class: 'cap-hint', html: `<kbd>${keyLabel(this.game.settings.bindings.interact[0])}</kbd> ${esc(action)}` }));
    this.root.insertBefore(this.captionEl, this.fadeEl);
  }

  tutorialCard() {
    if (this.game.tutorial('controls')) return;
    this.game.setTutorial('controls');
    const b = this.game.settings.bindings;
    const k = (a: keyof typeof b) => `<kbd>${keyLabel(b[a][0])}</kbd>`;
    this.tutorialEl = h('div', { class: 'panel stitched tutorial', role: 'status' });
    this.tutorialEl.innerHTML = `<b>Welcome home, Tsuki!</b><div class="keys">
      <span>${k('forward')}${k('left')}${k('back')}${k('right')} Move</span><span>${k('run')} Jog</span>
      <span>Click the view or hold right mouse to look</span><span>${k('interact')} Interact</span>
      <span>${k('journal')} Journal</span><span>${k('map')} Map</span><span>${k('hint')} Hint</span><span>${k('camera')} Camera</span></div>
      <span class="muted">Open the curtains or head out of your room to start the day.</span>`;
    this.root.insertBefore(this.tutorialEl, this.fadeEl);
    this.tutorialTimer = 11;
  }
  private closeTutorial() { this.tutorialEl?.remove(); this.tutorialEl = null; }

  applyTextScale() {
    document.documentElement.style.setProperty('--ts', String(this.game.settings.textScale));
    document.documentElement.classList.toggle('reduce-motion', this.game.settings.reduceMotion);
  }

  // ================================================================== pause
  openPause() {
    const g = this.game;
    if (this.has('pause')) return;
    const saveBtn = btn(`${icon('check', 20)} Save game`, () => { const ok = g.saveNow('manual'); this.toast(ok ? 'Game saved.' : (g.store.lastError ?? 'Could not save.'), ok ? 'task' : 'warn'); });
    const body = h('div', { class: 'modal-body' },
      h('div', { class: 'title-buttons', style: 'align-items:stretch' },
        btn(`${icon('paw', 20)} Resume`, () => { this.pop('pause'); g.app.input.requestPointerLock(); }, 'primary', { 'data-autofocus': '' }),
        btn(`${icon('journal', 20)} Journal`, () => this.journal.open('today')),
        btn(`${icon('map', 20)} Map`, () => this.map.open()),
        btn(`${icon('gear', 20)} Settings`, () => this.settingsView.open()),
        saveBtn,
        btn(`${icon('note', 20)} Export / import save`, () => this.openSaveTools()),
        btn(`${icon('moon', 20)} Return to title`, () => void this.toTitle())),
      h('p', { class: 'muted', style: 'font-size:.85em;margin-top:1em' }, `Day ${g.state.day.dayNumber} · ${CHAPTER_NAMES[g.clock.chapter]} · ${formatClock(g.clock.minute)} · The clock is paused while this menu is open.`));
    this.modal('pause', 'Paused', body, { iconName: 'paw', width: 'min(420px, 94vw)' });
  }

  private async toTitle() {
    const g = this.game;
    if (!(await this.confirm('Return to the title screen?', 'Your day will be saved first.', 'Save & return', 'Stay'))) return;
    g.saveNow('title');
    while (this.layers.length) this.pop();
    g.dialogue.cancel();
    g.director.onStateApplied();
    g.app.cam.setShot(null);
    g.app.avatarHidden = false;
    this.caption(null);
    this.vignette(false);
    g.mode = 'title';
    this.showTitle();
  }

  openSaveTools() {
    const g = this.game;
    const ta = h('textarea', { rows: '6', style: 'width:100%;font-family:monospace;font-size:12px;border-radius:10px;border:2px solid var(--line-strong);padding:.5em', 'aria-label': 'Save data', spellcheck: 'false' }) as HTMLTextAreaElement;
    const msg = h('div', { class: 'muted', style: 'min-height:1.4em;margin:.4em 0' });
    const body = h('div', { class: 'modal-body' },
      h('p', { class: 'muted' }, 'Copy your save to keep it somewhere safe, or paste a save to load it. Imported saves are checked carefully — unknown data is ignored.'),
      ta, msg,
      h('div', { class: 'btn-row', style: 'justify-content:flex-start' },
        btn('Export current day', () => { g.syncPlayerToState(); ta.value = g.store.exportJSON(g.state); ta.select(); msg.textContent = 'Copied into the box above (select all and copy).'; }),
        btn('Download file', () => {
          g.syncPlayerToState();
          const blob = new Blob([g.store.exportJSON(g.state)], { type: 'application/json' });
          const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'tsukis-day-off-save.json'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 2000);
        }),
        btn('Import from box', async () => {
          const r = g.store.importJSON(ta.value);
          msg.textContent = r.message;
          if (!r.ok || !r.state) return;
          if (!(await this.confirm('Load this save?', 'Your current day will be replaced.', 'Load', 'Cancel'))) return;
          while (this.layers.length) this.pop();
          g.continueGame(r.state);
          g.saveNow('import');
        })));
    this.modal('savetools', 'Save data', body, { iconName: 'note', width: 'min(620px, 94vw)' });
  }

  // ================================================================== minigame / PC entry points
  openCooking(practice: boolean) { this.cooking.open(practice); }
  openPC() { this.pc.open(); }

  // ================================================================== summary
  openSummary() {
    const g = this.game;
    const s = g.state.summary ?? g.director.computeSummary();
    const stat = (k: string, v: string) => `<div class="stat"><div class="k">${esc(k)}</div><div class="v">${v}</div></div>`;
    const recipe = s.recipe ? `${esc(RECIPES[s.recipe].name)} <span style="color:var(--gold)">${'★'.repeat(s.stars)}</span>` : '—';
    const mem = s.memoryMoves !== null ? `${s.memoryMoves} moves${s.memoryTimeMs !== null ? ` · ${fmtTime(s.memoryTimeMs)}` : ''}` : '—';
    const chores = s.chores.length ? s.chores.map((c) => esc(QUEST_BY_ID[c]?.summary ?? QUEST_BY_ID[c]?.title ?? c)).join('<br>') : 'A real day off — no chores at all.';
    const shelf = PLUSH_IDS.map((p) => `<span title="${esc(PLUSH_INFO[p].name)}">${icon(p, 44)}</span>`).join('');
    const stickers = STICKERS.filter((st) => s.stickers.includes(st.id)).map((st) => `<div class="sticker got">${icon(st.icon, 34)}<div class="sn">${esc(st.name)}</div></div>`).join('');
    const memories = s.memories.map((m) => esc(MEMORY_BY_ID[m]?.title ?? m)).join(' · ');
    const body = h('div', { class: 'modal-body' });
    body.innerHTML = `
      <h1>A day well spent</h1>
      <div class="line">${esc(s.line)}</div>
      <div class="shelf-row">${shelf}</div>
      <div class="stat-grid">
        ${stat('Plushies home', `${s.plushies}/5`)}
        ${stat('Breakfast', recipe)}
        ${stat('Memory Match best', mem)}
        ${stat('Chores', `${s.chores.length} of ${CHORE_IDS.length}`)}
        ${stat('Rooms explored', `${s.roomsVisited} of 11`)}
        ${stat('Bedtime', formatClock(s.finishedMinute))}
      </div>
      <h3>Helping out</h3><p class="muted">${chores}</p>
      <h3>Memories</h3><p class="muted">${memories || '—'}</p>
      <h3>Scrapbook stickers (${s.stickers.length})</h3><div class="stickers">${stickers}</div>`;
    const row = h('div', { class: 'btn-row' },
      btn('Keep exploring', () => { while (this.layers.length) this.pop(); g.director.keepExploring(); }, 'primary', { 'data-autofocus': '' }),
      btn('Scrapbook', () => this.journal.open('memories')),
      btn('Replay day', async () => {
        if (!(await this.confirm('Start a new day?', 'Plushies, chores and memories reset. Settings and your memory-game best are kept.', 'New day', 'Cancel'))) return;
        while (this.layers.length) this.pop();
        g.app.cam.setShot(null); g.app.avatarHidden = false; this.vignette(false);
        g.newGame();
      }),
      btn('Title', () => { while (this.layers.length) this.pop(); g.app.cam.setShot(null); g.app.avatarHidden = false; this.showTitle(); }));
    body.append(row);
    this.modal('summary', 'Goodnight, Tsuki', body, { cls: 'summary', iconName: 'moon', escCloses: false, noClose: true });
  }
}

declare const __APP_VERSION__: string;
