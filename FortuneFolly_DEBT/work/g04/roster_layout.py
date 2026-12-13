"""Tata letak grid roster (dipakai Blender & label PIL). 4K, 7 kolom x 6 baris, kepala 160 px."""
S, COLS, PXW, TOP, ROWH = 1.28, 7, 240.0, 170, 330
def cell(i):
    c, r = i % COLS, i // COLS
    x = -8 + (c + 0.5) * 16 / COLS
    ybot = TOP + ROWH * r + 250          # piksel: garis bawah bahu (z karakter 1.30)
    return x, (1080 - ybot) / PXW
def cell_px(i):
    c, r = i % COLS, i // COLS
    return (c * 3840 / COLS, TOP + ROWH * r)
