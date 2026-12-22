# gallery_extra.rpy
# Add extra gallery image paths here (relative to game/).
# Example:
# define GALLERY_EXTRA_IMAGES = [
#     "gui/gallery/extra/bonus_01.png",
#     "gui/gallery/extra/bonus_02.png",
# ]

# The list belongs to the game, not to the player, so it is `define`d: saves don't keep a copy, and a save from an older
# version can't bring an old list back (bug #8). What a player has unlocked is in persistent.gallery_unlocked_images.
# The old name, gallery_extra_images, may still be inside older saves. Nothing reads it.
define GALLERY_EXTRA_IMAGES = []

