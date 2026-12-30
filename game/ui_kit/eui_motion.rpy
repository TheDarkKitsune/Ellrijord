## Ellrijord UI kit (UI Pass 2): motion.
##
## Short, calm transitions (120-250 ms) with the kit's ease-out curve. Every transform checks
## eui_reduced_motion() when it starts, so turning transitions or menu animations off makes them instant.

init -26 python:

    def eui_motion(seconds):
        """The duration to use for an animation: 0 when the player has reduced motion."""
        return 0.0 if eui_reduced_motion() else seconds

    # Bug #83: while one page of a menu fades into the next, the engine's Dissolve lets no key through, so Esc and the controller's
    # back button did nothing for half a second. Here the ways back work at once. Everything else still waits: the second click of
    # a double click must not press what lies at that place on the next page.
    class EuiMenuFade(renpy.display.transition.Dissolve):

        def event(self, ev, x, y, st):
            if not self.events and (renpy.map_event(ev, "game_menu") or renpy.map_event(ev, pad_config.get_event("cancel"))):
                return self.new_widget.event(ev, x, y, st)
            return super(EuiMenuFade, self).event(ev, x, y, st)

    eui_menu_fade = renpy.curry(EuiMenuFade)(0.5)

    # Capsules, cards and choices lift 1 px on mouse hover and sink 1 px while pressed (kit CSS).
    eui_lift = Transform(function=_eui_lift_fx)

init -26:

    # Screens and panels: fade in.
    transform eui_fade_in(duration=EUI_MOTION_BASE):
        alpha 0.0
        easein_cubic eui_motion(duration) alpha 1.0

    # Page content: fade in while sliding a short distance.
    transform eui_slide_in(dx=0, dy=16, duration=EUI_MOTION_BASE):
        alpha 0.0 xoffset dx yoffset dy
        easein_cubic eui_motion(duration) alpha 1.0 xoffset 0 yoffset 0

    # Modals and confirmations (kit popIn): fade and settle from 97 %.
    transform eui_pop_in(duration=EUI_MOTION_SLOW):
        transform_anchor True
        on show, replace:
            alpha 0.0 zoom 0.97
            easein_cubic eui_motion(duration) alpha 1.0 zoom 1.0
        on hide:
            easeout_cubic eui_motion(EUI_MOTION_FAST) alpha 0.0

    # Toasts (kit toastIn / toastOut).
    transform eui_toast_motion:
        transform_anchor True
        # "replace": a new toast taking the place of one that is still showing (or still fading out).
        on show, replace:
            alpha 0.0 yoffset -10 zoom 0.97
            easein_cubic eui_motion(0.35) alpha 1.0 yoffset 0 zoom 1.0
        on hide:
            easeout_cubic eui_motion(0.4) alpha 0.0 yoffset -8

    # The Auto-forward and Skipping signs, while they are up. Not used with Reduce motion on.
    transform eui_sign_pulse:
        alpha 1.0
        block:
            easeout 0.7 alpha 0.4
            easein 0.7 alpha 1.0
            repeat

    # Dimmed backdrop behind a modal.
    transform eui_backdrop_fade:
        on show:
            alpha 0.0
            linear eui_motion(EUI_MOTION_SLOW) alpha 1.0
        on hide:
            linear eui_motion(EUI_MOTION_FAST) alpha 0.0
