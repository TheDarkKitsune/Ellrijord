/**
 * Canonical Kuzunoha house layout — single source of truth for walls, openings, doors,
 * room polygons, floor heights, navigation graph, colliders, minimap and spawn anchors.
 *
 * Coordinate convention (see docs/REFERENCE_AUDIT.md):
 *   +X = east (right of the labelled floor plan), +Z = south (bottom), north = -Z.
 *   Units are metres. Derived from `references/01-layout/01-CANONICAL-LABELLED-FLOORPLAN.png`
 *   at ~55 px per metre with perspective correction (camera ~18 m above the plan).
 *   Origin (0,0) = north-west interior corner line of the open-plan kitchen/dining/living room.
 */

export type RoomId =
  | 'tsuki' | 'mc' | 'hana' | 'bath' | 'hall1' | 'hall2' | 'entry'
  | 'kitchen' | 'dining' | 'living' | 'garden';

export interface Rect { x0: number; z0: number; x1: number; z1: number }

export const CEILING = 2.6;
export const EXT_T = 0.2;
export const INT_T = 0.12;

export type FloorStyle = 'checkerPink' | 'walnut' | 'walnutHana' | 'warmWood' | 'brightWood' | 'bathTile' | 'genkanTile' | 'porchTile' | 'grass';
export type WallStyle = 'tsukiFloral' | 'mcCream' | 'mcBlue' | 'hanaCream' | 'hanaMauve' | 'bathTile' | 'hallPeach' | 'hallCream' | 'entryCream' | 'entryDark' | 'commonCream' | 'exterior';

export interface RoomDef {
  id: RoomId;
  name: string;
  /** Clear floor rectangles (union) — used for floors, ceilings, detection and the minimap. */
  rects: Rect[];
  floorY: number;
  floor: FloorStyle;
  wall: WallStyle;
  wainscot: boolean;
  crown: boolean;
  interior: boolean;
  /** Map label anchor */
  label: [number, number];
}

/** The open-plan common room is ONE physical room; kitchen/dining/living are zones of it. */
export const COMMON_RECT: Rect = { x0: 0.1, z0: 0.1, x1: 7.9, z1: 4.24 };

export const ROOMS: RoomDef[] = [
  { id: 'kitchen', name: 'Kitchen', rects: [{ x0: 0.1, z0: 0.1, x1: 2.95, z1: 4.24 }], floorY: 0, floor: 'brightWood', wall: 'commonCream', wainscot: false, crown: true, interior: true, label: [1.4, 2.6] },
  { id: 'dining', name: 'Dining Area', rects: [{ x0: 2.95, z0: 0.1, x1: 4.8, z1: 4.24 }], floorY: 0, floor: 'brightWood', wall: 'commonCream', wainscot: false, crown: true, interior: true, label: [3.85, 3.2] },
  { id: 'living', name: 'Living Room', rects: [{ x0: 4.8, z0: 0.1, x1: 7.9, z1: 4.24 }], floorY: 0, floor: 'brightWood', wall: 'commonCream', wainscot: false, crown: true, interior: true, label: [6.3, 3.6] },
  // Hallway 2 shares Hallway 1's finish (refined hallway reference): no seam at the open junction
  { id: 'hall2', name: 'Hallway 2', rects: [{ x0: 0.06, z0: 4.36, x1: 8.0, z1: 5.94 }], floorY: 0, floor: 'walnut', wall: 'hallPeach', wainscot: true, crown: true, interior: true, label: [4.6, 5.15] },
  { id: 'entry', name: 'Front Entry', rects: [{ x0: 8.0, z0: 4.4, x1: 9.1, z1: 5.9 }], floorY: -0.15, floor: 'genkanTile', wall: 'entryCream', wainscot: false, crown: true, interior: true, label: [8.55, 5.15] },
  { id: 'hall1', name: 'Hallway 1', rects: [{ x0: 0.06, z0: 5.94, x1: 2.14, z1: 11.2 }], floorY: 0, floor: 'walnut', wall: 'hallPeach', wainscot: true, crown: true, interior: true, label: [1.1, 8.6] },
  { id: 'tsuki', name: "Tsuki's Bedroom", rects: [{ x0: 2.26, z0: 6.06, x1: 6.55, z1: 9.5 }], floorY: 0, floor: 'checkerPink', wall: 'tsukiFloral', wainscot: true, crown: true, interior: true, label: [4.4, 7.8] },
  { id: 'mc', name: "Sibling's Bedroom", rects: [{ x0: 0.1, z0: 11.75, x1: 4.0, z1: 15.2 }], floorY: 0, floor: 'walnut', wall: 'mcCream', wainscot: true, crown: true, interior: true, label: [2.05, 13.5] },
  { id: 'hana', name: "Hana's Bedroom", rects: [{ x0: -3.9, z0: 6.66, x1: -0.06, z1: 10.65 }], floorY: 0, floor: 'walnutHana', wall: 'hanaCream', wainscot: true, crown: true, interior: true, label: [-1.95, 8.6] },
  { id: 'bath', name: 'Bathroom', rects: [{ x0: -3.9, z0: 4.4, x1: -0.06, z1: 6.54 }], floorY: 0, floor: 'bathTile', wall: 'bathTile', wainscot: false, crown: false, interior: true, label: [-1.95, 5.45] },
  { id: 'garden', name: 'Front Garden', rects: [{ x0: 8.1, z0: -1.5, x1: 11.6, z1: 4.2 }, { x0: 9.3, z0: 4.2, x1: 11.6, z1: 6.4 }], floorY: -0.3, floor: 'grass', wall: 'exterior', wainscot: false, crown: false, interior: false, label: [9.9, 1.4] },
];

