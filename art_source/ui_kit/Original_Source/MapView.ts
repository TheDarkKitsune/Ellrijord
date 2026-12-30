import type { UI } from './UI';
import { h, esc } from './dom';
import { ROOMS, DOORS, findOpening, WORLD_BOUNDS, OPEN_LINKS, ROOM_BY_ID, type RoomId } from '../world/layout';
import { QUESTS, QUEST_BY_ID } from '../data/quests';

/** Shorter map captions for rooms whose outline is too narrow for the full name. */
const MAP_LABEL: Partial<Record<RoomId, string>> = { dining: 'Dining', entry: 'Entry' };

const FILL: Partial<Record<RoomId, string>> = {
  tsuki: '#f9d7e1', mc: '#d9e4f2', hana: '#eadcf1', bath: '#dcefee', hall1: '#f3e3d3', hall2: '#f3e3d3', entry: '#ece3da',
  kitchen: '#fbefd9', dining: '#fbefd9', living: '#fbefd9', garden: '#d6eccf',
};

/**
 * Top-down map generated from the same layout data as the 3D house (room rectangles, doors,
 * open-plan links). Shows the player marker and highlights the pinned task's room.
 * Clicking a room shows what's there — it never teleports.
 */
export class MapView {
  private info!: HTMLElement;
  private svg!: SVGSVGElement;
  private marker!: SVGGElement;
  private raf = 0;

  constructor(private ui: UI) {}

