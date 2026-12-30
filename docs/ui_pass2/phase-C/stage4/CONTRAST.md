# Contrast

Made by `tools/check_ui_contrast.py`. Text needs 4.5:1. Edges, tracks and focus rings need 3:1.

## Colour pairs

| Theme | Pair | Colours | Ratio | Needs |
|---|---|---|---|---|
| Normal | Text on the panel | `#4a3631` on `#fffaf4` | 10.86 | 4.5 |
| Normal | Descriptions on the panel | `#7a625a` on `#fffaf4` | 5.44 | 4.5 |
| Normal | Group labels, values and chosen rows | `#a33f62` on `#fffaf4` | 5.87 | 4.5 |
| Normal | Chosen row text on its surface | `#a33f62` on `#fdf1ea` | 5.50 | 4.5 |
| Normal | Text on the pink main button | `#4a3631` on `#f2b8c6` | 6.68 | 4.5 |
| Normal | Page list on plum | `#fffaf4` on `#21192f` | 16.25 | 4.5 |
| Normal | Edge of buttons, fields, tracks and switches | `#a98075` on `#fffaf4` | 3.35 | 3.0 |
| Normal | Focus ring | `#c4567a` on `#fffaf4` | 4.08 | 3.0 |
| Normal | Status: unlocked, available | `#2c6a4c` on `#dcefe5` | 5.35 | 4.5 |
| Normal | Status: coming soon, locked | `#4a3631` on `#fdf1ea` | 10.17 | 4.5 |
| Normal | Status: a track that is playing | `#4a3631` on `#f7d3dc` | 8.21 | 4.5 |
| Normal | Status: coming later, and "1 of 2" | `#40304e` on `#ece4f6` | 9.71 | 4.5 |
| Normal | Descriptions on a chosen row | `#7a625a` on `#fdf1ea` | 5.09 | 4.5 |
| Normal | A story's name on the band of its picture, over white | `#fffaf4` on `#5a5360` | 7.12 | 4.5 |
| High contrast | Text and descriptions on the panel | `#2a1a17` on `#fffaf4` | 16.08 | 4.5 |
| High contrast | Group labels and values | `#7a2446` on `#fffaf4` | 9.33 | 4.5 |
| High contrast | Text on a chosen or hovered row | `#2a1a17` on `#f7d3dc` | 12.16 | 4.5 |
| High contrast | Chosen row text | `#7a2446` on `#f7d3dc` | 7.06 | 4.5 |
| High contrast | Text on a filled button | `#ffffff` on `#7a2446` | 9.68 | 4.5 |
| High contrast | Unavailable control text | `#5f504b` on `#efe8e2` | 6.33 | 4.5 |
| High contrast | Page list on plum | `#ffffff` on `#21192f` | 16.87 | 4.5 |
| High contrast | Edge of controls | `#2a1a17` on `#ffffff` | 16.69 | 3.0 |
| High contrast | Edge of rows that are not chosen, hairlines | `#6e4b44` on `#fffaf4` | 7.35 | 3.0 |
| High contrast | Gold focus ring on a filled button | `#ffd76a` on `#7a2446` | 7.00 | 3.0 |
| High contrast | Gold lines on plum | `#ffd76a` on `#21192f` | 12.20 | 3.0 |
| High contrast | Dialogue text on the window over white | `#fffaf4` on `#1f2228` | 15.35 | 4.5 |
| KOMIC | Dialogue at 40% opacity, white scene | `#f8fcff` on `#534f57` | 7.76 | 4.5 |
| KOMIC | Speaker's name at 40% opacity, white scene | `#ffd9e6` on `#534f57` | 6.22 | 4.5 |
| KOMIC | Dialogue at 80% opacity, white scene | `#f8fcff` on `#3c3740` | 11.23 | 4.5 |
| KOMIC | Speaker's name at 80% opacity, white scene | `#ffd9e6` on `#3c3740` | 9.00 | 4.5 |
| KOMIC | Dialogue at 100% opacity, white scene | `#f8fcff` on `#231d27` | 15.95 | 4.5 |
| KOMIC | Speaker's name at 100% opacity, white scene | `#ffd9e6` on `#231d27` | 12.78 | 4.5 |
| Classic | Dialogue, white scene | `#f6f1ee` on `#231d28` | 14.66 | 4.5 |
| Classic | Speaker's name, white scene | `#f7b2d0` on `#231d28` | 9.57 | 4.5 |
| Classic | Story choice, white scene | `#fffaf4` on `#29242e` | 14.60 | 4.5 |
| Classic | Edge of the story choice, on its own surface | `#faece4` on `#29242e` | 13.12 | 3.0 |
| Classic | Story choice in focus, white scene | `#fffaf4` on `#201a25` | 16.37 | 4.5 |
| Classic | Edge of the story choice in focus, on its own surface | `#f7b2d0` on `#201a25` | 9.90 | 3.0 |
| Classic | Quick button sign, idle | `#fffaf4` on `#1a141f` | 17.39 | 3.0 |
| Classic | Quick button sign, hover | `#fffaf4` on `#603048` | 10.05 | 3.0 |
| Classic | Quick button sign, on | `#33202c` on `#f7b2d0` | 8.84 | 3.0 |
| KOMIC | Story choice, white scene | `#fffaf4` on `#29242e` | 14.60 | 4.5 |
| KOMIC | Edge of the story choice, on its own surface | `#fffaf4` on `#29242e` | 14.60 | 3.0 |
| KOMIC | Story choice in focus, white scene | `#fffaf4` on `#201a25` | 16.37 | 4.5 |
| KOMIC | Edge of the story choice in focus, on its own surface | `#f7b2d0` on `#201a25` | 9.90 | 3.0 |
| KOMIC | Quick button sign, idle | `#4a3631` on `#fffaf4` | 10.86 | 3.0 |
| KOMIC | Quick button sign, hover | `#4a3631` on `#fae0e8` | 9.07 | 3.0 |
| KOMIC | Quick button sign, on | `#ffffff` on `#a33f62` | 6.10 | 3.0 |
| Ellrijord | Dialogue at 40% opacity, black scene | `#4a3631` on `#b2afab` | 5.16 | 4.5 |
| Ellrijord | Dialogue at 60% opacity, black scene | `#4a3631` on `#d4d0cb` | 7.34 | 4.5 |
| Ellrijord | Dialogue at 80% opacity, black scene | `#4a3631` on `#f5f0ea` | 9.95 | 4.5 |
| Ellrijord | Dialogue at 100% opacity, black scene | `#4a3631` on `#fffaf4` | 10.86 | 4.5 |
| Ellrijord | Speaker's name, the usual colour | `#a33f62` on `#fffaf4` | 5.87 | 4.5 |
| Ellrijord | The player's own name | `#55365f` on `#ebdcef` | 7.70 | 4.5 |
| Ellrijord | Story choice, white scene | `#4a3631` on `#fffaf4` | 10.86 | 4.5 |
| Ellrijord | Story choice, black scene | `#4a3631` on `#fffaf4` | 10.86 | 4.5 |
| Ellrijord | Story choice in focus, white scene | `#a33f62` on `#fae0e8` | 4.90 | 4.5 |
| Ellrijord | Story choice in focus, black scene | `#a33f62` on `#fae0e8` | 4.90 | 4.5 |
| Ellrijord | Quick menu, in focus, white scene | `#4a3631` on `#f7d3dc` | 8.21 | 4.5 |
| Ellrijord | Quick menu, in focus, black scene | `#4a3631` on `#f7d3dc` | 8.21 | 4.5 |
| Ellrijord | Quick menu, switched on, white scene | `#ffffff` on `#a33f62` | 6.10 | 4.5 |
| Ellrijord | Quick menu, switched on, black scene | `#ffffff` on `#a33f62` | 6.10 | 4.5 |
| Ellrijord | Edge of the choice in focus, on its own surface | `#a33f62` on `#fae0e8` | 4.90 | 3.0 |
| Ellrijord | Edge of the choice in focus, beside the paper of the others | `#a33f62` on `#fffaf4` | 5.87 | 3.0 |
| Ellrijord | Edge of a choice, on its paper | `#a98075` on `#fffaf4` | 3.35 | 3.0 |