export const ROOM_BY_ID: Record<RoomId, RoomDef> = Object.fromEntries(ROOMS.map((r) => [r.id, r])) as Record<RoomId, RoomDef>;

// ---------------------------------------------------------------------------------------------
// Walls. Every wall is axis-aligned. `a`→`b` along X (horizontal) or Z (vertical).
// `tA` = thickness on the -perpendicular side (north for horizontal walls, west for vertical),
// `tB` = thickness on the +perpendicular side (south / east).
// Openings are measured from the lower coordinate along the wall axis.
// ---------------------------------------------------------------------------------------------

export type OpeningKind = 'door' | 'window' | 'slider' | 'fixedGlass' | 'niche';

export interface OpeningDef {
  id: string;
  kind: OpeningKind;
  /** Along-axis world coordinates of the opening (x for horizontal walls, z for vertical). */
  from: number;
  to: number;
  sill: number; // bottom height of opening (0 for doors)
  head: number; // top height
  doorId?: string;
  /** For niches: which side ('A' = -perp, 'B' = +perp) is recessed. */
  side?: 'A' | 'B';
}

export interface WallDef {
  id: string;
  axis: 'x' | 'z';
  /** Fixed coordinate (z for axis 'x', x for axis 'z') */
  at: number;
  from: number;
  to: number;
  tA: number;
  tB: number;
  /** What each side faces. For style lookup the builder samples rooms; this is a hint for exterior. */
  exteriorA?: boolean;
  exteriorB?: boolean;
  openings: OpeningDef[];
  /** Optional per-side style override (e.g. the MC blue accent wall, Hana's mauve wall). */
  styleA?: WallStyle;
  styleB?: WallStyle;
  height?: number;
}

const E2 = EXT_T / 2;
const I2 = INT_T / 2;

