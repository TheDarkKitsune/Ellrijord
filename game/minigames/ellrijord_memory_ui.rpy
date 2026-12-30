# Presentation only. Replace the PNG layers or paths here to reskin the game.
# Match rules, timekeeping, results and personal bests live in ellrijord_memory.

init -2 python:
    ELL_MEMORY_TSUKI_ART = "gui/inventory_system/collectibles/tsuki_plushies.png"
    ELL_MEMORY_REACTIONS = {
        "ready": ("Ready? Let's find all their little friends!",),
        "thinking": ("Where was the other one hiding?", "Take your time. I believe in you!"),
        "match": ("A perfect pair! Look at them together.", "One more plushie reunion!", "You remembered! I knew you would."),
        "miss": ("Not quite! Remember where those two are hiding.", "Ooh, close. We'll find their friends next time."),
        "complete": ("All together again! That was lovely. Another round?",),
    }

    def ell_memory_time(seconds):
        seconds = max(0, int(seconds))
        return "{:02d}:{:02d}".format(seconds // 60, seconds % 60)

    def ell_memory_reaction(game):
        choices = ELL_MEMORY_REACTIONS[getattr(game, "reaction", "ready")]
        return choices[game.moves % len(choices)]


transform ell_memory_face_out:
    xalign 0.5
    yalign 0.5
    xzoom 1.0
    easein 0.12 xzoom 0.0
    alpha 0.0

transform ell_memory_face_in:
    xalign 0.5
    yalign 0.5
    alpha 0.0
    xzoom 0.0
    pause 0.12
    alpha 1.0
    easeout 0.14 xzoom 1.0


