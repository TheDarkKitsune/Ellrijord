import type { UI } from './UI';
import { h, btn, esc, fmtTime } from './dom';
import { icon } from './icons';
import { MemoryBoard, DIFFICULTY, ICON_NAMES, type Difficulty } from '../minigames/memoryLogic';
import { PLUSH_IDS } from '../data/ids';
import { PLUSH_INFO } from '../world/plush';
import { PLUSH_HINTS } from '../data/hints';
import { MEMORIES } from '../data/quests';

type Screen = 'desktop' | 'memory-menu' | 'memory' | 'notes' | 'album' | 'photos';

/**
 * Tsuki's desk PC: a cosy pastel desktop (not an OS imitation) with Memory Match, notes,
 * the plushie album and photo memories. Memory Match is fully keyboard + mouse playable.
 */
export class PCView {
  private screen: Screen = 'desktop';
  private body!: HTMLElement;
  private titleEl!: HTMLElement;
  private board: MemoryBoard | null = null;
  private startTime = 0;
  private elapsedMs = 0;
  private running = false;
  private peekUsed = false;
  private assisted = false;
  private focusIdx = 0;
  private lockTimer: number | null = null;
  private previewTimer: number | null = null;
  private won = false;
  private statsEl: HTMLElement | null = null;
  private gridEl: HTMLElement | null = null;
  private showAll = false;

  constructor(private ui: UI) {}

  open() {
    if (this.ui.has('pc')) return;
    this.screen = 'desktop';
    this.body = h('div', { class: 'modal-body' });
    const layer = this.ui.modal('pc', 'Kuzunoha-PC', this.body, {
      cls: 'pc', iconName: 'heart', width: 'min(1000px, 96vw)', escCloses: false,
      onKey: (e) => this.onKey(e),
      onClose: () => { this.stopTimers(); this.ui.game.director.afterModal(); },
    });
    this.titleEl = layer.el.querySelector('.modal-head h2') as HTMLElement;
    this.ui.game.audio.play('blip');
    this.render();
  }

  private go(s: Screen) { this.stopTimers(); this.screen = s; this.ui.game.audio.play('click'); this.render(); }

  private stopTimers() {
    if (this.lockTimer !== null) { clearTimeout(this.lockTimer); this.lockTimer = null; }
    if (this.previewTimer !== null) { clearTimeout(this.previewTimer); this.previewTimer = null; }
    this.running = false;
  }

