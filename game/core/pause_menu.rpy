################################################################################
# ELLRIJORD - CUSTOM SHOWMENU / PAUSE MENU
################################################################################


init -10 python:
    # Route Esc/right-click through Ren'Py's real game-menu stack so Return()
    # from nested screens like preferences cleanly restores gameplay.
    config.game_menu_action = ShowMenu("showmenu")
