## Ellrijord UI kit (UI Pass 2, Phase C, C5): the Music room.
##
## After the board "music": the player at the left, the soundtrack at the right. What the old page could do and the board doesn't
## show stays: three categories, shuffle, repeat all or one, the volume, moving within a track, and hints for locked tracks.
## The tracks and the player itself are in game/core/music_room.rpy and game/core/01_music_room_backend.rpy. The five old layouts are there
## too; only a developer build has a button for them.

define EUI_MUSIC_KINDS = [("menu", "mu_kind_menu"), ("story", "mu_kind_story"), ("dlc", "mu_kind_dlc")]
# The hints of MUSIC_TRACK_HINTS, for the language files.
define EUI_MUSIC_HINTS = {"light": "mu_hint_light", "dark": "mu_hint_dark", "twilight": "mu_hint_twilight"}

define eui_music_keys = EuiScrollKeys("music_room3", ["mu_list"])

init -2 python:

    def eui_music_hint(song):
        hint = music_track_hint(song.path)
        for mode, key in EUI_MUSIC_HINTS.items():
            if "(" + mode + " mode)" in hint.lower():
                return L(key)
        return L("mu_hint") if "during story/events" in hint else hint

    def eui_music_first_kind(mr):
        song = mr.get_current_song()
        return music_track_category(song) if song else "menu"

    def eui_music_on(mr):
        """A track is playing now, not stopped and not paused."""
        return bool(renpy.music.is_playing(channel=mr.channel)) and not renpy.music.get_pause(channel=mr.channel)

    class EuiMusicWatch(Action):
        """Does nothing when pressed. While its button is shown, it lets the music room notice that the next track began."""

        def __init__(self, mr):
            self.mr = mr

        def __eq__(self, other):
            return type(self) is type(other) and self.mr is other.mr

        def __call__(self):
            return None

        def periodic(self, st):
            self.mr.periodic(st)
            return .1

    def eui_disc(art, size):
        """A track's picture as a disc."""
        inner = int(size * 1.12)
        return AlphaMask(Fixed(Solid("#22202c"), Transform(art, xysize=(inner, inner), fit="cover", align=(0.5, 0.5)), xysize=(size, size)),
                         Transform(eui_image("derived/mask_circle"), xysize=(size, size)))