## Measured in screenshots

The most common colour in a small area of the real screen, and the colour furthest from it.

| What | Screenshot | Colours | Ratio | Needs |
|---|---|---|---|---|
| Main button text, normal | `settings-display-en_gb` | `#4a3631` on `#ee92aa` | 5.01 | 4.5 |
| Slider track edge, normal | `settings-text-en_gb` | `#a98075` on `#fffaf4` | 3.35 | 3.0 |
| Button edge, normal | `settings-display-en_gb` | `#a98075` on `#fffaf4` | 3.35 | 3.0 |
| Description, normal | `settings-display-en_gb` | `#7a625a` on `#fffaf4` | 5.44 | 4.5 |
| Page list, chosen, high contrast | `settings-display-high-contrast` | `#7a2446` on `#f7d3dc` | 7.06 | 4.5 |
| Page list, other, high contrast | `settings-display-high-contrast` | `#ffffff` on `#1b1223` | 18.14 | 4.5 |
| Description, high contrast | `settings-display-high-contrast` | `#2a1a17` on `#fffaf4` | 16.08 | 4.5 |
| Filled button text, high contrast | `settings-display-high-contrast` | `#ffffff` on `#7a2446` | 9.68 | 4.5 |
| Value, high contrast | `settings-text-high-contrast` | `#7a2446` on `#fffaf4` | 9.33 | 4.5 |
| Slider track, high contrast | `settings-text-high-contrast` | `#2a1a17` on `#fffaf4` | 16.08 | 3.0 |
| Reset button edge, high contrast | `settings-display-high-contrast` | `#fffaf4` on `#120c1c` | 18.48 | 3.0 |
| Reset button text, high contrast | `settings-display-high-contrast` | `#fffaf4` on `#120c1c` | 18.48 | 4.5 |
| Prompt text, high contrast | `confirm-reset-settings-high-contrast` | `#2a1a17` on `#fffaf4` | 16.08 | 4.5 |
| Remap warning, high contrast | `settings-remap-conflict-high-contrast` | `#7a2446` on `#fffaf4` | 9.33 | 4.5 |
| Classic dialogue, high contrast | `probe-say-classic-high-contrast` | `#fffaf2` on `#04070e` | 19.40 | 4.5 |
| KOMIC dialogue, high contrast | `probe-say-komic-high-contrast` | `#fffaf2` on `#14090d` | 18.80 | 4.5 |
| Classic choice, high contrast | `choice-classic-high-contrast` | `#fffaf4` on `#120c1c` | 18.48 | 4.5 |
| Classic choice in focus, high contrast | `choice-classic-high-contrast` | `#ffffff` on `#54142e` | 13.85 | 4.5 |
| KOMIC choice, high contrast | `choice-komic-high-contrast` | `#fffaf4` on `#120c1c` | 18.48 | 4.5 |
| KOMIC choice in focus, high contrast | `choice-komic-high-contrast` | `#ffffff` on `#54142e` | 13.85 | 4.5 |
| KOMIC dialogue at 40% over white | `say-komic-40-on-bright` | `#f8fcff` on `#514b4f` | 8.25 | 4.5 |
| KOMIC dialogue at 40% over black | `say-komic-40-on-dark` | `#f8fcff` on `#14101a` | 18.20 | 4.5 |
| Ellrijord dialogue at 40% over white | `say-ellrijord-40-on-bright` | `#4a3631` on `#fcf7ef` | 10.57 | 4.5 |
| Ellrijord dialogue at 40% over black | `say-ellrijord-40-on-dark` | `#4a3631` on `#b5b2b0` | 5.35 | 4.5 |
| Ellrijord dialogue, high contrast | `probe-say-ellrijord-high-contrast` | `#2a1a17` on `#fffaf4` | 16.08 | 4.5 |
| News: the title on the picture | `standard/news-posts` | `#fffaf4` on `#3b3140` | 11.91 | 4.5 |
| Roadmap: words on the background | `standard/roadmap` | `#fffaf4` on `#211933` | 16.17 | 4.5 |
| Extras: Gallery on its picture | `standard/extras` | `#fffaf4` on `#251527` | 16.65 | 4.5 |
| Extras: the line under a name | `standard/extras` | `#7a625a` on `#ffffff` | 5.64 | 4.5 |
| Collections: not found yet | `standard/collections-some` | `#7a625a` on `#fff8e6` | 5.33 | 4.5 |
| Achievements: locked | `standard/achievements-some` | `#a33f62` on `#fffaf4` | 5.87 | 4.5 |
| Music room: the artist | `standard/music-playing` | `#7a625a` on `#fffaf4` | 5.44 | 4.5 |
| DLC library: the name on its picture | `standard/dlc-starlit` | `#fffaf4` on `#1e192b` | 16.46 | 4.5 |
| DLC library: a name in the list | `standard/dlc-starlit` | `#4a3631` on `#ffffff` | 11.27 | 4.5 |
| DLC library: available | `standard/dlc-free` | `#4c3833` on `#dcefe5` | 9.12 | 4.5 |
| Secrets Vault: the line of a code | `standard/vault-some` | `#4a3631` on `#ffffff` | 11.27 | 4.5 |
| News: the title on the picture | `contrast/news-posts` | `#fffaf4` on `#1b1523` | 17.17 | 4.5 |
| Roadmap: words on the background | `contrast/roadmap` | `#fffaf4` on `#130d20` | 18.29 | 4.5 |
| Extras: Gallery on its picture | `contrast/extras` | `#fffaf4` on `#150e1d` | 18.19 | 4.5 |
| Extras: the line under a name | `contrast/extras` | `#2a1a17` on `#ffffff` | 16.69 | 4.5 |
| Collections: not found yet | `contrast/collections-some` | `#2a1a17` on `#ffffff` | 16.69 | 4.5 |
| Achievements: locked | `contrast/achievements-some` | `#7a2446` on `#ffffff` | 9.68 | 4.5 |
| Music room: the artist | `contrast/music-playing` | `#2a1a17` on `#fffaf4` | 16.08 | 4.5 |
| DLC library: the name on its picture | `contrast/dlc-starlit` | `#fffaf4` on `#1e192b` | 16.46 | 4.5 |
| DLC library: a name in the list | `contrast/dlc-starlit` | `#2a1a17` on `#f7d3dc` | 12.16 | 4.5 |
| DLC library: available | `contrast/dlc-free` | `#4c3833` on `#dcefe5` | 9.12 | 4.5 |
| Secrets Vault: the line of a code | `contrast/vault-some` | `#2a1a17` on `#ffffff` | 16.69 | 4.5 |
| Player Hub: the day over the scene | `standard/overview` | `#fffaf4` on `#554c5f` | 7.83 | 4.5 |
| Player Hub: the place on its picture | `standard/overview` | `#fff8f3` on `#171429` | 17.09 | 4.5 |
| Player Hub: a tab that isn't open | `standard/overview` | `#7a625a` on `#fdf1ea` | 5.09 | 4.5 |
| Player Hub: the open tab | `standard/overview` | `#a33f62` on `#ffffff` | 6.10 | 4.5 |
| Quests: what kind it is | `standard/quests-active` | `#7a625a` on `#ffffff` | 5.64 | 4.5 |
| Quests: how far it is | `standard/quests-active` | `#a33f62` on `#ffffff` | 6.10 | 4.5 |
| Inventory: an empty place | `standard/inventory-some` | `#836c64` on `#fff8e6` | 4.62 | 4.5 |
| Collectibles: not found yet | `standard/collectibles-some` | `#7a625a` on `#fff8e6` | 5.33 | 4.5 |
| Characters: affinity | `standard/characters` | `#40304e` on `#ece4f6` | 9.71 | 4.5 |
| Characters: the pink tag | `standard/characters` | `#8f3354` on `#f7d3dc` | 5.53 | 4.5 |
| Characters: Year 1 | `standard/characters` | `#40304e` on `#ece4f6` | 9.71 | 4.5 |
| Map: a room on the plan | `standard/map-home` | `#4a3631` on `#fbefd9` | 9.90 | 4.5 |
| Map: where you are | `standard/map-home` | `#8f3354` on `#f7d3dc` | 5.53 | 4.5 |
| Map: a place that is locked | `standard/map-school` | `#7a625a` on `#ffffff` | 5.64 | 4.5 |
| Player Hub: the day over the scene | `contrast/overview` | `#fffaf4` on `#1c1627` | 16.95 | 4.5 |
| Player Hub: the place on its picture | `contrast/overview` | `#fff8f3` on `#110d1d` | 18.17 | 4.5 |
| Player Hub: a tab that isn't open | `contrast/overview` | `#2a1a17` on `#ffffff` | 16.69 | 4.5 |
| Player Hub: the open tab | `contrast/overview` | `#7a2446` on `#f7d3dc` | 7.06 | 4.5 |
| Quests: what kind it is | `contrast/quests-active` | `#2a1a17` on `#f7d3dc` | 12.16 | 4.5 |
| Quests: how far it is | `contrast/quests-active` | `#7a2446` on `#f7d3dc` | 7.06 | 4.5 |
| Inventory: an empty place | `contrast/inventory-some` | `#3a2b28` on `#ffffff` | 13.50 | 4.5 |
| Collectibles: not found yet | `contrast/collectibles-some` | `#2a1a17` on `#ffffff` | 16.69 | 4.5 |
| Characters: affinity | `contrast/characters` | `#40304e` on `#ece4f6` | 9.71 | 4.5 |
| Characters: the pink tag | `contrast/characters` | `#8f3354` on `#f7d3dc` | 5.53 | 4.5 |
| Characters: Year 1 | `contrast/characters` | `#40304e` on `#ece4f6` | 9.71 | 4.5 |
| Map: a room on the plan | `contrast/map-home` | `#4a3631` on `#fbefd9` | 9.90 | 4.5 |
| Map: where you are | `contrast/map-home` | `#8f3354` on `#f7d3dc` | 5.53 | 4.5 |
| Map: a place that is locked | `contrast/map-school` | `#2a1a17` on `#ffffff` | 16.69 | 4.5 |
| Room: day and time | `standard/room-home-bed` | `#7a625a` on `#fffaf4` | 5.44 | 4.5 |
| Room: the place | `standard/room-home-bed` | `#4a3631` on `#fffaf4` | 10.86 | 4.5 |
| Room: nobody is here | `standard/room-home-bed` | `#7a625a` on `#fffaf4` | 5.44 | 4.5 |
| Room: an action | `standard/room-home-bed` | `#4a3631` on `#fffaf4` | 10.86 | 4.5 |
| Room: the name of something in the picture | `standard/room-home-bed` | `#4a3631` on `#fffaf4` | 10.86 | 4.5 |
| Room: how long a conversation takes | `standard/room-friends-aria` | `#4a3631` on `#fffaf4` | 10.86 | 4.5 |
| Tutorial: which step | `standard/tutorial-pc` | `#7a625a` on `#fffaf4` | 5.44 | 4.5 |
| Map: about the chosen place | `standard/map-night` | `#7a625a` on `#fffaf4` | 5.44 | 4.5 |
| Map: when a place is open | `standard/map-night` | `#7a625a` on `#ffffff` | 5.64 | 4.5 |
| Map: the chosen place on the picture | `standard/map-night` | `#4a3631` on `#ed90a9` | 4.92 | 4.5 |
| Wait: until when | `standard/wait` | `#7a625a` on `#ffffff` | 5.64 | 4.5 |
| Popup: what happened | `standard/popup-quest` | `#a33f62` on `#fffaf4` | 5.87 | 4.5 |
| Popup: the words | `standard/popup-quest` | `#7a625a` on `#fffaf4` | 5.44 | 4.5 |
| PC: the name of an app | `standard/pc-desktop-daylight` | `#4a3631` on `#fffaf4` | 10.86 | 4.5 |
| PC: Shut down | `standard/pc-bulletin` | `#4a3631` on `#fffaf4` | 10.86 | 4.5 |
| PC: the day | `standard/pc-bulletin` | `#7a625a` on `#fffaf4` | 5.44 | 4.5 |
| PC, Daily routines: the remark | `standard/pc-routine` | `#7a625a` on `#fffaf4` | 5.44 | 4.5 |
| PC, Wallpaper: which one is applied | `standard/pc-personalise` | `#7a625a` on `#ffffff` | 5.64 | 4.5 |
| Room: day and time | `contrast/room-home-bed` | `#2a1a17` on `#fffaf4` | 16.08 | 4.5 |
| Room: the place | `contrast/room-home-bed` | `#2a1a17` on `#fffaf4` | 16.08 | 4.5 |
| Room: nobody is here | `contrast/room-home-bed` | `#2a1a17` on `#fffaf4` | 16.08 | 4.5 |
| Room: an action | `contrast/room-home-bed` | `#2a1a17` on `#ffffff` | 16.69 | 4.5 |
| Room: the name of something in the picture | `contrast/room-home-bed` | `#2a1a17` on `#ffffff` | 16.69 | 4.5 |
| Room: how long a conversation takes | `contrast/room-friends-aria` | `#2a1a17` on `#fffaf4` | 16.08 | 4.5 |
| Tutorial: which step | `contrast/tutorial-pc` | `#2a1a17` on `#fffaf4` | 16.08 | 4.5 |
| Map: about the chosen place | `contrast/map-night` | `#2a1a17` on `#fffaf4` | 16.08 | 4.5 |
| Map: when a place is open | `contrast/map-night` | `#2a1a17` on `#ffffff` | 16.69 | 4.5 |
| Map: the chosen place on the picture | `contrast/map-night` | `#ffffff` on `#7a2446` | 9.68 | 4.5 |
| Wait: until when | `contrast/wait` | `#2a1a17` on `#ffffff` | 16.69 | 4.5 |
| Popup: what happened | `contrast/popup-quest` | `#7a2446` on `#fffaf4` | 9.33 | 4.5 |
| Popup: the words | `contrast/popup-quest` | `#2a1a17` on `#fffaf4` | 16.08 | 4.5 |
| PC: the name of an app | `contrast/pc-desktop-daylight` | `#2a1a17` on `#fffaf4` | 16.08 | 4.5 |
| PC: Shut down | `contrast/pc-bulletin` | `#2a1a17` on `#ffffff` | 16.69 | 4.5 |
| PC: the day | `contrast/pc-bulletin` | `#2a1a17` on `#fffaf4` | 16.08 | 4.5 |
| PC, Daily routines: the remark | `contrast/pc-routine` | `#2a1a17` on `#fffaf4` | 16.08 | 4.5 |
| PC, Wallpaper: which one is applied | `contrast/pc-personalise` | `#2a1a17` on `#f7d3dc` | 12.16 | 4.5 |
| Games: what the game is | `standard/games` | `#7a625a` on `#fffaf4` | 5.44 | 4.5 |
| Games: how far you are | `standard/games` | `#40304e` on `#ece4f6` | 9.71 | 4.5 |
| Games: Play | `standard/games` | `#4a3631` on `#f19cb3` | 5.45 | 4.5 |
| Memory: the size of a board | `standard/memory-setup` | `#7a625a` on `#ffffff` | 5.64 | 4.5 |
| Memory: more will open | `standard/memory-setup` | `#7a625a` on `#fffaf4` | 5.44 | 4.5 |
| Memory: the title on the picture | `standard/memory-play` | `#fffaf4` on `#291d38` | 15.25 | 4.5 |
| Memory: what a number means | `standard/memory-play` | `#7a625a` on `#ffffff` | 5.64 | 4.5 |
| Memory: what Tsuki says | `standard/memory-play` | `#4a3631` on `#fff8e6` | 10.64 | 4.5 |
| Memory: the hint | `standard/memory-play` | `#7a625a` on `#fffaf4` | 5.44 | 4.5 |
| Memory: a new best | `standard/memory-done-best` | `#6b4a12` on `#f6e3b8` | 6.35 | 4.5 |
| Fishing: what the lake holds | `standard/fishing-setup` | `#4a3631` on `#fffaf4` | 10.86 | 4.5 |
| Fishing: the rod you have | `standard/fishing-setup` | `#7a625a` on `#ffffff` | 5.64 | 4.5 |
| Fishing: the time and the rod | `standard/fishing-hooked` | `#7a625a` on `#fffaf4` | 5.44 | 4.5 |
| Fishing: a number at the top | `standard/fishing-hooked` | `#4a3631` on `#fffaf4` | 10.86 | 4.5 |
| Fishing: the hint over the water | `standard/fishing-hooked` | `#4a3631` on `#fffaf4` | 10.86 | 4.5 |
| Fishing: the guardian listens | `standard/fishing-legend` | `#40304e` on `#ece4f6` | 9.71 | 4.5 |
| Fishing: slowed | `standard/fishing-slowed` | `#ffd2a8` on `#1a1226` | 12.98 | 4.5 |
| Pause: Resume fishing | `standard/fishing-pause` | `#4a3631` on `#f5aabe` | 6.11 | 4.5 |
| Result: how it ended | `standard/fishing-result` | `#7a625a` on `#fffaf4` | 5.44 | 4.5 |
| Result: the points | `standard/fishing-result` | `#a33f62` on `#fffaf4` | 5.87 | 4.5 |
| Result: how rare a fish is | `standard/fishing-result` | `#7a625a` on `#ffffff` | 5.64 | 4.5 |
| Journal: not caught yet | `standard/fishing-journal` | `#7a625a` on `#ffffff` | 5.64 | 4.5 |
| Journal: the story of a fish | `standard/fishing-journal` | `#4a3631` on `#fffaf4` | 10.86 | 4.5 |
| Midgard: the heading | `standard/map-midday` | `#fffaf4` on `#554459` | 8.58 | 4.5 |
| Games: what the game is | `contrast/games` | `#2a1a17` on `#fffaf4` | 16.08 | 4.5 |
| Games: how far you are | `contrast/games` | `#40304e` on `#ece4f6` | 9.71 | 4.5 |
| Games: Play | `contrast/games` | `#ffffff` on `#54142e` | 13.85 | 4.5 |
| Memory: the size of a board | `contrast/memory-setup` | `#2a1a17` on `#ffffff` | 16.69 | 4.5 |
| Memory: more will open | `contrast/memory-setup` | `#2a1a17` on `#fffaf4` | 16.08 | 4.5 |
| Memory: the title on the picture | `contrast/memory-play` | `#fffaf4` on `#160f21` | 17.99 | 4.5 |
| Memory: what a number means | `contrast/memory-play` | `#2a1a17` on `#ffffff` | 16.69 | 4.5 |
| Memory: what Tsuki says | `contrast/memory-play` | `#2a1a17` on `#ffffff` | 16.69 | 4.5 |
| Memory: the hint | `contrast/memory-play` | `#2a1a17` on `#fffaf4` | 16.08 | 4.5 |
| Memory: a new best | `contrast/memory-done-best` | `#6b4a12` on `#f6e3b8` | 6.35 | 4.5 |
| Fishing: what the lake holds | `contrast/fishing-setup` | `#2a1a17` on `#fffaf4` | 16.08 | 4.5 |
| Fishing: the rod you have | `contrast/fishing-setup` | `#2a1a17` on `#f7d3dc` | 12.16 | 4.5 |
| Fishing: the time and the rod | `contrast/fishing-hooked` | `#2a1a17` on `#fffaf4` | 16.08 | 4.5 |
| Fishing: a number at the top | `contrast/fishing-hooked` | `#2a1a17` on `#fffaf4` | 16.08 | 4.5 |
| Fishing: the hint over the water | `contrast/fishing-hooked` | `#2a1a17` on `#ffffff` | 16.69 | 4.5 |
| Fishing: the guardian listens | `contrast/fishing-legend` | `#40304e` on `#ece4f6` | 9.71 | 4.5 |
| Fishing: slowed | `contrast/fishing-slowed` | `#ffd2a8` on `#1a1226` | 12.98 | 4.5 |
| Pause: Resume fishing | `contrast/fishing-pause` | `#ffffff` on `#54142e` | 13.85 | 4.5 |
| Result: how it ended | `contrast/fishing-result` | `#2a1a17` on `#fffaf4` | 16.08 | 4.5 |
| Result: the points | `contrast/fishing-result` | `#7a2446` on `#fffaf4` | 9.33 | 4.5 |
| Result: how rare a fish is | `contrast/fishing-result` | `#2a1a17` on `#ffffff` | 16.69 | 4.5 |
| Journal: not caught yet | `contrast/fishing-journal` | `#2a1a17` on `#ffffff` | 16.69 | 4.5 |
| Journal: the story of a fish | `contrast/fishing-journal` | `#2a1a17` on `#fffaf4` | 16.08 | 4.5 |
| Midgard: the heading | `contrast/map-midday` | `#fffaf4` on `#1c1526` | 17.08 | 4.5 |