export const WALLS: WallDef[] = [
  // ---- Exterior shell ---------------------------------------------------------------------
  { id: 'w.common.n', axis: 'x', at: 0, from: -0.1, to: 8.1, tA: E2, tB: E2, exteriorA: true, openings: [] },
  { id: 'w.common.e', axis: 'z', at: 8.0, from: 0, to: 4.4, tA: E2, tB: E2, exteriorB: true, openings: [
    { id: 'o.garden', kind: 'slider', from: 1.0, to: 3.2, sill: 0, head: 2.2, doorId: 'door.garden' },
  ] },
  { id: 'w.entry.n', axis: 'x', at: 4.3, from: 8.1, to: 9.3, tA: E2, tB: E2, exteriorA: true, openings: [] },
  { id: 'w.entry.e', axis: 'z', at: 9.2, from: 4.2, to: 6.1, tA: E2, tB: E2, exteriorB: true, styleA: 'entryDark', openings: [
    { id: 'o.front.glass', kind: 'fixedGlass', from: 4.45, to: 4.62, sill: 0.55, head: 2.0 },
    { id: 'o.front', kind: 'door', from: 4.75, to: 5.6, sill: 0, head: 2.15, doorId: 'door.front' },
  ] },
  { id: 'w.h2.s.ext', axis: 'x', at: 6.0, from: 6.59, to: 9.3, tA: E2, tB: E2, exteriorB: true, openings: [] },
  { id: 'w.tsuki.e', axis: 'z', at: 6.65, from: 5.9, to: 9.7, tA: E2, tB: E2, exteriorB: true, openings: [
    { id: 'o.tsuki.win', kind: 'window', from: 7.4, to: 8.9, sill: 0.85, head: 2.1 },
  ] },
  { id: 'w.tsuki.s', axis: 'x', at: 9.6, from: 2.2, to: 6.75, tA: E2, tB: E2, exteriorB: true, openings: [] },
  // hall-side face flush with Tsuki's west wall (x 2.14): the old 0.1 m half-thickness left a
  // 4 cm step in the hallway that broke the wainscot line
  { id: 'w.h1.e.ext', axis: 'z', at: 2.2, from: 9.5, to: 11.2, tA: I2, tB: EXT_T - I2, exteriorB: true, openings: [] },
  // Thick MC north band: door + two shelving alcoves recessed from the MC (south) side.
  { id: 'w.mc.n', axis: 'x', at: 11.33, from: -0.1, to: 4.2, tA: 0.13, tB: 0.42, styleB: 'mcBlue', openings: [
    { id: 'o.mc', kind: 'door', from: 0.3, to: 1.15, sill: 0, head: 2.08, doorId: 'door.mc' },
    { id: 'o.mc.alcove1', kind: 'niche', side: 'B', from: 1.5, to: 2.5, sill: 0, head: 2.1 },
    { id: 'o.mc.alcove2', kind: 'niche', side: 'B', from: 2.85, to: 3.85, sill: 0, head: 2.1 },
  ] },
  { id: 'w.mc.e', axis: 'z', at: 4.1, from: 11.2, to: 15.4, tA: E2, tB: E2, exteriorB: true, openings: [] },
  { id: 'w.mc.s', axis: 'x', at: 15.3, from: -0.1, to: 4.2, tA: E2, tB: E2, exteriorB: true, openings: [
    { id: 'o.mc.win', kind: 'window', from: 1.35, to: 2.75, sill: 0.95, head: 2.15 },
  ] },
  { id: 'w.mc.w', axis: 'z', at: 0, from: 11.75, to: 15.4, tA: E2, tB: E2, exteriorA: true, openings: [] },
  // hall-side face flush with Hana's east wall (x 0.06), see w.h1.e.ext
  { id: 'w.h1.w.ext', axis: 'z', at: 0, from: 10.7, to: 11.2, tA: EXT_T - I2, tB: I2, exteriorA: true, openings: [] },
  // ends inside the hallway wall: running on to x 0.06 left its plum end face coplanar with the
  // hall face (S15 purple strip)
  { id: 'w.hana.s', axis: 'x', at: 10.75, from: -4.1, to: -0.06, tA: E2, tB: E2, exteriorB: true, styleA: 'hanaMauve', openings: [] },
  { id: 'w.bath.w', axis: 'z', at: -4.0, from: 4.2, to: 6.6, tA: E2, tB: E2, exteriorA: true, openings: [
    { id: 'o.bath.win', kind: 'window', from: 5.0, to: 5.7, sill: 1.25, head: 1.9 },
  ] },
  { id: 'w.hana.w', axis: 'z', at: -4.0, from: 6.6, to: 10.85, tA: E2, tB: E2, exteriorA: true, openings: [
    { id: 'o.hana.win', kind: 'window', from: 7.9, to: 9.5, sill: 0.8, head: 2.15 },
  ] },
  { id: 'w.bath.n', axis: 'x', at: 4.3, from: -4.1, to: 0.06, tA: E2, tB: E2, exteriorA: true, openings: [] },
  { id: 'w.kitchen.w', axis: 'z', at: 0, from: -0.1, to: 4.24, tA: E2, tB: E2, exteriorA: true, openings: [
    { id: 'o.kitchen.win', kind: 'window', from: 0.3, to: 1.6, sill: 1.05, head: 2.05 },
  ] },

  // ---- Interior partitions ----------------------------------------------------------------
  { id: 'w.h2.n', axis: 'x', at: 4.3, from: 0.06, to: 7.9, tA: I2, tB: I2, openings: [
    { id: 'o.kitchen', kind: 'door', from: 0.35, to: 1.2, sill: 0, head: 2.08, doorId: 'door.kitchen' },
    { id: 'o.living', kind: 'door', from: 6.85, to: 7.7, sill: 0, head: 2.08, doorId: 'door.living' },
  ] },
  { id: 'w.bath.e', axis: 'z', at: 0, from: 4.36, to: 6.6, tA: I2, tB: I2, openings: [
    { id: 'o.bath', kind: 'door', from: 4.75, to: 5.6, sill: 0, head: 2.05, doorId: 'door.bath' },
  ] },
  { id: 'w.hana.e', axis: 'z', at: 0, from: 6.6, to: 10.7, tA: I2, tB: I2, openings: [
    { id: 'o.hana', kind: 'door', from: 7.2, to: 8.05, sill: 0, head: 2.05, doorId: 'door.hana' },
  ] },
  { id: 'w.bath.s', axis: 'x', at: 6.6, from: -3.95, to: -0.05, tA: I2, tB: I2, openings: [] },
  { id: 'w.tsuki.n', axis: 'x', at: 6.0, from: 2.14, to: 6.6, tA: I2, tB: I2, openings: [
    { id: 'o.tsuki', kind: 'door', from: 3.7, to: 4.55, sill: 0, head: 2.05, doorId: 'door.tsuki' },
  ] },
  { id: 'w.tsuki.w', axis: 'z', at: 2.2, from: 6.06, to: 9.55, tA: I2, tB: I2, openings: [] },
];