  private onKey(e: KeyboardEvent): boolean {
    if (e.key === 'Escape') {
      if (this.screen === 'desktop') { this.ui.pop('pc'); return true; }
      if (this.screen === 'memory' && this.board && !this.won && this.board.moves > 0) { void this.leaveGame(); return true; }
      this.go(this.screen === 'memory' ? 'memory-menu' : 'desktop');
      return true;
    }
    if (this.screen === 'memory' && this.gridEl && ['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].includes(e.key)) {
      const cols = DIFFICULTY[this.board!.difficulty].cols;
      const n = this.board!.cards.length;
      const d = e.key === 'ArrowLeft' ? -1 : e.key === 'ArrowRight' ? 1 : e.key === 'ArrowUp' ? -cols : cols;
      this.focusIdx = (this.focusIdx + d + n) % n;
      (this.gridEl.children[this.focusIdx] as HTMLElement).focus();
      return true;
    }
    return false;
  }

  private async leaveGame() {
    if (await this.ui.confirm('Leave this round?', 'Your progress on this board won’t be kept.', 'Leave', 'Keep playing')) this.go('memory-menu');
  }

  private render() {
    const b = this.body;
    b.innerHTML = '';
    this.statsEl = null; this.gridEl = null;
    const back = (to: Screen = 'desktop') => btn('← Back', () => this.go(to), 'small');
    const titles: Record<Screen, string> = { desktop: 'Kuzunoha-PC', 'memory-menu': 'Memory Match', memory: 'Memory Match', notes: 'My Notes', album: 'Plushie Album', photos: 'Photos' };
    this.titleEl.textContent = titles[this.screen];
    if (this.screen === 'desktop') {
      const g = this.ui.game;
      const desk = h('div', { class: 'desktop' });
      const ic = (name: string, label: string, to: Screen | (() => void), badge = '') => {
        const el = h('button', { class: 'desk-icon', type: 'button' });
        el.innerHTML = `${icon(name, 48)}<span>${esc(label)}</span>${badge ? `<span class="muted" style="font-size:.8em">${esc(badge)}</span>` : ''}`;
        el.addEventListener('click', () => (typeof to === 'function' ? to() : this.go(to)));
        return el;
      };
      const radioOn = g.audio.musicMood !== 'off';
      desk.append(
        ic('cards', 'Memory Match', 'memory-menu', g.state.memory.completed ? `Best: ${g.state.memory.bestMoves ?? '—'} moves` : 'New!'),
        ic('note', 'My Notes', 'notes'),
        ic('paw', 'Plushie Album', 'album', `${g.plushCount}/5`),
        ic('camera', 'Photos', 'photos'),
        ic('music', g.audio.ready ? (radioOn ? 'Radio: on' : 'Radio: off') : 'Radio', () => { if (!g.audio.ready) { this.ui.toast('Sound starts after you click Start on the title screen.', 'info'); return; } g.audio.setMood(radioOn ? 'off' : (g.clock.chapter === 'evening' || g.clock.chapter === 'bedtime' ? 'evening' : 'day')); this.render(); }));
      (desk.firstElementChild as HTMLElement).setAttribute('data-autofocus', '');
      b.append(h('p', { class: 'muted', style: 'margin:.2em 0 0' }, `Hi Tsuki! ${g.state.memory.completed ? 'Your memory is officially amazing.' : 'Ready for a memory challenge?'}`), desk,
        h('div', { class: 'btn-row', style: 'justify-content:flex-end' }, btn('Turn off the screen', () => this.ui.pop('pc'), 'small')));
    } else if (this.screen === 'memory-menu') this.renderMenu(b, back);
    else if (this.screen === 'memory') this.renderGame(b);
    else if (this.screen === 'notes') this.renderNotes(b, back);
    else if (this.screen === 'album') this.renderAlbum(b, back);
    else this.renderPhotos(b, back);
    requestAnimationFrame(() => (b.querySelector<HTMLElement>('[data-autofocus]') ?? b.querySelector<HTMLElement>('button'))?.focus({ preventScroll: true }));
  }

  private renderMenu(b: HTMLElement, back: (to?: Screen) => HTMLElement) {
    const g = this.ui.game;
    const m = g.state.memory;
    b.append(h('p', {}, 'Flip two cards at a time and find all the pairs. No timer pressure — take as long as you like!'));
    const row = h('div', { class: 'title-buttons', style: 'align-items:stretch;max-width:420px' });
    (['standard', 'easy', 'hard'] as Difficulty[]).forEach((d, i) => row.append(btn(esc(DIFFICULTY[d].label), () => this.startGame(d), i === 0 ? 'primary' : '', i === 0 ? { 'data-autofocus': '' } : {})));
    b.append(row);
    b.append(h('p', { class: 'muted' }, m.bestMoves !== undefined ? `Personal best: ${m.bestMoves} moves${m.bestTimeMs !== undefined ? ` in ${fmtTime(m.bestTimeMs)}` : ''} · Rounds played: ${m.plays}` : 'No personal best yet.'));
    if (g.settings.memoryAssist) b.append(h('p', { class: 'muted' }, 'Memory assist is on: every board starts with a peek and mismatches stay visible longer.'));
    b.append(h('div', { class: 'btn-row', style: 'justify-content:flex-start' }, back('desktop')));
  }

  private startGame(d: Difficulty) {
    const g = this.ui.game;
    this.stopTimers();
    const seed = (g.state.memory.plays + 1) * 7919 + g.state.day.dayNumber * 104729 + (d === 'hard' ? 3 : d === 'easy' ? 1 : 2);
    this.board = new MemoryBoard(d, seed);
    this.elapsedMs = 0; this.startTime = 0; this.running = false; this.won = false; this.focusIdx = 0;
    this.assisted = false;
    this.screen = 'memory';
    const preview = DIFFICULTY[d].preview || (g.settings.memoryAssist ? 2600 : 0);
    if (preview) {
      this.showAll = true;
      this.board.locked = true;
      this.previewTimer = window.setTimeout(() => { this.showAll = false; if (this.board) this.board.locked = false; this.previewTimer = null; this.paint(); }, g.settings.reduceMotion ? preview : preview);
    }
    this.render();
  }

  private renderGame(b: HTMLElement) {
    const board = this.board!;
    const d = DIFFICULTY[board.difficulty];
    this.statsEl = h('div', { class: 'mem-bar', role: 'status' });
    const peek = btn(`${icon('sparkle', 18)} Peek`, () => this.peek(), 'small', this.peekUsed ? { disabled: '', title: 'One peek per session' } : { title: 'Show every card for a moment (once per session)' });
    const restart = btn('Restart', async () => { if (board.moves === 0 || await this.ui.confirm('Restart this board?', 'You’ll get a fresh shuffle.', 'Restart', 'Keep playing')) this.startGame(board.difficulty); }, 'small');
    b.append(h('div', { style: 'display:flex;gap:.5em;align-items:center;flex-wrap:wrap' }, this.statsEl, h('span', { style: 'flex:1' }), peek, restart, btn('← Back', () => (board.moves > 0 && !this.won ? void this.leaveGame() : this.go('memory-menu')), 'small')));
    const grid = h('div', { class: 'mem-grid', role: 'grid', 'aria-label': `Memory board, ${d.cols} by ${d.rows}` });
    const cardW = Math.min(118, Math.floor((Math.min(window.innerWidth * 0.9, 940) - 60) / d.cols) - 12, Math.floor((window.innerHeight * 0.62) / d.rows / 1.34));
    grid.style.gridTemplateColumns = `repeat(${d.cols}, ${cardW}px)`;
    board.cards.forEach((c, i) => {
      const el = h('button', { class: 'mem-card', type: 'button', 'data-autofocus': i === this.focusIdx ? '' : undefined });
      el.innerHTML = `<div class="in"><div class="face back"></div><div class="face front">${icon(c.icon, Math.round(cardW * 0.55))}<span class="lbl">${esc(ICON_NAMES[c.icon])}</span></div></div>`;
      el.addEventListener('click', () => this.flip(i));
      el.addEventListener('focus', () => { this.focusIdx = i; });
      grid.append(el);
    });
    this.gridEl = grid;
    b.append(grid);
    if (this.won) b.append(this.winCard());
    this.paint();
  }

  private peek() {
    if (this.peekUsed || !this.board || this.won) return;
    this.peekUsed = true;
    this.assisted = true;
    this.showAll = true;
    this.board.locked = true;
    this.ui.game.audio.play('sticker');
    this.render();
    this.previewTimer = window.setTimeout(() => { this.showAll = false; if (this.board && !this.board.pending) this.board.locked = false; this.previewTimer = null; this.paint(); }, 1600);
  }

  private flip(i: number) {
    const board = this.board;
    if (!board || this.won) return;
    const g = this.ui.game;
    const r = board.select(i);
    if (r.kind === 'ignored') return;
    if (!this.running) { this.running = true; this.startTime = performance.now(); }
    g.audio.play('card');
    if (r.kind === 'match') {
      setTimeout(() => g.audio.play('match'), 120);
      if (r.win) this.win();
    } else if (r.kind === 'mismatch') {
      const delay = g.settings.memoryAssist ? 1400 : 700;
      this.lockTimer = window.setTimeout(() => { board.resolveMismatch(); g.audio.play('flip', 0.6); this.lockTimer = null; this.paint(); }, delay);
    }
    this.paint();
  }

  private win() {
    const g = this.ui.game;
    const board = this.board!;
    this.running = false;
    this.elapsedMs = performance.now() - this.startTime;
    this.won = true;
    g.audio.play('success');
    g.director.memoryCompleted({ difficulty: board.difficulty, moves: board.moves, timeMs: Math.round(this.elapsedMs), assisted: this.assisted || g.settings.memoryAssist || board.difficulty === 'easy' });
    setTimeout(() => { if (this.screen === 'memory') this.render(); }, g.settings.reduceMotion ? 50 : 650);
  }

  private winCard(): HTMLElement {
    const g = this.ui.game;
    const board = this.board!;
    const m = g.state.memory;
    const best = m.bestMoves === board.moves && m.bestTimeMs === Math.round(this.elapsedMs);
    const card = h('div', { class: 'panel stitched', style: 'margin-top:1em;padding:1em 1.3em;text-align:center', role: 'status' });
    card.innerHTML = `<h2 style="margin:.1em 0">${icon('star', 30)} All ${board.pairs} pairs found!</h2>
      <p><b>${board.moves}</b> moves · <b>${fmtTime(this.elapsedMs)}</b>${best ? ' · <b style="color:var(--rose)">New personal best!</b>' : m.bestMoves !== undefined ? ` · Best: ${m.bestMoves} moves` : ''}</p>
      <p class="muted">See? My memory is amazing. Except when I forget where I put things. That doesn’t count.</p>`;
    card.append(h('div', { class: 'btn-row' }, btn('Play again', () => this.startGame(board.difficulty), 'primary', { 'data-autofocus': '' }), btn('Other boards', () => this.go('memory-menu')), btn('Close the PC', () => this.ui.pop('pc'))));
    return card;
  }

  private paint() {
    const board = this.board;
    if (!board || !this.gridEl) return;
    board.cards.forEach((c, i) => {
      const el = this.gridEl!.children[i] as HTMLButtonElement;
      const up = this.showAll || c.status !== 'hidden';
      el.classList.toggle('up', up);
      el.classList.toggle('matched', c.status === 'matched');
      el.setAttribute('aria-label', c.status === 'matched' ? `${ICON_NAMES[c.icon]}, matched` : up ? `${ICON_NAMES[c.icon]}, face up` : `Card ${i + 1}, face down`);
      el.disabled = false;
      el.setAttribute('aria-disabled', String(c.status === 'matched'));
    });
    this.paintStats();
  }

  private paintStats() {
    if (!this.statsEl || !this.board) return;
    const t = this.won ? this.elapsedMs : this.running ? performance.now() - this.startTime : 0;
    this.statsEl.innerHTML = `<span>${icon('cards', 20)} Moves: ${this.board.moves}</span><span>Pairs: ${this.board.matchedPairs}/${this.board.pairs}</span><span>Time: ${fmtTime(t)}</span>${this.showAll ? '<span style="color:var(--rose)">Memorise!</span>' : ''}`;
  }

  update(_dt: number) { if (this.screen === 'memory' && this.running) this.paintStats(); }

  private renderNotes(b: HTMLElement, back: (to?: Screen) => HTMLElement) {
    const g = this.ui.game;
    const left = PLUSH_IDS.filter((p) => !g.collected(p));
    const lines = [
      '<b>Day-off plan</b> (very official)',
      `1. Breakfast with Hana ${g.quests.done('breakfast_together') ? '✓' : ''}`,
      `2. Plushie investigation — ${g.plushCount}/5 safe ${g.plushCount === 5 ? '✓' : ''}`,
      `3. Beat my memory record ${g.state.memory.completed ? '✓' : ''}`,
      '4. Relax. Professionally.',
      '',
      left.length ? `<b>Clues</b><br>${left.map((p) => `• ${esc(PLUSH_HINTS[p][0])}`).join('<br>')}` : '<b>Case closed.</b> All five suspects returned to the shelf. Nobody is going on any more adventures.',
      '',
      `<span class="muted">P.S. Don’t forget: Hana’s poetry book goes back on her shelf. Probably.</span>`,
    ];
    b.append(h('div', { class: 'panel', style: 'padding:1em 1.3em;background:#fffdf3', html: lines.join('<br>') }), h('div', { class: 'btn-row', style: 'justify-content:flex-start' }, back()));
  }

  private renderAlbum(b: HTMLElement, back: (to?: Screen) => HTMLElement) {
    const g = this.ui.game;
    const grid = h('div', { class: 'grid-cards' });
    for (const id of PLUSH_IDS) {
      const got = g.collected(id);
      grid.append(h('div', { class: `plush-card ${got ? '' : 'missing'}`, html: `<div class="pic">${icon(id, 64)}</div><div class="nm">${got ? esc(PLUSH_INFO[id].name) : '???'}</div><div class="ds">${got ? esc(PLUSH_INFO[id].desc) : 'Missing! Last seen… somewhere.'}</div>` }));
    }
    b.append(grid, h('div', { class: 'btn-row', style: 'justify-content:flex-start' }, back()));
  }

  private renderPhotos(b: HTMLElement, back: (to?: Screen) => HTMLElement) {
    const g = this.ui.game;
    const photos = MEMORIES.filter((m) => g.state.memories.includes(m.id));
    if (!photos.length) b.append(h('p', { class: 'muted' }, 'No photos yet. Maybe I should look at the family pictures around the house.'));
    const grid = h('div', { class: 'grid-cards', style: 'grid-template-columns:repeat(auto-fill,minmax(240px,1fr))' });
    for (const m of photos) grid.append(h('div', { class: 'mem-entry', html: `${icon(m.icon, 34)}<div><b>${esc(m.title)}</b><div class="muted" style="font-size:.9em">${esc(m.desc)}</div></div>` }));
    b.append(grid, h('div', { class: 'btn-row', style: 'justify-content:flex-start' }, back()));
  }
}
