# Karakter Tes — pipeline animasi 2D Blender Grease Pencil

Karakter original (rambut perak, mantel hitam, syal merah), digambar dan dianimasikan lewat skrip di Blender 5.3 Grease Pencil.
Produksi dikunci bertahap L00–L11; status ada di `LOCKS.md`. Cara menjalankan di laptop: `JALANKAN_DI_LAPTOP.md`.

- `L00_visual_identity/` — palet, tebal garis, shading (dikunci)
- `L01_character_design/` — `char_geo.py`: geometri karakter + lembar desain (dikunci)
- `L02_rig/` — rig cutout pertama + tes pukulan (dikunci)
- `L03_motion/` — `rig_anim.py` (mesin animasi + IK kaki + pegas sekunder), `clips/` (land, dash, punch), frame PNG alpha, sprite sheet + JSON
- `tools/` — pustaka Grease Pencil, sprite sheet, label
