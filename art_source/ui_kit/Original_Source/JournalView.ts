import type { UI } from './UI';
import { h, btn, esc } from './dom';
import { icon } from './icons';
import { QUESTS, QUEST_BY_ID, STICKERS, MEMORIES } from '../data/quests';
import { PLUSH_IDS, type QuestId } from '../data/ids';
import { PLUSH_INFO } from '../world/plush';
import { PLUSH_HINTS } from '../data/hints';
import { ROOM_BY_ID } from '../world/layout';
import { formatClock } from '../gameplay/Clock';

type Tab = 'today' | 'plushies' | 'memories' | 'activities';
const TABS: [Tab, string][] = [['today', 'Today'], ['plushies', 'Plushies'], ['memories', 'Memories'], ['activities', 'Activities']];

/** Tsuki's scrapbook journal: core tasks, plush album, memories & stickers, optional activities. */
export class JournalView {
  private tab: Tab = 'today';
  private body!: HTMLElement;
  private tabsEl!: HTMLElement;
  private revealed = new Set<string>();

  constructor(private ui: UI) {}

  open(tab: Tab = 'today') {
    if (this.ui.has('journal')) { this.select(tab); return; }
    this.tab = tab;
    this.tabsEl = h('div', { class: 'tabs', role: 'tablist' });
    for (const [id, label] of TABS) {
      const t = h('button', { class: 'tab', role: 'tab', type: 'button', 'aria-selected': String(id === tab), id: `jt-${id}` }, label);
      t.addEventListener('click', () => this.select(id));
      this.tabsEl.append(t);
    }
    this.body = h('div', { class: 'modal-body tab-panel', role: 'tabpanel' });
    this.ui.modal('journal', 'Tsuki’s Journal', this.body, {
      cls: 'journal', tabs: this.tabsEl, iconName: 'journal',
      onKey: (e) => {
        const b = this.ui.game.settings.bindings;
        if (b.journal.includes(e.code) || b.collection.includes(e.code)) { this.ui.pop('journal'); return true; }
        if ((e.key === 'ArrowRight' || e.key === 'ArrowLeft') && (document.activeElement as HTMLElement)?.classList.contains('tab')) {
          const i = TABS.findIndex(([id]) => id === this.tab);
          const n = TABS[(i + (e.key === 'ArrowRight' ? 1 : TABS.length - 1)) % TABS.length][0];
          this.select(n); (this.tabsEl.querySelector(`#jt-${n}`) as HTMLElement).focus();
          return true;
        }
        return false;
      },
    });
    this.render();
    this.ui.game.audio.play('page');
  }

  private select(t: Tab) {
    this.tab = t;
    for (const el of this.tabsEl.children) el.setAttribute('aria-selected', String(el.id === `jt-${t}`));
    this.ui.game.audio.play('page');
    this.render();
  }

  private render() {
    const b = this.body;
    b.innerHTML = '';
    if (this.tab === 'today') this.renderToday(b);
    else if (this.tab === 'plushies') this.renderPlush(b);
    else if (this.tab === 'memories') this.renderMemories(b);
    else this.renderActivities(b);
  }

  private questRow(id: QuestId): HTMLElement {
    const g = this.ui.game;
    const d = QUEST_BY_ID[id];
    const st = g.quests.status(id);
    const done = st === 'completed';
    const pinned = g.state.pinnedQuest === id;
    const prog = g.quests.progress(id);
    const row = h('div', { class: `quest ${done ? 'done' : ''} ${st === 'locked' ? 'locked' : ''} ${pinned ? 'pinned' : ''}` });
    row.innerHTML = `<div class="state" aria-hidden="true">${done ? icon('check', 16) : st === 'locked' ? icon('lock', 14) : ''}</div>
      <div style="flex:1;min-width:0"><div class="qt">${esc(d.title)} <span class="sr-only">${done ? 'completed' : st}</span></div>
      <div class="qd">${esc(d.desc)}${done && d.summary ? ` — <b>${esc(d.summary)}</b>` : ''}${done && g.state.quests[id]?.completedAt ? ` <span class="muted">(${formatClock(g.state.quests[id].completedAt!)})</span>` : ''}</div>
      ${d.target > 1 && !done ? `<div class="qbar" role="progressbar" aria-valuemin="0" aria-valuemax="${d.target}" aria-valuenow="${prog}"><div style="width:${(prog / d.target) * 100}%"></div></div><div class="qd">${prog}/${d.target}</div>` : ''}
      ${st === 'locked' ? `<div class="qd">${esc(this.lockedReason(id))}</div>` : ''}
      ${this.revealed.has(id) ? `<div class="hint-text">${icon('sparkle', 16)} ${esc(this.hintFor(id))}</div>` : ''}</div>`;
    if (!done && st !== 'locked') {
      const actions = h('div', { class: 'qactions' },
        btn(this.revealed.has(id) ? 'Hide hint' : 'Hint', () => { if (this.revealed.has(id)) this.revealed.delete(id); else this.revealed.add(id); this.render(); }, 'small'),
        btn(pinned ? 'Unpin' : 'Pin', () => { g.quests.pin(pinned ? null : id); g.markDirty(); this.render(); }, 'small', { 'aria-pressed': String(pinned) }));
      row.append(actions);
    }
    return row;
  }