  open() {
    if (this.ui.has('map')) return;
    const g = this.ui.game;
    const S = 44;
    const B = WORLD_BOUNDS;
    const W = (B.x1 - B.x0) * S, H = (B.z1 - B.z0) * S;
    const X = (x: number) => (x - B.x0) * S, Z = (z: number) => (z - B.z0) * S;
    const pin = g.state.pinnedQuest ? QUEST_BY_ID[g.state.pinnedQuest] : null;
    const pinRoom = pin?.room;
    let svg = `<svg class="map-svg" viewBox="-10 -10 ${W + 20} ${H + 20}" role="img" aria-label="Map of the Kuzunoha house">`;
    svg += `<defs><pattern id="grass" width="10" height="10" patternUnits="userSpaceOnUse"><rect width="10" height="10" fill="#d6eccf"/><path d="M2 8l1-3M6 9l1-3" stroke="#b5d8a9" stroke-width="1"/></pattern></defs>`;
    for (const r of ROOMS) {
      const visited = g.state.visitedRooms.includes(r.id);
      svg += `<g class="room-shape" data-room="${r.id}" tabindex="0" role="button" aria-label="${esc(r.name)}${visited ? '' : ' (not visited yet)'}">`;
      for (const rc of r.rects) {
        svg += `<rect x="${X(rc.x0)}" y="${Z(rc.z0)}" width="${(rc.x1 - rc.x0) * S}" height="${(rc.z1 - rc.z0) * S}" rx="4" fill="${r.id === 'garden' ? 'url(#grass)' : FILL[r.id]}" stroke="${r.id === pinRoom ? '#c4567a' : '#8a6a5a'}" stroke-width="${r.id === pinRoom ? 4 : 2}" ${r.id === pinRoom ? 'stroke-dasharray="10 6"' : ''} opacity="${visited ? 1 : 0.55}"/>`;
      }
      svg += `</g>`;
    }
    // open-plan joins (no wall)
    svg += `<g stroke="#fbefd9" stroke-width="6">`;
    for (const [a, b] of OPEN_LINKS) {
      if (!['kitchen', 'dining', 'living'].includes(a)) continue;
      const ra = ROOM_BY_ID[a].rects[0], rb = ROOM_BY_ID[b].rects[0];
      const x = X(Math.max(ra.x0, rb.x0));
      svg += `<line x1="${x}" y1="${Z(ra.z0) + 3}" x2="${x}" y2="${Z(ra.z1) - 3}"/>`;
      void rb;
    }
    svg += `</g>`;
    // doors
    for (const d of DOORS) {
      const { wall, opening } = findOpening(d.opening);
      const open = g.doorOpen(d.id);
      const [x1, y1, x2, y2] = wall.axis === 'x' ? [X(opening.from), Z(wall.at), X(opening.to), Z(wall.at)] : [X(wall.at), Z(opening.from), X(wall.at), Z(opening.to)];
      svg += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${open ? '#7cc39a' : '#c49a6c'}" stroke-width="6" stroke-linecap="round"><title>${esc(d.name)} (${open ? 'open' : 'closed'})</title></line>`;
    }
    // room names on top of every shape, join line and door (so neighbours never cover them);
    // narrow rooms use a short name that fits inside their outline
    svg += `<g pointer-events="none">`;
    for (const r of ROOMS) {
      const small = r.id.startsWith('hall') || r.id === 'entry' || r.id === 'bath' || r.id === 'dining';
      svg += `<text x="${X(r.label[0])}" y="${Z(r.label[1])}" text-anchor="middle" font-size="${small ? 12 : 15}" font-weight="800" fill="#4a3631" font-family="inherit">${esc(MAP_LABEL[r.id] ?? r.name)}</text>`;
    }
    svg += `</g>`;
    svg += `<g id="map-marker"><circle r="9" fill="#c4567a" stroke="#fff" stroke-width="3"/><path d="M0 -16 L6 -6 L-6 -6 Z" fill="#c4567a"/></g></svg>`;
    const wrap = h('div', { class: 'map-wrap' });
    wrap.innerHTML = svg;
    this.svg = wrap.querySelector('svg')!;
    this.marker = this.svg.querySelector('#map-marker') as SVGGElement;
    this.info = h('div', { class: 'map-legend' });
    wrap.append(this.info);
    this.renderLegend(null);
    this.svg.querySelectorAll<SVGGElement>('.room-shape').forEach((el) => {
      const pick = () => this.renderLegend(el.dataset.room as RoomId);
      el.addEventListener('click', pick);
      el.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(); } });
    });
    const body = h('div', { class: 'modal-body' }, wrap);
    this.ui.modal('map', 'Map of the house', body, {
      iconName: 'map', width: 'min(1000px, 96vw)',
      onKey: (e) => { if (this.ui.game.settings.bindings.map.includes(e.code)) { this.ui.pop('map'); return true; } return false; },
      onClose: () => cancelAnimationFrame(this.raf),
    });
    const tick = () => {
      const p = g.player.position;
      this.marker.setAttribute('transform', `translate(${X(p.x)} ${Z(p.z)}) rotate(${(-g.player.yaw * 180) / Math.PI})`);
      this.raf = requestAnimationFrame(tick);
    };
    tick();
  }

  private renderLegend(room: RoomId | null) {
    const g = this.ui.game;
    const pin = g.state.pinnedQuest ? QUEST_BY_ID[g.state.pinnedQuest] : null;
    let html = `<div class="row"><span class="sw" style="background:#c4567a;border-radius:50%"></span> You are here (${esc(g.lastRoom ? ROOM_BY_ID[g.lastRoom].name : '—')})</div>
      <div class="row"><span class="sw" style="background:#7cc39a"></span> Open door</div>
      <div class="row"><span class="sw" style="background:#c49a6c"></span> Closed door</div>
      <div class="row"><span class="sw" style="border:2px dashed #c4567a;background:#fff"></span> Pinned task: ${esc(pin ? pin.title : 'none')}</div>
      <div class="row"><span class="sw" style="opacity:.55;background:#eee"></span> Not visited yet</div>`;
    if (room) {
      const r = ROOM_BY_ID[room];
      const tasks = QUESTS.filter((q) => q.room === room && !g.quests.done(q.id) && g.quests.status(q.id) !== 'locked');
      html += `<h3>${esc(r.name)}</h3><p class="muted">${g.state.visitedRooms.includes(room) ? 'Visited today.' : 'Not visited yet today.'}</p>`;
      html += tasks.length ? `<p>Things to do here:</p><ul>${tasks.map((t) => `<li>${esc(t.title)}</li>`).join('')}</ul>` : '<p class="muted">Nothing on my list here right now.</p>';
    } else html += `<p class="muted" style="margin-top:1em">Select a room to see what’s there.</p>`;
    this.info.innerHTML = html;
  }
}
