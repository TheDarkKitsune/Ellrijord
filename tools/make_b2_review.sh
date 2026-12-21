#!/bin/sh
# Builds the B2 review sheets and full-size JPG copies in docs/ui_pass2/phase-B2 from output/ui-pass2/b2/screenshots.
set -e
cd "$(dirname "$0")/.."
A=output/ui-pass2/b2/screenshots
B=output/ui-pass2/before/screenshots
D=docs/ui_pass2/phase-B2
rm -rf "$D/before-after" "$D/screens" "$D"/*.jpg
mkdir -p "$D/before-after" "$D/screens"

python -B tools/make_before_after.py --before "$B" --after "$A" --out "$D/before-after" \
  display=front-settings-display:settings-display-en_gb \
  window-style=front-settings-visuals:settings-display-komic-en_gb \
  audio=front-settings-audio:settings-audio-en_gb \
  controls=front-settings-controls:settings-controls-buttons-en_gb \
  accessibility=front-settings-access:settings-access-en_gb \
  from-the-story=ingame-settings-female:settings-ingame-display-en_gb

python -B tools/make_before_after.py --before "$B" --after "$A" --out "$D" --cols 3 \
  --contact "pages-en_gb=settings-display-en_gb,settings-audio-en_gb,settings-text-en_gb,settings-gameplay-en_gb,settings-access-en_gb,settings-controls-keyboard-en_gb,settings-controls-buttons-en_gb,settings-controls-setup-en_gb,settings-ingame-display-en_gb" \
  --contact "languages=settings-display-de_de,settings-audio-fr_fr,settings-text-es_es,settings-gameplay-pt_br,settings-access-de_de,settings-controls-keyboard-fr_fr,settings-controls-buttons-es_es,settings-controls-setup-pt_br,settings-text-720p-de_de" \
  --contact "accessibility=settings-text-opendyslexic,settings-gameplay-opendyslexic,settings-access-reduced-motion-en_gb,settings-display-high-contrast,settings-audio-high-contrast,settings-access-high-contrast" \
  --contact "text-150=settings-display-text-150,settings-audio-text-150,settings-text-text-150,settings-gameplay-text-150,settings-access-text-150,settings-controls-keyboard-text-150,settings-controls-buttons-text-150,settings-controls-setup-text-150" \
  --contact "text-150-scrolled=settings-display-text-150-end,settings-audio-text-150-end,settings-text-text-150-end,settings-gameplay-text-150-end,settings-access-text-150-end,settings-controls-keyboard-text-150-end,settings-controls-buttons-text-150-end,settings-controls-setup-text-150-end" \
  --contact "text-150-de_de=settings-display-text-150-de_de,settings-audio-text-150-de_de,settings-text-text-150-de_de,settings-gameplay-text-150-de_de,settings-access-text-150-de_de,settings-controls-keyboard-text-150-de_de,settings-controls-buttons-text-150-de_de,settings-controls-setup-text-150-de_de" \
  --contact "text-150-de_de-scrolled=settings-display-text-150-de_de-end,settings-audio-text-150-de_de-end,settings-text-text-150-de_de-end,settings-gameplay-text-150-de_de-end,settings-access-text-150-de_de-end,settings-controls-keyboard-text-150-de_de-end,settings-controls-buttons-text-150-de_de-end,settings-controls-setup-text-150-de_de-end" \
  --contact "text-150-fr_fr=settings-display-text-150-fr_fr,settings-audio-text-150-fr_fr,settings-text-text-150-fr_fr,settings-gameplay-text-150-fr_fr,settings-access-text-150-fr_fr,settings-controls-keyboard-text-150-fr_fr,settings-controls-buttons-text-150-fr_fr,settings-controls-setup-text-150-fr_fr" \
  --contact "text-150-es_es=settings-display-text-150-es_es,settings-audio-text-150-es_es,settings-text-text-150-es_es,settings-gameplay-text-150-es_es,settings-access-text-150-es_es,settings-controls-keyboard-text-150-es_es,settings-controls-buttons-text-150-es_es,settings-controls-setup-text-150-es_es" \
  --contact "text-150-pt_br=settings-display-text-150-pt_br,settings-audio-text-150-pt_br,settings-text-text-150-pt_br,settings-gameplay-text-150-pt_br,settings-access-text-150-pt_br,settings-controls-keyboard-text-150-pt_br,settings-controls-buttons-text-150-pt_br,settings-controls-setup-text-150-pt_br" \
  --contact "text-150-opendyslexic=settings-display-text-150-opendyslexic,settings-audio-text-150-opendyslexic,settings-text-text-150-opendyslexic,settings-gameplay-text-150-opendyslexic,settings-access-text-150-opendyslexic,settings-controls-keyboard-text-150-opendyslexic,settings-controls-buttons-text-150-opendyslexic,settings-controls-setup-text-150-opendyslexic" \
  --contact "720p=settings-display-720p,settings-audio-720p,settings-text-720p,settings-gameplay-720p,settings-access-720p,settings-controls-keyboard-720p,settings-controls-buttons-720p,settings-controls-setup-720p,settings-text-720p-de_de" \
  --contact "states-and-prompts=confirm-reset-settings-en_gb,confirm-reset-settings-de_de,confirm-reset-buttons-en_gb,settings-remap-listen-en_gb,settings-display-dropdown,settings-display-focus,settings-controls-buttons-edited,settings-controls-setup-input-key,settings-controls-setup-input-pad,settings-audio-muted,settings-display-retired-style,settings-after-reset-de_de" \
  --contact "preview-check=probe-say-classic,probe-preview-classic,probe-say-komic,probe-preview-komic"

# Full-size copies of every page and Controls subpage, and the main accessibility captures.
python - <<'EOF'
from pathlib import Path
from PIL import Image
A = Path('output/ui-pass2/b2/screenshots'); D = Path('docs/ui_pass2/phase-B2/screens')
names = ['settings-%s-en_gb' % t for t in ('display', 'audio', 'text', 'gameplay', 'access')]
names += ['settings-controls-%s-en_gb' % s for s in ('keyboard', 'buttons', 'setup')]
names += ['settings-ingame-display-en_gb', 'settings-display-high-contrast', 'settings-access-reduced-motion-en_gb', 'settings-remap-listen-en_gb',
          'confirm-reset-settings-en_gb', 'settings-display-dropdown']
names += ['settings-%s-text-150' % p for p in ('display', 'audio', 'text', 'gameplay', 'access',
          'controls-keyboard', 'controls-buttons', 'controls-setup')]
for n in names:
    Image.open(A / (n + '.png')).convert('RGB').save(D / (n + '.jpg'), quality=90)
print(len(names), 'full-size copies')
EOF
du -sh "$D"
