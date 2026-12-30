# game/script.rpy

default intro_story_video = "Story.webm"
default mc_profile_done = False

# The name before one is chosen: the chosen character's own, Kaito or Akari (set_mc_gender). The name screen starts empty.
default mc_first_name = "Kaito"
# Keep this as your fixed family/last name.
default mc_last_name = "Kuzunoha"

default mc_gender = "male"
default mc_pronoun_subject = "he"
default mc_pronoun_object = "him"
default mc_pronoun_subject_cap = "He"
default mc_pronoun_object_cap = "Him"
default persistent.last_played_dlc = ""

init python:
    def resolve_story_video(base_name):
        candidates = [
            base_name,
            "movies/" + base_name,
            "video/" + base_name,
            "gui/intro/" + base_name,
        ]
        exts = [".webm", ".mp4", ".ogv", ".mkv", ".avi"]

        for c in candidates:
            if renpy.loadable(c):
                return c
            for ext in exts:
                p = c + ext
                if renpy.loadable(p):
                    return p
        return None


    def set_mc_gender(gender):
        s = renpy.store
        s.mc_gender = "female" if gender == "female" else "male"
        # Reset first name to the selected character's default until player types a custom one.
        s.mc_first_name = "Akari" if s.mc_gender == "female" else "Kaito"
        if s.mc_gender == "female":
            s.mc_pronoun_subject = "she"
            s.mc_pronoun_object = "her"
            s.mc_pronoun_subject_cap = "She"
            s.mc_pronoun_object_cap = "Her"
        else:
            s.mc_pronoun_subject = "he"
            s.mc_pronoun_object = "him"
            s.mc_pronoun_subject_cap = "He"
            s.mc_pronoun_object_cap = "Him"

    # finalize_mc_profile() is in ui_kit/screens/eui_profile.rpy, with the rules for names (UI Pass 2 B3).


label start:
    window hide
    scene black
    with dissolve
    $ mc_last_name = "Kuzunoha"

    $ _story_video = resolve_story_video(intro_story_video)
    if _story_video:
        $ renpy.movie_cutscene(_story_video)
    else:
        scene black
        centered "Video not found: [intro_story_video]"
    call screen intro_press_any_to_continue
    if not mc_profile_done:
        $ eui_name_start()
        call screen mc_profile_setup

    if mc_gender == "female":
        call female_route_start
    else:
        call male_route_start

    return