// ---------------------------------------------------------------------------------------------
// Doors — every door joins exactly two places. Swing side = which room the leaf opens into.
// ---------------------------------------------------------------------------------------------

export type DoorStyle = 'wood' | 'glazed' | 'white' | 'front' | 'slider';

export interface DoorDef {
  id: string;
  name: string;
  opening: string;
  rooms: [RoomId, RoomId];
  style: DoorStyle;
  /** Hinge at the opening's 'from' or 'to' end. */
  hinge: 'from' | 'to';
  /** Leaf swings toward -perp ('A') or +perp ('B'). */
  swing: 'A' | 'B';
  startsOpen: boolean;
  /** Locked doors show a reason instead of opening. */
  locked?: string;
}

export const DOORS: DoorDef[] = [
  { id: 'door.tsuki', name: "Tsuki's room", opening: 'o.tsuki', rooms: ['tsuki', 'hall2'], style: 'wood', hinge: 'to', swing: 'B', startsOpen: false },
  { id: 'door.kitchen', name: 'Kitchen', opening: 'o.kitchen', rooms: ['kitchen', 'hall2'], style: 'glazed', hinge: 'from', swing: 'A', startsOpen: true },
  { id: 'door.living', name: 'Living room', opening: 'o.living', rooms: ['living', 'hall2'], style: 'glazed', hinge: 'from', swing: 'A', startsOpen: true },
  { id: 'door.bath', name: 'Bathroom', opening: 'o.bath', rooms: ['bath', 'hall2'], style: 'wood', hinge: 'from', swing: 'A', startsOpen: false },
  { id: 'door.hana', name: "Hana's room", opening: 'o.hana', rooms: ['hana', 'hall1'], style: 'wood', hinge: 'to', swing: 'A', startsOpen: false },
  { id: 'door.mc', name: "Sibling's room", opening: 'o.mc', rooms: ['mc', 'hall1'], style: 'white', hinge: 'from', swing: 'B', startsOpen: false },
  { id: 'door.front', name: 'Front door', opening: 'o.front', rooms: ['entry', 'garden'], style: 'front', hinge: 'to', swing: 'B', startsOpen: false },
  { id: 'door.garden', name: 'Garden doors', opening: 'o.garden', rooms: ['living', 'garden'], style: 'slider', hinge: 'from', swing: 'B', startsOpen: false },
];

