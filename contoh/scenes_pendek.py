# Contoh epNNN/scenes.py untuk skrip/render.py (video pendek vertikal).
# File ini di-exec di dalam render.py, jadi semua pembantu render.py tersedia: text, label, rrect, circ, lin, sorot,
# tex (rumus), ikon, F(...), BOLD/XB/SEMI/MED/MONO, warna (FG, MUTED, TEAL, AMBER, CORAL, BLUE, PANEL), waktu
# (ts, te, wt, segs, prog, pop, ease), zona aman (TOP, BOT, LEFT, RIGHT, CX).
# Wajib: header(d, t) dan satu fungsi scene_<ID> untuk tiap segmen di naskah.SEGMEN.
# Opsional: gerak_tambah.py terpisah dengan extra(d, t) untuk lapis_gerak.py / lapis_jadi.py.

JUDUL = "Pencarian biner"
SERI = "algoritma"          # ikon kecil di kanan header: peluang, aljabar, bahasa, algoritma


def header(d, t):
    text(d, (LEFT + 10, 297), JUDUL, F(XB, 46), FG, anchor="lm")
    ikon(d, t, SERI)


def scene_S1(d, t):
    a0 = prog(t, ts("S1", 0))
    text(d, (CX, 520), "1 \u2026 1000", F(XB, 120), AMBER, alpha=a0)
    a1 = prog(t, ts("S1", 1))
    label(d, CX, 700, "maks 10 tebakan", TEAL, 44, alpha=a1)
    a2 = prog(t, ts("S1", 2))
    text(d, (CX, 860), "Cukup?", F(BOLD, 72), FG, alpha=a2)


def _kotak_angka(d, t, n0, n1, y, col, a):
    rrect(d, (LEFT + 40, y - 60, RIGHT - 40, y + 60), 24, fill=PANEL, outline=col, width=3, alpha=a)
    text(d, (CX, y), f"{n0} \u2013 {n1}", F(XB, 64), col, alpha=a)


def scene_S2(d, t):
    _kotak_angka(d, t, 1, 1000, 560, MUTED, prog(t, ts("S2", 0)))
    text(d, (CX, 760), "tebak urut: s.d. 1000 kali", F(SEMI, 44), CORAL, alpha=prog(t, ts("S2", 0) + 0.6))


def scene_S3(d, t):
    _kotak_angka(d, t, 1, 1000, 480, MUTED, prog(t, ts("S3", 0)))
    _kotak_angka(d, t, 501, 1000, 660, TEAL, prog(t, ts("S3", 3)))
    _kotak_angka(d, t, 501, 749, 840, AMBER, prog(t, ts("S3", 5)))


def scene_S4(d, t):
    for k, n in enumerate([1000, 500, 250, 125, 63, 32, 16, 8, 4, 2, 1]):
        x = LEFT + 40 + k * 76
        h = 600 * n / 1000
        a = prog(t, ts("S4", 1) + 0.25 * k)
        rrect(d, (x, 1100 - h, x + 56, 1100), 10, fill=TEAL if k < 10 else AMBER, alpha=a)
    tex(d, (CX, 1200), r"$2^{10} = 1024 > 1000$", 54, FG, alpha=prog(t, ts("S4", 4)))


def scene_S5(d, t):
    for k, (n, q) in enumerate([("1.000", "10"), ("1.000.000", "20"), ("1.000.000.000", "30")]):
        a = prog(t, ts("S5", 1) + 0.8 * k)
        text(d, (LEFT + 60, 520 + k * 150), n, F(XB, 56), FG, anchor="lm", alpha=a)
        label(d, RIGHT - 140, 520 + k * 150, q + "x", AMBER, 46, alpha=a)


def scene_S6(d, t):
    kode = ["function cari(x)", "  lo, hi = 1, 1000", "  for k in 1:10", "    m = (lo + hi) \u00f7 2",
            "    m == x && return k", "    m < x ? (lo = m + 1)", "          : (hi = m - 1)", "  end", "end"]
    rrect(d, (LEFT + 10, 420, RIGHT - 10, 420 + 60 * len(kode) + 60), 24, fill=PANEL, alpha=prog(t, ts("S6", 0)))
    for k, s in enumerate(kode):
        text(d, (LEFT + 40, 480 + 60 * k), s, F(MONO, 34), FG, anchor="lm", alpha=prog(t, ts("S6", 0) + 0.15 * k))


def scene_S7(d, t):
    text(d, (CX, 600), "1 \u2026 100", F(XB, 120), AMBER, alpha=prog(t, ts("S7", 1)))
    text(d, (CX, 780), "berapa tebakan?", F(BOLD, 60), FG, alpha=prog(t, ts("S7", 1) + 0.4))
    label(d, CX, 960, "jawab di komentar", TEAL, 46, alpha=prog(t, ts("S7", 2)))
