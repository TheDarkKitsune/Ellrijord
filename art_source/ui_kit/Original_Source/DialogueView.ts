import type { UI } from './UI';
import { h, btn, esc } from './dom';
import { icon } from './icons';
import { SPEAKERS } from '../dialogue/types';
import type { DialogueLine } from '../dialogue/DialogueRunner';
import { keyLabel } from '../data/settings';

/**
 * Bottom dialogue panel: speaker plate, typewriter reveal (speed / instant text settings),
 * choices (mouse, number keys, arrows), history log, skip and auto-advance.
 * The first key press is ignored if it is a key-repeat of the key that opened the panel.
 */
export class DialogueView {
  isOpen = false;
  private el: HTMLElement;
  private speakerEl: HTMLElement;
  private textEl: HTMLElement;
  private choicesEl: HTMLElement;
  private nextEl: HTMLElement;
  private historyEl: HTMLElement | null = null;
  private line: DialogueLine | null = null;
  private full = '';
  private shown = 0;
  private sel = 0;
  private openedAt = 0;
  private autoTimer = 0;
  private skipping = false;
  private mandatory = false;

  constructor(private ui: UI) {
    this.speakerEl = h('div', { class: 'speaker' });
    this.textEl = h('div', { class: 'text', 'aria-live': 'polite' });
    this.choicesEl = h('div', { class: 'choices', role: 'group', 'aria-label': 'Choices' });
    this.nextEl = h('div', { class: 'next', html: '▼', 'aria-hidden': 'true' });
    const tools = h('div', { class: 'tools' },
      btn('Log', () => this.toggleHistory(), 'small', { 'aria-label': 'Dialogue history' }),
      btn('Skip', () => this.skip(), 'small', { 'aria-label': 'Skip to the next choice' }));
    const panel = h('div', { class: 'panel stitched' }, this.speakerEl, tools, this.textEl, this.choicesEl, this.nextEl);
    panel.addEventListener('click', (e) => { if ((e.target as HTMLElement).closest('button')) return; this.primary(); });
    this.el = h('div', { class: 'layer' }, h('div', { class: 'dialogue', role: 'dialog', 'aria-label': 'Conversation' }, panel));
  }

  open() {
    if (this.isOpen) return;
    this.isOpen = true;
    this.ui.clearBark();
    this.openedAt = performance.now();
    this.skipping = false;
    this.ui.push({ id: 'dialogue', el: this.el, modal: true, escCloses: false, onKey: (e) => this.onKey(e), onClose: () => { this.isOpen = false; this.closeHistory(); } });
  }

  hide() { if (this.isOpen) this.ui.pop('dialogue'); this.isOpen = false; this.line = null; }

  show(l: DialogueLine, mandatory: boolean) {
    this.line = l;
    this.mandatory = mandatory;
    const sp = SPEAKERS[l.speaker];
    if (l.speaker === 'narration') { this.speakerEl.className = 'speaker none'; }
    else {
      this.speakerEl.className = 'speaker';
      this.speakerEl.innerHTML = `${icon(sp.emblem, 22)}<span style="color:${sp.color}">${esc(sp.name)}</span>`;
    }
    this.textEl.classList.toggle('narration', l.speaker === 'narration');
    this.full = l.text;
    const s = this.ui.game.settings;
    this.shown = s.instantText || this.skipping ? this.full.length : 0;
    this.textEl.textContent = this.full.slice(0, this.shown);
    this.choicesEl.innerHTML = '';
    this.sel = 0;
    this.autoTimer = 0;
    this.renderChoices();
    if (this.skipping && l.choices.length) this.skipping = false;
  }

  private get revealed() { return this.shown >= this.full.length; }

  private renderChoices() {
    const l = this.line;
    this.choicesEl.innerHTML = '';
    if (!l || !l.choices.length || !this.revealed) { this.nextEl.style.display = l && this.revealed && !l.choices.length ? '' : 'none'; return; }
    this.nextEl.style.display = 'none';
    l.choices.forEach((c, i) => {
      const b = h('button', { class: `choice ${i === this.sel ? 'sel' : ''}`, type: 'button' }, h('span', { class: 'num' }, String(i + 1)), h('span', {}, c.text));
      b.addEventListener('click', (e) => { e.stopPropagation(); this.choose(i); });
      b.addEventListener('mouseenter', () => { this.sel = i; this.markSel(); });
      this.choicesEl.append(b);
    });
    requestAnimationFrame(() => (this.choicesEl.children[this.sel] as HTMLElement | undefined)?.focus({ preventScroll: true }));
  }

