"""Build replaceable vector desktop chrome; copy the existing lake paintings.

No runtime dependencies. Existing paintings are copied unchanged, never edited.
Run from any directory with: python tools/build_pc_assets.py
"""
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "game/gui/pc"


def svg(name, body, width=128, height=128):
    path = DEST / (name + ".svg")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="{}" height="{}" viewBox="0 0 {} {}">'.format(width, height, width, height)
        + '<defs><linearGradient id="glass" x2="0.8" y2="1"><stop stop-color="#674080"/><stop offset="0.5" stop-color="#322044"/><stop offset="1" stop-color="#201830"/></linearGradient>'
        + '<linearGradient id="gold" x2="0.7" y2="1"><stop stop-color="#fff3c3"/><stop offset="0.5" stop-color="#d9ad68"/><stop offset="1" stop-color="#a47345"/></linearGradient>'
        + '<linearGradient id="paper" x2="0.2" y2="1"><stop stop-color="#fff0c9"/><stop offset="1" stop-color="#c9a77f"/></linearGradient></defs>'
        + body + '</svg>', encoding="utf-8")


def main():
    tile = '<rect x="5" y="8" width="118" height="116" rx="25" fill="#110b22" opacity="0.5"/><rect x="4" y="4" width="120" height="116" rx="24" fill="url(#glass)" stroke="url(#gold)" stroke-width="2.5"/><rect x="10" y="10" width="108" height="104" rx="18" fill="none" stroke="#f2dca0" stroke-opacity="0.22"/>'
    icons = {
        "bulletin": '<rect x="22" y="29" width="84" height="67" rx="5" fill="#6b3e40" stroke="url(#gold)" stroke-width="3"/><path d="M31 42 L58 40 L58 85 L31 83 Z M67 40 L95 42 L93 85 L67 84 Z" fill="url(#paper)" stroke="#a47a57"/><path d="M36 52 H52 M36 59 H52 M36 66 H49 M73 52 H88 M73 59 H88 M73 66 H86 M73 73 H83" stroke="#8f6470" stroke-width="2"/><circle cx="64" cy="29" r="9" fill="#ad5966" stroke="url(#gold)" stroke-width="2"/><path d="M61 25 L67 33 M67 25 L61 33" stroke="#e9bb87"/>',
        "routine": '<rect x="26" y="31" width="76" height="67" rx="5" fill="url(#paper)" stroke="url(#gold)" stroke-width="3"/><path d="M27 48 H101" stroke="#9d647f" stroke-width="10"/><path d="M40 24 V39 M64 24 V39 M88 24 V39" stroke="#f0cf8f" stroke-width="5" stroke-linecap="round"/><g fill="#967197"><path d="M37 59 H48 V69 H37 Z M56 59 H67 V69 H56 Z M75 59 H86 V69 H75 Z M37 77 H48 V87 H37 Z M56 77 H67 V87 H56 Z"/></g><path d="M77 80 L81 85 L91 73" fill="none" stroke="#9d637f" stroke-width="4"/>',
        "journal": '<path d="M29 24 L90 18 L101 95 L39 104 Q28 102 27 94 L18 34 Q18 26 29 24 Z" fill="#75518c" stroke="url(#gold)" stroke-width="2.5"/><path d="M30 26 L40 99 M44 35 L83 30 L91 85 L51 91 Z" fill="none" stroke="#d9b47c" stroke-width="1.5"/><path d="M66 41 L70 56 L85 58 L73 67 L76 81 L64 72 L52 78 L55 64 L45 55 L60 54 Z" fill="none" stroke="#e9c88d" stroke-width="1.6"/><path d="M68 101 Q74 64 108 43 Q108 70 78 83 L68 101" fill="url(#paper)" stroke="#d5b383"/><path d="M69 99 L102 49" stroke="#92758d" stroke-width="1.5"/>',
        "minigames": '<path d="M39 41 Q26 40 21 61 L14 87 Q14 105 26 98 L45 80 H83 L102 98 Q116 106 113 87 L105 59 Q101 40 89 41 Q65 48 39 41 Z" fill="#755583" stroke="url(#gold)" stroke-width="3"/><path d="M37 55 V77 M26 66 H48" stroke="#f0d197" stroke-width="6" stroke-linecap="round"/><circle cx="88" cy="57" r="4" fill="#eed191"/><circle cx="100" cy="68" r="4" fill="#bd9fc9"/><circle cx="77" cy="68" r="4" fill="#ce9f95"/><circle cx="88" cy="79" r="4" fill="#eed191"/><path d="M58 66 H63 M67 66 H72" stroke="#e5bf86" stroke-width="3"/>',
        "personalise": '<rect x="24" y="30" width="80" height="63" rx="4" fill="#48305f" stroke="url(#gold)" stroke-width="3"/><circle cx="45" cy="49" r="8" fill="#f0d29c"/><path d="M29 85 L54 61 L70 74 L83 57 L100 85 Z" fill="url(#gold)"/><path d="M38 102 H90" stroke="#ae879f" stroke-width="2"/>',
    }
    for name, body in icons.items():
        svg("icons/" + name, tile + body)
    glyphs = {
        "close": '<path d="M9 9 L27 27 M27 9 L9 27"/>',
        "minimise": '<path d="M8 23 H28"/>',
        "power": '<path d="M18 4 V18 M10 9 A13 13 0 1 0 26 9"/>',
        "sun": '<circle cx="18" cy="18" r="7"/><path d="M18 1 V6 M18 30 V35 M1 18 H6 M30 18 H35 M6 6 L10 10 M26 26 L30 30 M6 30 L10 26 M26 10 L30 6"/>',
        "moon": '<path d="M25 4 A15 15 0 1 0 32 26 A15 15 0 0 1 25 4 Z"/>',
        "check": '<circle cx="18" cy="18" r="15" fill="#332143"/><path d="M10 18 L16 24 L27 12"/>',
    }
    for name, body in glyphs.items():
        svg("icons/" + name, '<g fill="none" stroke="#f2d394" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">' + body + '</g>', 36, 36)
    for name, color, border in (("window", "#2a1d3bf5", "#c4a478"), ("window_active", "#2d1e40f5", "#f4d799"), ("button", "url(#glass)", "#b69372"), ("button_hover", "#6a427f", "#ffe5ad"), ("tile_hover", "#85649b55", "#ecd29d99")):
        svg(name, '<rect x="2" y="2" width="156" height="156" rx="19" fill="{}" stroke="{}" stroke-width="2"/><rect x="7" y="7" width="146" height="146" rx="14" fill="none" stroke="#e8cb91" stroke-opacity="0.15"/><path d="M15 27 Q15 15 27 15 M133 15 Q145 15 145 27 M15 133 Q15 145 27 145 M133 145 Q145 145 145 133" fill="none" stroke="#d8b57d" stroke-width="1.2"/>'.format(color, border), 160, 160)
    svg("taskbar", '<rect y="0" width="1920" height="96" fill="#281b3de8"/><path d="M0 1 H1920" stroke="#d8b67f" stroke-width="2"/><path d="M0 5 H1920" stroke="#b89ad6" stroke-opacity="0.2"/>', 1920, 96)
    wallpapers = DEST / "wallpapers"
    wallpapers.mkdir(parents=True, exist_ok=True)
    for name, source in (("daylight", "day"), ("twilight", "twilight"), ("moonlight", "night")):
        shutil.copy2(ROOT / "game/images/minigames/fishing/backgrounds" / (source + ".png"), wallpapers / (name + ".png"))


if __name__ == "__main__":
    main()
