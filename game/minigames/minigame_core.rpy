# Shared entry point, presentation and result contract for optional activities.
# Launch with `call ell_minigames` from the normal story context (Day 2+).

default ell_minigame_last_result = None

init -4 python:
    ELL_MINIGAMES = {
        "tsuki_memory": {
            "title": "Tsuki's Memory Challenge",
            "description": "Find the matching pairs in Tsuki's plushie deck.",
            "label": "ellrijord_memory",
            "unlock_day": 2,
        },
    }

    def ell_minigame_available(minigame_id):
        entry = ELL_MINIGAMES.get(minigame_id)
        return bool(entry and ell_day >= entry["unlock_day"])

    def ell_minigame_result(minigame_id, status, **details):
        # Results are save-local data. Future rewards/reactions can consume this
        # after the label returns, without being triggered by screen prediction.
        return dict(details, minigame_id=minigame_id, status=status)


label ell_minigames(_previous_quick_menu=None):
    if ell_day < 2:
        return
    $ _previous_quick_menu = quick_menu
    $ quick_menu = False
    $ renpy.stop_skipping()
    while True:
        call screen ell_minigames_menu
        if not ell_minigame_available(_return):
            $ quick_menu = _previous_quick_menu
            return
        call expression ELL_MINIGAMES[_return]["label"] from ell_minigames_dispatch
