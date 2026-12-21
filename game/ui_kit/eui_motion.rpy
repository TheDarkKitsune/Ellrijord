## Ellrijord UI kit (UI Pass 2): motion.
##
## Short, calm transitions (120-250 ms) with the kit's ease-out curve. Every transform checks
## eui_reduced_motion() when it starts, so turning transitions or menu animations off makes them instant.

init -26 python:

    def eui_motion(seconds):
        """The duration to use for an animation: 0 when the player has reduced motion."""
        return 0.0 if eui_reduced_motion() else seconds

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

    # Dimmed backdrop behind a modal.
    transform eui_backdrop_fade:
        on show:
            alpha 0.0
            linear eui_motion(EUI_MOTION_SLOW) alpha 1.0
        on hide:
            linear eui_motion(EUI_MOTION_FAST) alpha 0.0
