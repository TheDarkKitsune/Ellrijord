################################################################################
##
## Controller Support Expansion for Ren'Py by Feniks (feniksdev.itch.io / feniksdev.com)
## v1.0
##
################################################################################
## This file contains code for a controller-friendly on-screen keyboard in
## Ren'Py. It includes a screen to display the keyboard to the player which
## supports several button shortcuts.
##
## If you use this code in your projects, credit me as Feniks @ feniksdev.com
##
## The backend can be found in 01_controller_input.rpy.
##
## Leave a comment on the tool page on itch.io if you run into any issues.
################################################################################

## How wide the keyboard keys are
define pad_config.KEYBOARD_BUTTON_WIDTH = 120
## How tall the keyboard keys are
define pad_config.KEYBOARD_BUTTON_HEIGHT = 90
## How much space is between the keyboard keys
define pad_config.KEYBOARD_BUTTON_SPACING = 5


style pad_prompt_hbox:
    spacing 12
style pad_prompt_text:
    yalign 0.5

## The keyboard itself, onscreen_keyboard, is in ui_kit/screens/eui_controller.rpy.