  private lockedReason(id: QuestId): string {
    if (id === 'wash_dishes') return 'After breakfast — professional fox chefs help with the dishes too.';
    if (id === 'family_evening') return 'Later this evening.';
    if (id === 'goodnight') return 'At the end of the day.';
    return 'Not yet.';
  }

  private hintFor(id: QuestId): string {
    const g = this.ui.game;
    if (id === 'lost_little_friends') {
      const left = PLUSH_IDS.filter((p) => !g.collected(p));
      return left.map((p) => PLUSH_HINTS[p][0]).join(' ');
    }
    const d = QUEST_BY_ID[id];
    return d.hints.join(' ');
  }

  private renderToday(b: HTMLElement) {
    const g = this.ui.game;
    const core = QUESTS.filter((q) => !q.optional && (g.quests.status(q.id) !== 'locked' || q.id === 'family_evening' || q.id === 'goodnight'));
    b.append(h('h3', {}, 'Today'));
    for (const q of core) b.append(this.questRow(q.id));
    const remaining = g.director.remainingText();
    b.append(h('p', { class: 'muted', style: 'margin-top:1em' }, `Still to do: ${remaining.replace(/^I still want to /, '')}`));
  }

  private renderActivities(b: HTMLElement) {
    const opt = QUESTS.filter((q) => q.optional);
    const done = opt.filter((q) => this.ui.game.quests.done(q.id)).length;
    b.append(h('h3', {}, `Little things I could help with (${done}/${opt.length})`),
      h('p', { class: 'muted' }, 'Totally optional! Each one earns a scrapbook sticker.'));
    for (const q of opt) b.append(this.questRow(q.id));
  }

  private renderPlush(b: HTMLElement) {
    const g = this.ui.game;
    b.append(h('h3', {}, `My plushies (${g.plushCount}/5)`));
    const grid = h('div', { class: 'grid-cards' });
    for (const id of PLUSH_IDS) {
      const got = g.collected(id);
      const info = PLUSH_INFO[id];
      const card = h('div', { class: `plush-card ${got ? '' : 'missing'}` });
      card.innerHTML = `<div class="pic">${icon(id, 64)}</div><div class="nm">${got ? esc(info.name) : '???'}</div>
        <div class="ds">${got ? esc(info.desc) : esc(PLUSH_HINTS[id][0])}</div>
        <div class="ds" style="margin-top:.3em">${got ? `${icon('check', 14)} Home on the shelf` : this.revealed.has(id) ? `<b>${esc(PLUSH_HINTS[id][1])}</b>` : ''}</div>`;
      if (!got && !this.revealed.has(id)) card.append(btn('Bigger hint', () => { this.revealed.add(id); this.render(); }, 'small'));
      grid.append(card);
    }
    b.append(grid);
  }

  private renderMemories(b: HTMLElement) {
    const g = this.ui.game;
    b.append(h('h3', {}, `Memories (${g.state.memories.length}/${MEMORIES.length})`));
    const grid = h('div', { class: 'grid-cards', style: 'grid-template-columns:repeat(auto-fill,minmax(260px,1fr))' });
    for (const m of MEMORIES) {
      const got = g.state.memories.includes(m.id);
      const el = h('div', { class: `mem-entry ${got ? '' : 'locked'}` });
      el.innerHTML = `${icon(m.icon, 34)}<div><b>${got ? esc(m.title) : 'Not yet remembered…'}</b><div class="muted" style="font-size:.9em">${got ? esc(m.desc) : m.id.includes('photo') ? 'There’s a photo somewhere in the house…' : 'Something nice that might happen today.'}</div></div>`;
      grid.append(el);
    }
    b.append(grid);
    b.append(h('h3', {}, `Scrapbook stickers (${g.state.stickers.length}/${STICKERS.length})`));
    const st = h('div', { class: 'stickers' });
    for (const s of STICKERS) {
      const got = g.state.stickers.includes(s.id);
      const el = h('div', { class: `sticker ${got ? 'got' : 'locked'}`, title: s.desc });
      el.innerHTML = `${icon(s.icon, 34)}<div class="sn">${got ? esc(s.name) : '?'}</div><div class="muted" style="font-size:.85em">${esc(s.desc)}</div>`;
      st.append(el);
    }
    b.append(st);
    const rooms = g.state.visitedRooms.map((r) => ROOM_BY_ID[r].name);
    b.append(h('p', { class: 'muted', style: 'margin-top:1em' }, `Rooms visited today: ${rooms.join(', ')}.`));
  }
}
