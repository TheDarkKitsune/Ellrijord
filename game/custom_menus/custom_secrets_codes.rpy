# custom_secrets_codes.rpy
# Standalone Secrets code-entry screen and unlock handlers.

default secrets_feedback = "Enter a secret code to unlock special content."
default persistent.secret_codes_redeemed = set()
default persistent.music_room_unlocked_keys = set()
default persistent.secret_cheats_unlocked = False

init -2 python:
    import os

    SECRET_CODE_DATA = {
        "STARFALL": {
            "title": "Secret Images Unlocked",
            "desc": "Unlocks all images from the Secret gallery tab.",
            "list": "unlock secret gallery images",
            "type": "secret_gallery",
            "repeatable": True,
        },
        "MELODYKEY": {
            "title": "Music Vault Unlocked",
            "desc": "Unlocks all music room tracks.",
            "list": "unlock all music tracks",
            "type": "all_music",
            "repeatable": True,
        },
        "VOIDMODE": {
            "title": "Cheats Unlocked",
            "desc": "Unlocks developer cheats/features flag.",
            "type": "cheats",
        },
        "FOGRESET": {
            "title": "Collectibles Reset",
            "desc": "Relocks hidden image and plushie discoveries so they can be found again.",
            "list": "reset hidden image and plushie discoveries",
            "type": "reset",
            "done": "Collectibles Reset: hidden images and plushies relocked.",
            "repeatable": True,
        },
        "MUTEVAULT": {
            "title": "Music Discoveries Reset",
            "desc": "Relocks all discovered music tracks.",
            "list": "relock all discovered music tracks",
            "type": "reset",
            "done": "Music Discoveries Reset: all music tracks relocked.",
            "repeatable": True,
        },
    }

    # What the screen says about the last code, until the player leaves it: kind "done", "wrong" or "note". Not saved.
    eui_vault_note = {"text": None, "kind": None}

    def secret_code_say(text, kind):
        renpy.store.secrets_feedback = text
        eui_vault_note.update(text=text, kind=kind)
        renpy.restart_interaction()

    def secret_code_quiet():
        eui_vault_note.update(text=None, kind=None)

    def secret_code_offered(code):
        """VOIDMODE does nothing yet, so it isn't offered. Codes that reset something are for developers only."""
        data = SECRET_CODE_DATA.get(code)
        return bool(data) and data["type"] != "cheats" and (config.developer or data["type"] != "reset")

    def _unlock_all_music_tracks():
        unlock_music = getattr(renpy.store, "unlock_music_track", None)
        if not callable(unlock_music):
            return 0

        exts = (".mp3", ".ogg", ".opus", ".wav", ".flac", ".m4a")
        files = [f for f in renpy.list_files() if f.startswith("audio/") and os.path.splitext(f)[1].lower() in exts]
        count = 0
        for f in files:
            unlock_music(f)
            count += 1
        return count

    def secret_code_reset(code):
        """The player said yes to a reset code."""
        unlock_reset(code)
        secret_code_say(SECRET_CODE_DATA[code]["done"], "done")

    def secret_code_undo():
        unlock_reset_undo()
        secret_code_say("What was locked is unlocked again.", "done")

    def redeem_secret_code(code_text):
        code = (code_text or "").strip().upper()
        if not code:
            secret_code_say(L("sv_empty"), "note")
            return

        data = SECRET_CODE_DATA.get(code)
        if not secret_code_offered(code):
            secret_code_say(L("sv_wrong"), "wrong")
            return

        redeemed = unlock_set("secret_codes_redeemed")
        repeatable = bool(data.get("repeatable", False))
        if (not repeatable) and code in redeemed:
            secret_code_say(data["title"] + " (already redeemed).", "note")
            return

        unlock_type = data.get("type")
        if unlock_type == "secret_gallery":
            # The pictures, and the card that leads to them. The collectibles themselves can still be found in the story.
            keys = [key for _path, key in unlock_secret_pictures()]
            unlock_write("gallery_unlocked_images", unlock_set("gallery_unlocked_images") | set(keys))
            persistent.secret_unlocked = True
            renpy.save_persistent()
            secret_code_say(L("sv_star_done").format(count=len(keys)), "done")
        elif unlock_type == "all_music":
            _unlock_all_music_tracks()
            secret_code_say(L("sv_music_done"), "done")
        elif unlock_type == "cheats":
            persistent.secret_cheats_unlocked = True
            renpy.save_persistent()
            secret_code_say("{}: Cheats flag enabled.".format(data["title"]), "done")
        elif unlock_type == "reset":
            # Always asked, also when prompts are turned off (unlock_data.rpy).
            renpy.run(Confirm(code, yes=Function(secret_code_reset, code)))
            return
        else:
            secret_code_say("Code accepted.", "done")

        # The screen shows a code by its name from now on. Before Phase C only codes that work once were written down.
        unlock_add("secret_codes_redeemed", code)
        renpy.restart_interaction()