export const DOOR_BY_ID: Record<string, DoorDef> = Object.fromEntries(DOORS.map((d) => [d.id, d]));

export function findOpening(id: string): { wall: WallDef; opening: OpeningDef } {
  for (const wall of WALLS) for (const o of wall.openings) if (o.id === id) return { wall, opening: o };
  throw new Error(`Unknown opening ${id}`);
}

// ---------------------------------------------------------------------------------------------
// Floor height zones (genkan step, porch, garden). Interior default 0.
// ---------------------------------------------------------------------------------------------

export interface HeightZone { rect: Rect; y: number }
export const HEIGHT_ZONES: HeightZone[] = [
  { rect: { x0: 8.0, z0: 4.3, x1: 9.2, z1: 6.0 }, y: -0.15 },     // genkan tile
  { rect: { x0: 9.2, z0: 4.2, x1: 11.7, z1: 6.5 }, y: -0.17 },    // porch
  { rect: { x0: 8.08, z0: 0.95, x1: 8.62, z1: 3.25 }, y: -0.13 },  // timber step outside garden sliders
  { rect: { x0: 8.0, z0: -1.7, x1: 11.8, z1: 4.3 }, y: -0.3 },     // lawn
];

export function floorHeightAt(x: number, z: number): number {
  for (const hz of HEIGHT_ZONES) {
    if (x >= hz.rect.x0 && x <= hz.rect.x1 && z >= hz.rect.z0 && z <= hz.rect.z1) return hz.y;
  }
  return 0;
}

// ---------------------------------------------------------------------------------------------
// Room detection & navigation graph
// ---------------------------------------------------------------------------------------------

export function inRect(r: Rect, x: number, z: number, pad = 0): boolean {
  return x >= r.x0 - pad && x <= r.x1 + pad && z >= r.z0 - pad && z <= r.z1 + pad;
}

const DETECT_ORDER: RoomId[] = ['tsuki', 'mc', 'hana', 'bath', 'entry', 'hall1', 'hall2', 'kitchen', 'dining', 'living', 'garden'];

export function roomAt(x: number, z: number): RoomId | null {
  for (const id of DETECT_ORDER) {
    const r = ROOM_BY_ID[id];
    for (const rect of r.rects) if (inRect(rect, x, z, 0.08)) return id;
  }
  for (const t of THRESHOLDS) if (inRect(t.rect, x, z)) return (t.axis === 'x' ? z : x) < t.at ? t.sideA : t.sideB;
  return null;
}

/**
 * Doorway thresholds: the strip through the wall at every door opening counts as the nearer of
 * the two rooms. Without this, walking through a thick wall (the sibling's door, 0.55 m deep) or
 * across a gap between room rectangles (garden sliders, front door) would leave "the map" and the
 * player's safety check would snap them back.
 */