  private markSel() { [...this.choicesEl.children].forEach((c, i) => c.classList.toggle('sel', i === this.sel)); }

  update(dt: number) {
    if (!this.isOpen || !this.line) return;
    const s = this.ui.game.settings;
    if (!this.revealed) {
      const before = Math.floor(this.shown);
      this.shown = Math.min(this.full.length, this.shown + dt * s.textSpeed);
      if (Math.floor(this.shown) !== before) this.textEl.textContent = this.full.slice(0, Math.floor(this.shown));
      if (this.revealed) this.renderChoices();
    } else if (this.skipping && !this.line.choices.length) {
      this.advance();
    } else if (s.autoAdvance && !this.line.choices.length) {
      this.autoTimer += dt;
      if (this.autoTimer > 1.4 + this.full.length * 0.035) this.advance();
    }
  }

  private finishReveal() { this.shown = this.full.length; this.textEl.textContent = this.full; this.renderChoices(); }

  /** E / Enter / Space / click: reveal, then advance. */
  private primary() {
    if (!this.line) return;
    if (!this.revealed) { this.finishReveal(); return; }
    if (this.line.choices.length) return;
    this.advance();
  }

  private advance() { this.ui.game.audio.play('click', 0.6); this.ui.game.dialogue.advance(); }

  private choose(i: number) {
    if (!this.line || !this.revealed || !this.line.choices[i]) return;
    this.ui.game.audio.play('click');
    this.ui.game.dialogue.choose(this.line.choices[i].index);
  }

  private skip() { this.skipping = true; this.finishReveal(); }

  private onKey(e: KeyboardEvent): boolean {
    if (e.repeat) return true;
    if (performance.now() - this.openedAt < 120) return true;
    const b = this.ui.game.settings.bindings;
    const l = this.line;
    if (!l) return true;
    const choiceFocused = (document.activeElement as HTMLElement | null)?.classList.contains('choice');
    if (l.choices.length && this.revealed) {
      if (/^Digit[1-9]$/.test(e.code)) { this.choose(Number(e.code.slice(5)) - 1); return true; }
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        this.sel = (this.sel + (e.key === 'ArrowDown' ? 1 : -1) + l.choices.length) % l.choices.length;
        this.markSel(); (this.choicesEl.children[this.sel] as HTMLElement).focus();
        return true;
      }
      if (e.code === 'Enter' || e.code === 'Space' || b.interact.includes(e.code)) {
        const idx = choiceFocused ? [...this.choicesEl.children].indexOf(document.activeElement as Element) : this.sel;
        this.choose(Math.max(0, idx));
        return true;
      }
      return false;
    }
    if (e.code === 'Enter' || e.code === 'Space' || b.interact.includes(e.code)) { this.primary(); return true; }
    if (e.code === 'KeyL' || b.hint.includes(e.code)) { this.toggleHistory(); return true; }
    if (e.key === 'Escape') { this.skip(); return true; }
    return false;
  }

  private toggleHistory() {
    if (this.historyEl) return this.closeHistory();
    const hist = this.ui.game.dialogue.history.slice(-30);
    this.historyEl = h('div', { class: 'panel history', role: 'log', 'aria-label': 'Dialogue history' });
    this.historyEl.innerHTML = `<h3 style="margin-top:0">Recent lines <span class="muted" style="font-weight:600;font-size:.8em">(<kbd>L</kbd> to close)</span></h3>` +
      hist.map((x) => `<p>${x.speaker === 'narration' ? '' : `<b style="color:${SPEAKERS[x.speaker].color}">${esc(SPEAKERS[x.speaker].name)}:</b> `}${esc(x.text)}</p>`).join('');
    this.el.append(this.historyEl);
    this.historyEl.scrollTop = this.historyEl.scrollHeight;
  }
  private closeHistory() { this.historyEl?.remove(); this.historyEl = null; }

  keyHint() { return keyLabel(this.ui.game.settings.bindings.interact[0]); }
}
