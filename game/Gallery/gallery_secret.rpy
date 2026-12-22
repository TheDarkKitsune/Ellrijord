# gallery_secret.rpy
# Add secret gallery image paths here (relative to game/).
# Example:
# define GALLERY_SECRET_IMAGES = [
#     "gui/gallery/secret/secret_01.png",
#     "gui/gallery/secret/secret_02.png",
# ]

# The list belongs to the game, not to the player, so it is `define`d: saves don't keep a copy, and a save from an older
# version can't bring an old list back (bug #8). What a player has unlocked is in persistent.gallery_unlocked_images.
# The old name, gallery_secret_images, may still be inside older saves. Nothing reads it.
define GALLERY_SECRET_IMAGES = [
    {
        "name": "Picture Frame 1",
        "path": "secrets/Picture Frames/picture1.png",
        "unlock_key": "secrets/Picture Frames/picture1.png",
    },
    {
        "name": "Kittycat Plush",
        "path": "secrets/plushies/kittycat_plush.png",
        "unlock_key": "secrets/plushies/kittycat_plush.png",
    },
]