screen music_room3(mr):
    tag menu
    modal True

    # The name is given: the tracks set it when they begin.
    default current_track = mr.get_current_song()
    default mu_kind = eui_music_first_kind(mr)
    default mu_adj = ui.adjustment()
    $ mu_back = eui_extras_back()
    $ mu_large = eui_settings_large()
    $ mu_on = eui_music_on(mr)
    $ mu_songs = music_room_filtered_tracklist(mr, mu_kind)
    $ mu_any = any(not s.locked for s in mr.get_tracklist(all_tracks=True))
    $ mu_disc = 130 if mu_large else 264
    $ mu_name = current_track.name if current_track else L("mu_nothing")
    $ mu_repeat = L("mu_repeat_off") if not mr.loop else L("mu_repeat_one") if mr.single_track else L("mu_repeat_all")
    $ mu_shuffle = L("mu_shuffle_on") if mr.old_shuffle else L("mu_shuffle_off")

    use eui_page(L("ex_music"), "music", mu_back[0], mu_back[1], back_id="mu_back")

    frame:
        style "eui_frame"
        pos (65, 155)
        xysize (730, 860)
        padding (26, 26, 26, 22)
        side "t b":
            vbox:
                spacing 12
                fixed:
                    xysize (678, 174 if mu_large else 340)
                    add eui_frame("round12", tint=EUI_PLUM_2) xysize (678, 174 if mu_large else 340)
                    add eui_circle(mu_disc + 26, EUI_GOLD, ring=False) align (0.5, 0.5)
                    add eui_circle(mu_disc + 20, EUI_PLUM_2, ring=False) align (0.5, 0.5)
                    add eui_disc(current_track.art if current_track else mr.default_art, mu_disc) align (0.5, 0.5)
                    if not mu_large:
                        add eui_icon("star", 40) pos (90, 60)
                        add eui_icon("moon", 40) pos (548, 60)
                text eui_plain(mu_name) style "eui_title_text" size eui_fit_size(eui_plain(mu_name), "eui_title_text", eui_title_size(40), 640) xalign 0.5
                text (eui_plain(music_track_artist(current_track.path, current_track.artist)) if current_track else L("mu_nothing_body")) style "eui_muted_text" xalign 0.5 text_align 0.5
            vbox:
                spacing 14
                vbox:
                    spacing 0
                    # Let go to jump to that place in the track.
                    music_bar:
                        room mr
                        style "eui_slider"
                        xsize 678
                        id "mu_seek"
                        alt L("mu_seek")
                    side "l r":
                        xsize 678
                        xfill True
                        add mr.get_pos(style="eui_caption_text")
                        add mr.get_duration(style="eui_caption_text")
                hbox:
                    xalign 0.5
                    spacing 14
                    use eui_button(L("save_prev"), mr.Previous(), size="menu", xsize=205, sensitive=mu_any, button_id="mu_prev")
                    use eui_button(L("mu_pause") if mu_on else L("mu_play"), mr.PlayAction() + [EuiMusicWatch(mr)], kind="primary", size="menu", xsize=240, selected=False, sensitive=(mu_any or mu_on), default_focus=True, button_id="mu_play")
                    use eui_button(L("save_next"), mr.Next(), size="menu", xsize=205, sensitive=mu_any, button_id="mu_next")
                hbox:
                    xalign 0.5
                    spacing 14
                    use eui_button(mu_shuffle, mr.ToggleShuffle(), size="sm", xsize=332, button_id="mu_shuffle")
                    use eui_button(mu_repeat, mr.CycleLoop(), size="sm", xsize=332, button_id="mu_repeat")
                use eui_slider_row(L("mu_volume"), MixerValue(mr.channel), eui_percent(preferences.get_mixer("music")), xsize=678, bar_id="mu_volume")

    frame:
        style "eui_frame"
        pos (818, 155)
        xysize (1035, 860)
        padding (20, 24, 12, 18)
        side "t c b":
            spacing 12
            vbox:
                xpos 8
                spacing 12
                side "c r":
                    xsize 975
                    xfill True
                    text L("mu_soundtrack") style "eui_heading_text" size eui_title_size(40)
                    text L("mu_count").format(count=sum(1 for s in mu_songs if not s.locked), total=len(mu_songs)) style "eui_accent_text" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_LABEL)
                use eui_filters([(L(key), [SetScreenVariable("mu_kind", kind), Function(mu_adj.change, 0)], mu_kind == kind) for kind, key in EUI_MUSIC_KINDS], 975, "mu_kind")
            use eui_list("mu_list", mu_adj):
                vbox:
                    spacing 4
                    if not mu_songs:
                        text L("mu_none") style "eui_muted_text"
                    for _song in mu_songs:
                        $ _now = current_track is not None and _song.path == current_track.path
                        $ _title = L("mu_locked") if _song.locked else _song.name
                        $ _line = eui_music_hint(_song) if _song.locked else music_track_artist(_song.path, _song.artist)
                        button:
                            style "eui_row_button"
                            xsize 975
                            yminimum 90
                            padding (20, 8)
                            # A locked track can be chosen, so that its hint is read aloud, but there is nothing to play.
                            action (NullAction() if _song.locked else mr.Play(_song.path))
                            selected _now
                            alt eui_spoken(eui_plain(_title), eui_plain(_line), L("mu_now") if _now else None)
                            side "l c r":
                                spacing 18
                                xfill True
                                yalign 0.5
                                fixed:
                                    xysize (56, 56)
                                    yalign 0.5
                                    if _song.locked:
                                        use eui_badge("lock", 56, EUI_PAPER_2)
                                    else:
                                        use eui_badge("music", 56, EUI_PINK_2 if _now else EUI_LAVENDER_2)
                                vbox:
                                    yalign 0.5
                                    yoffset eui_label_nudge(EUI_SIZE_CAPTION)
                                    spacing 0 - eui_line_extra(EUI_SIZE_BODY)
                                    text eui_plain(_title) style "eui_row_button_text":
                                        if _song.locked:
                                            color eui_color(EUI_TEXT_MUTED)
                                    text eui_plain(_line) style "eui_muted_text" size EUI_SIZE_CAPTION
                                if _now:
                                    fixed:
                                        fit_first True
                                        yalign 0.5
                                        use eui_tag(L("mu_now") if mu_on else L("mu_paused"), EUI_PINK_2, EUI_COCOA)
                                else:
                                    null width 1
            if config.developer:
                # Never in a game players get.
                use eui_button("Developer: the five old layouts", ShowMenu("music_room3_legacy", mr=mr), size="sm", button_id="mu_dev")
            else:
                null
    add eui_music_keys