## Long choices over a bright scene, measured in the game

The lowest value in any window of 100 pixels along the words, in focus and not. Text needs 4.5:1.

| Screenshot | Colours | Lowest ratio |
|---|---|---|
| `choice-classic-125-long-on-bright` | `#fffaf4` on `#29232d` | 14.74 |
| `choice-classic-150-long-on-bright` | `#fffaf4` on `#29232d` | 14.74 |
| `choice-classic-cinzel-100-long-on-bright` | `#fffaf4` on `#29232d` | 14.74 |
| `choice-classic-cinzel-max-long-on-bright` | `#fffaf4` on `#29232d` | 14.74 |
| `choice-classic-dejavusans-100-long-on-bright` | `#fffaf4` on `#29232d` | 14.74 |
| `choice-classic-dejavusans-max-long-on-bright` | `#fffaf4` on `#29232d` | 14.74 |
| `choice-classic-long-on-bright` | `#fffaf4` on `#29232d` | 14.74 |
| `choice-classic-max-long-on-bright` | `#fffaf4` on `#29232d` | 14.74 |
| `choice-classic-opendyslexic-100-long-on-bright` | `#fffaf4` on `#29232d` | 14.74 |
| `choice-classic-opendyslexic-max-long-on-bright` | `#fffaf4` on `#29232d` | 14.74 |
| `choice-classic-water_lemon-100-long-on-bright` | `#fef9f3` on `#29232d` | 14.61 |
| `choice-classic-water_lemon-max-long-on-bright` | `#fffaf4` on `#29232d` | 14.74 |
| `choice-ellrijord-125-long-on-bright` | `#a33f62` on `#fae0e8` | 4.90 |
| `choice-ellrijord-150-long-on-bright` | `#a33f62` on `#fae0e8` | 4.90 |
| `choice-ellrijord-cinzel-100-long-on-bright` | `#a33f62` on `#fae0e8` | 4.90 |
| `choice-ellrijord-cinzel-max-long-on-bright` | `#a33f62` on `#fae0e8` | 4.90 |
| `choice-ellrijord-dejavusans-100-long-on-bright` | `#a33f62` on `#fae0e8` | 4.90 |
| `choice-ellrijord-dejavusans-max-long-on-bright` | `#a33f62` on `#fae0e8` | 4.90 |
| `choice-ellrijord-long-on-bright` | `#a33f62` on `#fae0e8` | 4.90 |
| `choice-ellrijord-max-long-on-bright` | `#a33f62` on `#fae0e8` | 4.90 |
| `choice-ellrijord-opendyslexic-100-long-on-bright` | `#a33f62` on `#fae0e8` | 4.90 |
| `choice-ellrijord-opendyslexic-max-long-on-bright` | `#a33f62` on `#fae0e8` | 4.90 |
| `choice-ellrijord-water_lemon-100-long-on-bright` | `#a33f62` on `#fae0e8` | 4.90 |
| `choice-ellrijord-water_lemon-max-long-on-bright` | `#a33f62` on `#fae0e8` | 4.90 |
| `choice-komic-125-long-on-bright` | `#fffaf4` on `#29232d` | 14.74 |
| `choice-komic-150-long-on-bright` | `#fffaf4` on `#29232d` | 14.74 |
| `choice-komic-cinzel-100-long-on-bright` | `#fcf7f2` on `#29232d` | 14.37 |
| `choice-komic-cinzel-max-long-on-bright` | `#fffaf4` on `#29232d` | 14.74 |
| `choice-komic-dejavusans-100-long-on-bright` | `#fffaf4` on `#29232d` | 14.74 |
| `choice-komic-dejavusans-max-long-on-bright` | `#fffaf4` on `#29232d` | 14.74 |
| `choice-komic-long-on-bright` | `#fffaf4` on `#29232d` | 14.74 |
| `choice-komic-max-long-on-bright` | `#fffaf4` on `#29232d` | 14.74 |
| `choice-komic-opendyslexic-100-long-on-bright` | `#fffaf4` on `#29232d` | 14.74 |
| `choice-komic-opendyslexic-max-long-on-bright` | `#fffaf4` on `#29232d` | 14.74 |
| `choice-komic-water_lemon-100-long-on-bright` | `#fffaf4` on `#29232d` | 14.74 |
| `choice-komic-water_lemon-max-long-on-bright` | `#fffaf4` on `#29232d` | 14.74 |
