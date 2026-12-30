init python:
    def pm_notify(message, sound_type="default", item=None):
        sound_map = {
            "default": "gui/custom_notification/notification.mp3",
            "error": "gui/custom_notification/error.mp3",
            "success": "gui/custom_notification/success.mp3",
            "remove": "gui/custom_notification/remove.mp3",
        }

        sound_path = sound_map.get(sound_type, sound_map["default"])
        if renpy.loadable(sound_path):
            renpy.sound.play(sound_path)

        # Phase C: item = (language key of what happened, name, how many) is shown as a card of its own; the message
        # still says it all, for self-voicing and for anything else that reads it.
        # UI Pass 2 B1: the kit toast shows the same kind as the sound (error -> warning, success -> tick).
        if "eui_set_notify_kind" in globals():
            eui_set_notify_kind(sound_type, item)
        renpy.notify(message)

