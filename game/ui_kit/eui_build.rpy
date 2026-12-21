## Ellrijord UI kit (UI Pass 2): build rules.
##
## Developer-only kit files (the component showcase and its helpers in game/ui_kit/dev/) are never packaged,
## so players can't reach them in a release build. The code there also checks config.developer, which
## Ren'Py turns off in every distributed build. The asset notes beside the kit art are not shipped either.

init python:
    build.classify("game/ui_kit/dev/**", None)
    build.classify("game/gui/ellrijord/**.md", None)
    build.classify("game/gui/ellrijord/**.json", None)