## The page players see is in ui_kit/screens/eui_vault.rpy (Phase C). This is the old one; nothing opens it.
screen secret_codes_legacy():
    tag menu
    $ mm_alt = bool(getattr(persistent, "mm_alt", False))
    default secret_code_input = ""
    $ bg = "gui/news/new_background.png" if renpy.loadable("gui/news/new_background.png") else "gui/news/news_background.png"

    add im.Scale(bg, config.screen_width, config.screen_height)

    fixed:
        xalign 0.5
        yalign 0.52
        xsize 1400
        ysize 760

        add Solid("#6b3aa8") xsize 1400 ysize 760
        add Solid("#2b2440dd") xpos 6 ypos 6 xsize 1388 ysize 748

        text "Secrets Vault":
            style "news_title"
            xpos 50
            ypos 36

        text "Type a special code to unlock hidden content.":
            style "news_body"
            xpos 50
            ypos 95
            xsize 800

        frame:
            background Solid("#1f1a33dd")
            xpos 50
            ypos 170
            xsize 860
            ysize 88
            padding (18, 14)

            fixed:
                xsize 820
                ysize 52
                clipping True

                input:
                    id "secret_code_field"
                    value ScreenVariableInputValue("secret_code_input")
                    length 50
                    default True
                    style "secret_code_input_text"
                    xpos 0
                    ypos 0
                    xsize 820

        hbox:
            xpos 50
            ypos 280
            spacing 16
            use ui_png_button("Submit", [Function(redeem_secret_code, secret_code_input), SetScreenVariable("secret_code_input", "")], zoom=0.55, text_style="ui_btn_text_small", use_alt=mm_alt)
            use ui_png_button("Back", ShowMenu("extra_menu"), zoom=0.55, text_style="ui_btn_text_small", use_alt=mm_alt)
            if persistent.unlock_reset_backup:
                use ui_png_button("Undo last reset", Function(secret_code_undo), zoom=0.55, text_style="ui_btn_text_small", use_alt=mm_alt)

        frame:
            background Solid("#1f1a33cc")
            xpos 50
            ypos 360
            xsize 1300
            ysize 110
            padding (16, 12)
            text secrets_feedback style "news_body" xsize 1260

        # The codes are only listed for the developer: for players they are secret.
        if config.developer:
            frame:
                background Solid("#1f1a33b8")
                xpos 50
                ypos 500
                xsize 1300
                ysize 220
                padding (16, 12)
                vbox:
                    spacing 6
                    text "Known Codes" style "news_title"

                    side "c r":
                        spacing 8
                        xfill True
                        yfill True

                        viewport:
                            id "secret_codes_vp"
                            draggable True
                            mousewheel True
                            scrollbars None
                            xfill True
                            yfill True

                            vbox:
                                spacing 6
                                for code, data in SECRET_CODE_DATA.items():
                                    if secret_code_offered(code):
                                        text "{} - {}".format(code, data["list"]) style "news_body"

                        use ui_vscrollbar_for("secret_codes_vp")


style secret_code_input_text is input:
    font "fonts/cinzel_decorative/CinzelDecorative-Bold.otf"
    size 34
    color "#ffffff"
    selected_color "#ffffff"
    selected_idle_color "#ffffff"
    selected_hover_color "#ffffff"
    hover_color "#ffffff"
    outlines [ (1, "#00000055", 0, 0) ]

