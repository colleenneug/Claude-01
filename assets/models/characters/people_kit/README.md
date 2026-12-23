# People kit

Mix one face, one hairstyle and one outfit to make a person. All parts share the same head shape and the same skeleton, 1.80 m tall.

- `faces/face_01` to `face_08`: head and neck, eyes, brows (02 and 04 also have a beard, as a mesh of its own)
- `hair/hair_01_buzz` to `hair_15_shaggy`: any hairstyle fits any face
- `outfits/drifter`, `scrapper`, `nomad`: clothes, gloves and boots, no head

How to use them in a game: load the three files, then play the same animation on all three, or bind the meshes to one skeleton (the bone names are the same).
Hide the hair while a helmet is on.

Made by `tools/blender/kit_faces.py`, `kit_hair.py`, `kit_drifter.py`, `kit_scrapper.py` and `kit_nomad.py`.