export interface Threshold { door: string; rect: Rect; axis: 'x' | 'z'; at: number; sideA: RoomId; sideB: RoomId }
export const THRESHOLDS: Threshold[] = DOORS.map((d) => {
  const { wall, opening } = findOpening(d.opening);
  const lo = wall.at - wall.tA - 0.1, hi = wall.at + wall.tB + 0.1;
  const rect: Rect = wall.axis === 'x'
    ? { x0: opening.from, x1: opening.to, z0: lo, z1: hi }
    : { x0: lo, x1: hi, z0: opening.from, z1: opening.to };
  const centre = (id: RoomId) => { const r = ROOM_BY_ID[id].rects[0]; return wall.axis === 'x' ? (r.z0 + r.z1) / 2 : (r.x0 + r.x1) / 2; };
  const [r0, r1] = d.rooms;
  const sideA = centre(r0) < wall.at ? r0 : r1;
  return { door: d.id, rect, axis: wall.axis, at: wall.at, sideA, sideB: sideA === r0 ? r1 : r0 };
});

/** Adjacency derived from doors + open-plan zone joins + the H1/H2 junction. */
export const OPEN_LINKS: [RoomId, RoomId][] = [
  ['kitchen', 'dining'], ['dining', 'living'], ['hall1', 'hall2'], ['hall2', 'entry'],
];

export function adjacency(): Map<RoomId, Set<RoomId>> {
  const m = new Map<RoomId, Set<RoomId>>();
  const add = (a: RoomId, b: RoomId) => {
    if (!m.has(a)) m.set(a, new Set());
    if (!m.has(b)) m.set(b, new Set());
    m.get(a)!.add(b); m.get(b)!.add(a);
  };
  for (const d of DOORS) add(d.rooms[0], d.rooms[1]);
  for (const [a, b] of OPEN_LINKS) add(a, b);
  return m;
}

// ---------------------------------------------------------------------------------------------
// Anchors
// ---------------------------------------------------------------------------------------------

export interface Anchor { id: string; room: RoomId; pos: [number, number]; yaw: number }

/** yaw: radians, 0 = facing -Z (north). Positive = turning toward -X (west) (Three.js Y rotation). */
export const ANCHORS: Anchor[] = [
  { id: 'spawn.tsuki.bedside', room: 'tsuki', pos: [4.95, 8.05], yaw: 0.6 },
  { id: 'safe.tsuki', room: 'tsuki', pos: [4.1, 7.2], yaw: 0 },
  { id: 'safe.hall2', room: 'hall2', pos: [3.0, 5.15], yaw: -Math.PI / 2 },
  { id: 'safe.hall1', room: 'hall1', pos: [1.1, 8.5], yaw: Math.PI },
  { id: 'safe.kitchen', room: 'kitchen', pos: [1.25, 3.4], yaw: 0 },
  { id: 'safe.dining', room: 'dining', pos: [3.8, 3.4], yaw: 0 },
  { id: 'safe.living', room: 'living', pos: [7.4, 3.6], yaw: 0 },
  { id: 'safe.entry', room: 'entry', pos: [8.45, 5.15], yaw: -Math.PI / 2 },
  { id: 'safe.mc', room: 'mc', pos: [1.3, 12.6], yaw: Math.PI },
  { id: 'safe.hana', room: 'hana', pos: [-0.8, 8.5], yaw: Math.PI / 2 },
  { id: 'safe.bath', room: 'bath', pos: [-0.9, 5.15], yaw: Math.PI / 2 },
  { id: 'safe.garden', room: 'garden', pos: [9.4, 2.2], yaw: Math.PI / 2 },
];

export const ANCHOR_BY_ID: Record<string, Anchor> = Object.fromEntries(ANCHORS.map((a) => [a.id, a]));

/** Overall bounds of the playable world (for the minimap & safety). */
export const WORLD_BOUNDS: Rect = { x0: -4.3, z0: -1.9, x1: 12.0, z1: 15.6 };
