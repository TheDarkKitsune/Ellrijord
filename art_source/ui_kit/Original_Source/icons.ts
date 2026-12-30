/**
 * Original hand-built SVG icons (no external icon fonts or assets). 24×24 viewBox.
 * Colours are baked per icon so they read well on cream paper; `currentColor` is used for
 * monochrome UI glyphs.
 */
const P: Record<string, string> = {
  fox: `<path d="M4 4l4 5h8l4-5 0 9c0 4-4 7-8 7s-8-3-8-7z" fill="#f08a3c"/><path d="M7 14c1.5 2.5 3 3 5 3s3.5-.5 5-3c-1 3-3 4.5-5 4.5S8 17 7 14z" fill="#fff4e8"/><circle cx="9" cy="12" r="1.1" fill="#3a2a2a"/><circle cx="15" cy="12" r="1.1" fill="#3a2a2a"/><path d="M11.2 15h1.6l-.8.9z" fill="#3a2a2a"/><path d="M5.5 6l2 3H5.6z" fill="#fff4e8"/><path d="M18.5 6l-2 3h1.9z" fill="#fff4e8"/>`,
  cat: `<path d="M4 5l4 4h8l4-4v8c0 4.4-3.6 7-8 7s-8-2.6-8-7z" fill="#f6ead3" stroke="#d8c3a2" stroke-width=".8"/><path d="M5.5 7.2L7.6 9H5.6zM18.5 7.2L16.4 9h2z" fill="#f4a7bb"/><circle cx="9" cy="13" r="1.1" fill="#3a2a2a"/><circle cx="15" cy="13" r="1.1" fill="#3a2a2a"/><path d="M11 15.2h2l-1 1z" fill="#e07a92"/><circle cx="7.4" cy="15.3" r="1" fill="#f7b7c6" opacity=".8"/><circle cx="16.6" cy="15.3" r="1" fill="#f7b7c6" opacity=".8"/>`,
  bunny: `<ellipse cx="9" cy="6" rx="2" ry="5" fill="#c9b3e8"/><ellipse cx="15" cy="6" rx="2" ry="5" fill="#c9b3e8"/><ellipse cx="9" cy="6.5" rx=".9" ry="3.6" fill="#f2d7ee"/><ellipse cx="15" cy="6.5" rx=".9" ry="3.6" fill="#f2d7ee"/><circle cx="12" cy="15" r="6.5" fill="#c9b3e8"/><circle cx="9.6" cy="14.5" r="1" fill="#3a2a2a"/><circle cx="14.4" cy="14.5" r="1" fill="#3a2a2a"/><path d="M11.2 16.6h1.6l-.8.8z" fill="#e07a92"/>`,
  moon: `<path d="M15.5 3.5A8.5 8.5 0 1 0 20.5 17 7 7 0 0 1 15.5 3.5z" fill="#f2cf72"/><circle cx="10" cy="12" r="1" fill="#e2b552"/><circle cx="13" cy="16" r=".7" fill="#e2b552"/>`,
  paw: `<ellipse cx="12" cy="15.5" rx="4.6" ry="4" fill="#f4a7bb"/><circle cx="6.4" cy="10.5" r="2" fill="#f4a7bb"/><circle cx="9.6" cy="6.8" r="2.1" fill="#f4a7bb"/><circle cx="14.4" cy="6.8" r="2.1" fill="#f4a7bb"/><circle cx="17.6" cy="10.5" r="2" fill="#f4a7bb"/>`,
  flower: `<g fill="#f59fb4"><circle cx="12" cy="6.5" r="3.2"/><circle cx="17.2" cy="10.3" r="3.2"/><circle cx="15.2" cy="16.4" r="3.2"/><circle cx="8.8" cy="16.4" r="3.2"/><circle cx="6.8" cy="10.3" r="3.2"/></g><circle cx="12" cy="11.8" r="2.6" fill="#f7d36a"/>`,
  mug: `<rect x="4.5" y="7" width="11" height="12" rx="2.5" fill="#f6c3a8"/><path d="M15.5 9.5h1.7a2.6 2.6 0 0 1 0 5.2h-1.7" fill="none" stroke="#f6c3a8" stroke-width="2"/><path d="M8 3.5c-.8 1 .8 1.6 0 2.6M11.5 3.5c-.8 1 .8 1.6 0 2.6" stroke="#c9a6a0" stroke-width="1" fill="none" stroke-linecap="round"/><path d="M7.5 12.5c1.2-1.3 2.6-1.3 3 0 .4-1.3 1.8-1.3 3 0-1 1.8-3 3-3 3s-2-1.2-3-3z" fill="#e07a92"/>`,
  star: `<path d="M12 2.8l2.7 5.6 6.1.8-4.5 4.2 1.1 6.1L12 16.6l-5.4 2.9 1.1-6.1-4.5-4.2 6.1-.8z" fill="#f2cf72" stroke="#e2b552" stroke-width=".8" stroke-linejoin="round"/>`,
  book: `<path d="M4 5.5c3-1 5.5-.6 8 1v13c-2.5-1.6-5-2-8-1z" fill="#9fc6e7"/><path d="M20 5.5c-3-1-5.5-.6-8 1v13c2.5-1.6 5-2 8-1z" fill="#b9d6ee"/><path d="M12 6.5v13" stroke="#6e8fb3" stroke-width=".8"/>`,
  leaf: `<path d="M5 19C5 10 10 5 20 4c0 9-5 15-15 15z" fill="#8fcf9f"/><path d="M5 19C9 14 12 11 17 7" stroke="#5aa36e" stroke-width="1.2" fill="none" stroke-linecap="round"/>`,
  bow: `<path d="M12 12L4 7v10zM12 12l8-5v10z" fill="#e88aa6"/><circle cx="12" cy="12" r="2.2" fill="#d0587a"/>`,
  cake: `<rect x="4" y="11" width="16" height="8" rx="2" fill="#f7d6a0"/><path d="M4 13.5c2 1.5 3.5 1.5 5.3 0s3.5-1.5 5.4 0 3.5 1.5 5.3 0V12a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2z" fill="#fbe7f0"/><circle cx="12" cy="8" r="1.8" fill="#d8344c"/><path d="M12 6.2c.4-1 1.2-1.6 2-1.8" stroke="#5aa36e" stroke-width="1" fill="none"/>`,
  sun: `<circle cx="12" cy="12" r="4.5" fill="#f2c35a"/><g stroke="#f2c35a" stroke-width="1.8" stroke-linecap="round"><path d="M12 2.5v2.5M12 19v2.5M2.5 12H5M19 12h2.5M5.3 5.3l1.8 1.8M16.9 16.9l1.8 1.8M5.3 18.7l1.8-1.8M16.9 7.1l1.8-1.8"/></g>`,
  pan: `<circle cx="10" cy="13" r="6.5" fill="#5b5560"/><circle cx="10" cy="13" r="4.4" fill="#f2c35a"/><ellipse cx="9" cy="12" rx="1.6" ry="1" fill="#fff6d8"/><rect x="15.5" y="11.8" width="6.5" height="2.4" rx="1.2" fill="#8a5a3c"/>`,
  heart: `<path d="M12 20s-7.5-4.6-7.5-10A4.2 4.2 0 0 1 12 7.5 4.2 4.2 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10z" fill="#e8708f"/>`,
  camera: `<rect x="3.5" y="7" width="17" height="12" rx="2.5" fill="#c8b6e2"/><rect x="8" y="4.8" width="6" height="3" rx="1" fill="#b39fd2"/><circle cx="12" cy="13" r="3.6" fill="#fffaf4"/><circle cx="12" cy="13" r="2" fill="#7b68a8"/>`,
  map: `<path d="M3.5 6l5.5-2 6 2 5.5-2v14l-5.5 2-6-2-5.5 2z" fill="#bfe3d0"/><path d="M9 4v14M15 6v14" stroke="#7fbf9f" stroke-width="1"/><circle cx="17" cy="10" r="1.6" fill="#e8708f"/>`,
  broom: `<path d="M14 3l-4 9" stroke="#a8754a" stroke-width="1.8" stroke-linecap="round"/><path d="M7 11.5l6 2.6-2 6.4c-2.2.3-5.2-1-6.6-3z" fill="#f2cf72"/><path d="M8 14.5l-1.2 3.5M10.3 15.5l-1 3.6" stroke="#d8b14e" stroke-width=".9"/>`,
  ribbon: `<circle cx="12" cy="9" r="5.5" fill="#f2cf72"/><circle cx="12" cy="9" r="3.4" fill="#f7e0a2"/><path d="M8.5 13l-2 8 3.3-1.7 2.2 2.2L12 14zM15.5 13l2 8-3.3-1.7-2.2 2.2L12 14z" fill="#e8708f"/>`,
  bed: `<rect x="3" y="11" width="18" height="6" rx="1.5" fill="#f4a7bb"/><rect x="4.5" y="8.6" width="5" height="3" rx="1.4" fill="#fffaf4"/><path d="M3 17v3M21 17v3" stroke="#8a6a5a" stroke-width="1.6" stroke-linecap="round"/><path d="M3 8v9" stroke="#8a6a5a" stroke-width="1.6" stroke-linecap="round"/>`,
  bubbles: `<circle cx="9" cy="14" r="5" fill="#b9d6ee" opacity=".9"/><circle cx="16" cy="8" r="3.4" fill="#cfe3f4"/><circle cx="17.5" cy="16.5" r="2.2" fill="#cfe3f4"/><circle cx="7.6" cy="12.4" r="1.2" fill="#fff"/>`,
  plate: `<circle cx="12" cy="12" r="8" fill="#fffaf4" stroke="#d8c3b4" stroke-width="1"/><circle cx="12" cy="12" r="5" fill="none" stroke="#e8d8cc" stroke-width="1"/><path d="M3 5v5M5 5v5M4 10v9M20 5c-1.6 1-1.6 5 0 6v8" stroke="#a89a90" stroke-width="1" fill="none" stroke-linecap="round"/>`,
  cushion: `<path d="M4 7c3 1 13 1 16 0-1 3-1 7 0 10-3-1-13-1-16 0 1-3 1-7 0-10z" fill="#f2a7bd"/><circle cx="12" cy="12" r="1.2" fill="#d0587a"/>`,
  frame: `<rect x="4" y="4" width="16" height="16" rx="1.5" fill="#e8c27a"/><rect x="6.5" y="6.5" width="11" height="11" fill="#bfe3f4"/><path d="M6.5 15l3.5-4 3 3 2-2 2.5 3.5V17.5h-11z" fill="#8fcf9f"/><circle cx="14.5" cy="9.5" r="1.3" fill="#fff6d8"/>`,
  cards: `<rect x="4" y="6" width="10" height="14" rx="2" fill="#c8b6e2" transform="rotate(-10 9 13)"/><rect x="10" y="4" width="10" height="14" rx="2" fill="#f4a7bb" transform="rotate(8 15 11)"/><path d="M15 9.5l.9 1.8 2 .3-1.4 1.4.3 2-1.8-.9-1.8.9.3-2-1.4-1.4 2-.3z" fill="#fffaf4" transform="rotate(8 15 11)"/>`,
  sparkle: `<path d="M12 3c.6 4 2 5.4 6 6-4 .6-5.4 2-6 6-.6-4-2-5.4-6-6 4-.6 5.4-2 6-6z" fill="#f2cf72"/><path d="M18.5 14c.3 1.8.9 2.4 2.5 2.7-1.6.3-2.2.9-2.5 2.7-.3-1.8-.9-2.4-2.5-2.7 1.6-.3 2.2-.9 2.5-2.7z" fill="#f4a7bb"/>`,
  frog: `<circle cx="8" cy="8" r="3" fill="#9fdcb8"/><circle cx="16" cy="8" r="3" fill="#9fdcb8"/><ellipse cx="12" cy="14.5" rx="8" ry="6" fill="#9fdcb8"/><circle cx="8" cy="7.8" r="1.3" fill="#3a2a2a"/><circle cx="16" cy="7.8" r="1.3" fill="#3a2a2a"/><path d="M8.5 15.5c2 1.6 5 1.6 7 0" stroke="#4f9a72" stroke-width="1.1" fill="none" stroke-linecap="round"/><circle cx="6.5" cy="14" r="1.1" fill="#f7b7c6"/><circle cx="17.5" cy="14" r="1.1" fill="#f7b7c6"/>`,
  blossom: `<g fill="#e7a1c4"><ellipse cx="12" cy="6.5" rx="2.6" ry="3.6"/><ellipse cx="12" cy="6.5" rx="2.6" ry="3.6" transform="rotate(72 12 12)"/><ellipse cx="12" cy="6.5" rx="2.6" ry="3.6" transform="rotate(144 12 12)"/><ellipse cx="12" cy="6.5" rx="2.6" ry="3.6" transform="rotate(216 12 12)"/><ellipse cx="12" cy="6.5" rx="2.6" ry="3.6" transform="rotate(288 12 12)"/></g><circle cx="12" cy="12" r="2" fill="#f7d36a"/>`,
  journal: `<rect x="5" y="3.5" width="14" height="17" rx="2" fill="#f4a7bb"/><rect x="7.5" y="3.5" width="1.6" height="17" fill="#e0809b"/><path d="M14.5 9.5c-.9-1.5-3.5-1.2-3.5.8 0 1.6 3.5 3.4 3.5 3.4s3.5-1.8 3.5-3.4c0-2-2.6-2.3-3.5-.8z" fill="#fffaf4" transform="translate(-1.5 0)"/>`,
  gear: `<path d="M12 8.5a3.5 3.5 0 1 0 0 7 3.5 3.5 0 0 0 0-7zm8 4.7v-2.4l-2.2-.5a6 6 0 0 0-.6-1.4l1.2-1.9-1.7-1.7-1.9 1.2a6 6 0 0 0-1.4-.6L13.2 3.6h-2.4l-.5 2.3a6 6 0 0 0-1.4.6L7 5.3 5.3 7l1.2 1.9a6 6 0 0 0-.6 1.4L3.6 10.8v2.4l2.3.5a6 6 0 0 0 .6 1.4L5.3 17 7 18.7l1.9-1.2a6 6 0 0 0 1.4.6l.5 2.3h2.4l.5-2.3a6 6 0 0 0 1.4-.6l1.9 1.2 1.7-1.7-1.2-1.9a6 6 0 0 0 .6-1.4z" fill="currentColor"/>`,
  close: `<path d="M6 6l12 12M18 6L6 18" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/>`,
  pin: `<path d="M14.5 3.5l6 6-2.5.8-3.3 3.3.3 3.9-1.5 1.5-3.5-3.5-4.5 4.5-1-1 4.5-4.5L5.5 11l1.5-1.5 3.9.3 3.3-3.3z" fill="currentColor"/>`,
  check: `<path d="M5 12.5l4.5 4.5L19 7.5" stroke="currentColor" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`,
  lock: `<rect x="5.5" y="10.5" width="13" height="9.5" rx="2" fill="currentColor"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5" stroke="currentColor" stroke-width="2" fill="none"/>`,
  note: `<rect x="5" y="4" width="14" height="16" rx="1.5" fill="#fff3c8"/><path d="M8 9h8M8 12h8M8 15h5" stroke="#c9a66a" stroke-width="1.2" stroke-linecap="round"/>`,
  music: `<path d="M9 17.5V6l10-2v11.5" stroke="#7b68a8" stroke-width="1.8" fill="none"/><circle cx="7" cy="17.5" r="2.5" fill="#7b68a8"/><circle cx="17" cy="15.5" r="2.5" fill="#7b68a8"/>`,
};

/** Plush → icon key. */
export const PLUSH_ICON: Record<string, string> = { plush_mochi: 'cat', plush_kitsu: 'fox', plush_bun: 'bunny', plush_paw: 'paw', plush_sprout: 'frog' };

export function icon(name: string, size = 24, cls = ''): string {
  const body = P[name] ?? P[PLUSH_ICON[name] ?? ''] ?? P.star;
  return `<svg class="ico ${cls}" width="${size}" height="${size}" viewBox="0 0 24 24" aria-hidden="true" focusable="false">${body}</svg>`;
}
