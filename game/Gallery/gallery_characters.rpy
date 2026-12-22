# gallery_characters.rpy
# Add character gallery image paths here (relative to game/).
# Example:
# define GALLERY_CHARACTER_IMAGES = [
#     "gui/gallery/characters/Anya.png",
#     "gui/gallery/characters/Theo.png",
# ]

# The list belongs to the game, not to the player, so it is `define`d: saves don't keep a copy, and a save from an older
# version can't bring an old list back (bug #8). What a player has unlocked is in persistent.gallery_unlocked_images.
# The old name, gallery_character_images, may still be inside older saves. Nothing reads it.
define GALLERY_CHARACTER_IMAGES = []

# Optional: set a custom thumbnail for the left Character List cards.
# Key must match the detected character name (folder name, or filename prefix).
# Example:
# define GALLERY_CHARACTER_THUMBS = {
#     "Aurora": "gui/gallery/characters/Aurora/thumb.png",
#     "Theo": "gui/gallery/characters/Theo/card.png",
# }
define GALLERY_CHARACTER_THUMBS = {}
