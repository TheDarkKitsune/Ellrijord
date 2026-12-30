# The main menu's art

`reference.png` is the owner's design (30 December 2026). It is not in the game.
`reference_icon_buttons.png` is the owner's picture after which the square buttons in the corner were drawn. It isn't in the game either.

`python -B tools/build_main_menu_assets.py` draws everything in `game/gui/main_menu/` from it: the letters of the title are traced from the
picture, all other shapes are drawn in code. The subtitle is set in Lora (SIL OFL 1.1). Each picture is transparent and twice its size on
the 1920x1080 canvas. The logo is `game/gui/main_menu/<theme>/logo.png`, one for the light, dark and twilight menu.
