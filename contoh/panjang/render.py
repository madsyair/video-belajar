# Contoh perender video panjang mendatar (1920x1080, 30 fps), Pillow + ffmpeg: PJ=folder python3 contoh/panjang/render.py
# Salin ke PJ/sumber/ bersama naskah.py, lalu ubah adegan (SCENES) untuk video Anda. Butuh PJ/timeline.json (skrip/panjang/timeline.py).
# Keluaran PJ/render/video-bisu.mp4; "frames t1 t2 ..." membuat cuplikan PNG untuk lembar periksa.
import json, sys, os, re, math, subprocess
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
for _p in (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skrip"), os.environ.get("VB_SKRIP", "")):
    if _p: sys.path.insert(0, _p)
import konfig as KF
PJ = KF.folder_panjang(); sys.path.insert(0, PJ)
from naskah import KODE

W, H, FPS = 1920, 1080, 30
LOGO_P = KF.LOGO if KF.LOGO and os.path.exists(KF.LOGO) else None
LOGO_BG = Image.open(LOGO_P).convert("RGB").getpixel((3, 3)) if LOGO_P else (18, 20, 27)
TL = json.load(open(os.path.join(PJ, "timeline.json")))
OUT = os.path.join(PJ, "render"); os.makedirs(OUT, exist_ok=True)
BG = LOGO_BG; PANEL = (27, 33, 44); PANEL2 = (36, 44, 58)
TEAL = (68, 200, 180); YEL = (255, 184, 77); CORAL = (255, 107, 94); WHITE = (238, 241, 245); GREY = (140, 150, 165)
FD = "/usr/share/fonts/opentype/inter/"
def F(name, size):
    return ImageFont.truetype(name, size)
FT = lambda s: F(FD + "Inter-Bold.otf", s)
FS = lambda s: F(FD + "Inter-SemiBold.otf", s)
FM = lambda s: F(FD + "Inter-Medium.otf", s)
FR = lambda s: F(FD + "Inter-Regular.otf", s)
FI = lambda s: F(FD + "Inter-MediumItalic.otf", s)
FMONO = lambda s: F("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", s)
FMONOB = lambda s: F("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", s)
FSERIFI = lambda s: F("/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf", s)
LOGO = Image.open(LOGO_P).convert("RGB") if LOGO_P else Image.new("RGB", (64, 64), (64, 200, 180))
ITAL = {"dixit", "algorizmi", "algorismus", "arithmos", "algorithm", "al-jabr", "list"}

def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def mix(c, a, bg=BG): return tuple(int(bg[i] + (c[i] - bg[i]) * a) for i in range(3))

def seg_at(t):
    cur = TL["seg"][0]
    for s in TL["seg"]:
        if t >= s["start"] - 0.02: cur = s
    return cur

def sub_index(seg, t):
    k = -1
    for i, s in enumerate(seg["subs"]):
        if t >= s["t0"] - 0.05: k = i
    return k

def when(seg, needle, default=None):
    for s in seg["subs"]:
        if needle.lower() in s["text"].lower(): return s["t0"]
    return default if default is not None else seg["start"]

def ctext(d, xy, txt, font, fill, anchor="mm"):
    d.text(xy, txt, font=font, fill=fill, anchor=anchor)

def rbox(d, box, fill, r=22, outline=None, width=0):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)

# ---------- latar dan kepala ----------
def base():
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    for x in range(0, W, 60): d.line([(x, 0), (x, H)], fill=(21, 26, 34))
    for y in range(0, H, 60): d.line([(0, y), (W, y)], fill=(21, 26, 34))
    lg = LOGO.resize((64, 64)); im.paste(lg, (48, 30))
    d.text((128, 40), KF.NAMA, font=FT(34), fill=WHITE)
    d.text((128 + FT(34).getlength(KF.NAMA) + 24, 47), KF.LABEL_PANJANG, font=FM(26), fill=TEAL)
    d.text((W - 48, 47), "Al-Khawarizmi dan kata \u201calgoritma\u201d", font=FM(24), fill=GREY, anchor="ra")
    return im
BASE = base()

# ---------- takarir ----------
def wrap(words, font, maxw):
    lines, cur = [], []
    for w in words:
        test = " ".join(cur + [w])
        if cur and font.getlength(test) > maxw: lines.append(cur); cur = [w]
        else: cur.append(w)
    if cur: lines.append(cur)
    return lines

def subtitle(im, d, t):
    seg = seg_at(t); k = sub_index(seg, t)
    if k < 0 or t > seg["start"] + seg["dur"] + 0.25: return
    s = seg["subs"][k]
    if t > s["t1"] + 0.6 and (k + 1 >= len(seg["subs"])): return
    words = s["text"].split(); f = FM(42); fi = FI(42)
    lines = wrap(words, f, 1640)
    if len(lines) > 2:  # pecah jadi dua bagian bergiliran
        half = (len(lines) + 1) // 2
        prog = (t - s["t0"]) / max(0.1, s["t1"] - s["t0"])
        lines = lines[:half] if prog < half / len(lines) else lines[half:]
    prog = (t - s["t0"]) / max(0.1, s["t1"] - s["t0"]); hi = int(prog * len(words))
    flat = [w for l in s["text"].split() for w in [l]]
    nlines = len(lines); y0 = 1000 - (nlines - 1) * 30
    bw = max(sum(f.getlength(w + " ") for w in l) for l in lines) + 60
    rbox(d, (W / 2 - bw / 2, y0 - 38, W / 2 + bw / 2, y0 + (nlines - 1) * 60 + 38), (10, 12, 16), r=18)
    gi = 0
    # posisi indeks global kata pertama tiap baris
    allw = s["text"].split()
    start_idx = 0
    first = lines[0][0] if lines else ""
    for i in range(len(allw)):
        if allw[i:i + len(lines[0])] == lines[0]: start_idx = i; break
    gi = start_idx
    for li, l in enumerate(lines):
        tw = sum(f.getlength(w + " ") for w in l) - f.getlength(" ")
        x = W / 2 - tw / 2; y = y0 + li * 60
        for w in l:
            core = re.sub(r"[^\w\-]", "", w).lower()
            font = fi if core in ITAL else f
            col = YEL if gi == hi else WHITE
            d.text((x, y), w, font=font, fill=col, anchor="lm")
            x += font.getlength(w + " "); gi += 1

# ---------- adegan ----------
def appear(t, t0, dur=0.4): return ease((t - t0) / dur)

def sc_kait(im, d, t, seg):
    a = appear(t, seg["start"])
    # kotak pencarian
    rbox(d, (460, 250, 1460, 360), mix(PANEL2, a), r=55)
    q = "algoritma"; n = min(len(q), int((t - seg["start"]) / 0.09))
    d.ellipse((508, 283, 540, 315), outline=mix(GREY, a), width=5); d.line([(536, 311), (552, 328)], fill=mix(GREY, a), width=6)
    d.text((590, 305), q[:n] + ("|" if int(t * 2) % 2 == 0 else ""), font=FS(58), fill=mix(WHITE, a), anchor="lm")
    b = appear(t, when(seg, "ternyata"))
    ctext(d, (960, 500), "= nama seseorang?", FT(92), mix(YEL, b))
    c = appear(t, when(seg, "semuanya"))
    for i, lab in enumerate(["algoritma media sosial", "algoritma belanja daring"]):
        rbox(d, (360 + i * 640, 620, 920 + i * 640, 700), mix(PANEL, c), r=40)
        ctext(d, (640 + i * 640, 660), lab, FM(34), mix(GREY, c))
    e = appear(t, when(seg, "semuanya") + 2.5)
    ctext(d, (960, 800), "\u00b1 1.200 tahun lalu  \u00b7  Bagdad", FS(48), mix(TEAL, e))

def sc_judul(im, d, t, seg):
    a = appear(t, seg["start"])
    ctext(d, (960, 300), "Al-Khawarizmi", FT(110), mix(WHITE, a))
    ctext(d, (960, 420), "dari nama seorang ilmuwan lahir kata \u201calgoritma\u201d", FM(52), mix(YEL, a))
    b = appear(t, when(seg, "Di video panjang"))
    for i, (lab, col) in enumerate([("1  Cerita", TEAL), ("2  Bedah dengan kode", CORAL)]):
        rbox(d, (470 + i * 520, 580, 930 + i * 520, 680), mix(PANEL, b), r=30, outline=mix(col, b), width=3)
        ctext(d, (700 + i * 520, 630), lab, FS(40), mix(col, b))

def card(d, box, tag, title, lines, a, col):
    rbox(d, box, mix(PANEL, a), r=28, outline=mix(col, a), width=3)
    x0, y0 = box[0] + 40, box[1] + 36
    rbox(d, (x0, y0, x0 + 150, y0 + 52), mix(col, a), r=26)
    ctext(d, (x0 + 75, y0 + 26), tag, FT(30), BG)
    d.text((x0 + 180, y0 + 26), title, font=FT(44), fill=mix(WHITE, a), anchor="lm")
    for i, l in enumerate(lines):
        d.text((x0, y0 + 110 + i * 62), l, font=FM(38), fill=mix(GREY if i else WHITE, a))

def sc_kilas(im, d, t, seg):
    a = appear(t, seg["start"])
    card(d, (60, 160, 640, 760), "ep002", "Resep", ["langkah yang:", "\u2022 jelas", "\u2022 berurutan", "\u2022 pasti selesai"], a, TEAL)
    b = appear(t, when(seg, "Di ep003"))
    card(d, (670, 160, 1250, 760), "ep003", "List & indeks", [], b, CORAL)
    if b > 0:
        for i in range(3):
            x = 730 + i * 160
            rbox(d, (x, 330, x + 130, 450), mix(PANEL2, b), r=14)
            ctext(d, (x + 65, 390), "\u25a1", FS(40), mix(WHITE, b)); ctext(d, (x + 65, 490), str(i), FT(44), mix(YEL, b))
        d.text((710, 560), "list = deretan kotak", font=FM(34), fill=mix(WHITE, b))
        d.text((710, 615), "indeks = nomor kotak", font=FM(34), fill=mix(GREY, b))
    c = appear(t, when(seg, "Di ep004"))
    card(d, (1280, 160, 1860, 760), "ep004", "Dua bumbu", [], c, YEL)
    c1 = appear(t, when(seg, "perulangan")); c2 = appear(t, when(seg, "percabangan"))
    if c1 > 0: d.text((1320, 330), "perulangan:", font=FS(40), fill=mix(TEAL, c1)); d.text((1320, 385), "ulang langkah", font=FM(36), fill=mix(WHITE, c1))
    if c2 > 0: d.text((1320, 480), "percabangan:", font=FS(40), fill=mix(CORAL, c2)); d.text((1320, 535), "pilih langkah", font=FM(36), fill=mix(WHITE, c2))

def sc_baghdad(im, d, t, seg):
    a = appear(t, seg["start"])
    ctext(d, (960, 210), "Abad ke-9  \u00b7  Bagdad", FT(76), mix(WHITE, a))
    b = appear(t, when(seg, "Baitul Hikmah"))
    rbox(d, (560, 300, 1360, 420), mix(PANEL, b), r=30, outline=mix(TEAL, b), width=3)
    ctext(d, (960, 340), "Baitul Hikmah", FT(50), mix(TEAL, b)); ctext(d, (960, 392), "Rumah Kebijaksanaan", FM(34), mix(GREY, b))
    c0 = when(seg, "karya-karya")
    for i, (lab, col) in enumerate([("Yunani", YEL), ("Persia", CORAL), ("India", TEAL)]):
        c = appear(t, c0 + 0.6 * i)
        x = 420 + i * 540
        rbox(d, (x - 190, 500, x + 190, 600), mix(PANEL2, c), r=24)
        ctext(d, (x, 550), lab, FS(44), mix(col, c))
        d.line([(x, 610), (960, 700)], fill=mix(GREY, c), width=4)
    e = appear(t, c0 + 2.4)
    rbox(d, (620, 700, 1300, 800), mix(PANEL2, e), r=24, outline=mix(WHITE, e), width=2)
    ctext(d, (960, 750), "diterjemahkan ke bahasa Arab", FS(40), mix(WHITE, e))

def sc_tokoh(im, d, t, seg):
    a = appear(t, seg["start"])
    rbox(d, (260, 190, 1660, 560), mix(PANEL, a), r=34, outline=mix(YEL, a), width=3)
    ctext(d, (960, 290), "Muhammad bin Musa", FM(52), mix(GREY, a))
    ctext(d, (960, 380), "al-Khawarizmi", FT(110), mix(YEL, a))
    b = appear(t, when(seg, "Ia hidup"))
    ctext(d, (960, 490), "hidup kira-kira tahun 780\u2013850", FS(44), mix(WHITE, b))
    c = appear(t, when(seg, "Nama al-Khawarizmi"))
    rbox(d, (360, 630, 1560, 800), mix(PANEL2, c), r=28)
    ctext(d, (960, 685), "al-Khawarizmi  \u2192  \u201cdari Khwarazm\u201d", FS(46), mix(TEAL, c))
    ctext(d, (960, 752), "wilayah di Asia Tengah, mungkin daerah asalnya", FM(38), mix(GREY, c))
    e = appear(t, when(seg, "Wilayah itu"))
    ctext(d, (960, 840), "kini masuk Uzbekistan dan Turkmenistan  \u00b7  bekerja di Baitul Hikmah", FS(36), mix(TEAL, e))

def sc_angka(im, d, t, seg):
    a = appear(t, seg["start"])
    ctext(d, (960, 190), "Sepuluh lambang angka India", FS(50), mix(WHITE, a))
    for i in range(10):
        c = appear(t, seg["start"] + 2.0 + 0.12 * i)
        x = 330 + i * 140
        rbox(d, (x - 55, 250, x + 55, 370), mix(PANEL2, c), r=18)
        ctext(d, (x, 310), str(i), FT(70), mix(YEL if i == 0 else WHITE, c))
    b = appear(t, when(seg, "Angka 4"))
    labs = [("ratusan", "400"), ("puluhan", "70"), ("satuan", "8")]
    for i, dg in enumerate("478"):
        x = 760 + i * 200
        rbox(d, (x - 80, 450, x + 80, 610), mix(PANEL, b), r=20, outline=mix(CORAL if i == 0 else PANEL2, b), width=4)
        ctext(d, (x, 530), dg, FT(110), mix(CORAL if i == 0 else WHITE, b))
        ctext(d, (x, 650), labs[i][0], FM(30), mix(GREY, b))
        ctext(d, (x, 700), labs[i][1], FS(40), mix(TEAL, b))
    e = appear(t, when(seg, "Angka yang kita pakai"))
    g = appear(t, when(seg, "Di Eropa"))
    if g <= 0: ctext(d, (960, 800), "nilainya bergantung pada tempatnya", FS(44), mix(YEL, e))
    else: ctext(d, (960, 800), "di Eropa disebut \u201cangka Arab\u201d, asalnya India", FS(44), mix(YEL, g))
    h = appear(t, when(seg, "Jadi 478"))
    if h > 0: ctext(d, (960, 395), "478 = 4 ratusan + 7 puluhan + 8 satuan", FS(40), mix(TEAL, h))

def sc_naskah(im, d, t, seg):
    a = appear(t, seg["start"])
    rbox(d, (220, 200, 900, 560), mix(PANEL, a), r=26)
    ctext(d, (560, 300), "versi asli", FM(40), mix(GREY, a)); ctext(d, (560, 370), "berbahasa Arab", FS(48), mix(WHITE, a))
    b = appear(t, seg["start"] + 2.6)
    if b > 0:
        d.line([(260, 470), (860, 290)], fill=mix(CORAL, b), width=10)
        ctext(d, (560, 490), "hilang", FT(52), mix(CORAL, b))
    c = appear(t, when(seg, "Yang sampai"))
    # perkamen
    rbox(d, (1000, 180, 1720, 640), mix((236, 224, 196), c), r=18)
    ctext(d, (1360, 250), "terjemahan Latin \u00b1 abad ke-12", FS(38), mix((90, 70, 40), c, (236, 224, 196)) if c >= 1 else mix((90, 70, 40), c))
    e = appear(t, when(seg, "Dixit"))
    ctext(d, (1360, 420), "Dixit Algorizmi", FSERIFI(96), mix((60, 40, 20), e, (236, 224, 196)) if c >= 1 else mix((60, 40, 20), e))
    g = appear(t, when(seg, "Artinya"))
    ctext(d, (1360, 750), "= \u201cAlgorizmi berkata\u201d", FS(54), mix(YEL, g))
    h = appear(t, when(seg, "Algorizmi adalah"))
    ctext(d, (1360, 840), "Algorizmi = al-Khawarizmi menurut lidah Latin", FM(38), mix(TEAL, h))

def sc_etimologi(im, d, t, seg):
    chain = [("al-Khawarizmi", WHITE, None), ("Algorizmi", WHITE, None), ("algorismus", TEAL, "algorismus"),
             ("algorithm", YEL, "Sekitar abad"), ("algoritma", CORAL, "Bahasa Indonesia")]
    xs = [240, 600, 960, 1320, 1680]
    for i, (lab, col, key) in enumerate(chain):
        t0 = seg["start"] + 0.3 * i if key is None else when(seg, key)
        c = appear(t, t0)
        rbox(d, (xs[i] - 165, 260, xs[i] + 165, 370), mix(PANEL, c), r=26, outline=mix(col, c), width=3)
        font = FI(42) if lab in ("algorismus", "algorithm", "Algorizmi") else FS(42)
        ctext(d, (xs[i], 315), lab, font, mix(col, c))
        if i: d.line([(xs[i - 1] + 170, 315), (xs[i] - 170, 315)], fill=mix(GREY, c), width=4)
    tags = ["nama orang", "Latin, abad ke-12", "cara berhitung", "abad ke-17", "bahasa kita"]
    keys = [None, None, "algorismus", "Sekitar abad", "Bahasa Indonesia"]
    for i, tg in enumerate(tags):
        c = appear(t, (seg["start"] + 0.3 * i + 0.5) if keys[i] is None else when(seg, keys[i]) + 0.3)
        ctext(d, (xs[i], 415), tg, FM(32), mix(GREY, c))
    e = appear(t, when(seg, "Perubahan ini"))
    rbox(d, (1010, 480, 1630, 600), mix(PANEL2, e), r=26)
    ctext(d, (1320, 520), "pengaruh arithmos (Yunani)", FI(38), mix(YEL, e)); ctext(d, (1320, 570), "\u201cbilangan\u201d, bukan asal kata", FM(30), mix(GREY, e))
    if e > 0: d.line([(1320, 476), (1320, 440)], fill=mix(YEL, e), width=4)
    f = appear(t, when(seg, "Lama-lama"))
    rbox(d, (160, 480, 900, 640), mix(PANEL2, f), r=26)
    ctext(d, (530, 525), "arti meluas:", FS(36), mix(TEAL, f)); ctext(d, (530, 585), "langkah apa saja yang jelas", FM(34), mix(WHITE, f))
    g = appear(t, when(seg, "Jadi, tiap kali"))
    ctext(d, (960, 760), "tiap kali bilang algoritma = menggemakan nama seorang ilmuwan", FS(40), mix(WHITE, g))

def sc_aljabar(im, d, t, seg):
    items = [("al-jabr", YEL, seg["start"]), ("aljabar", TEAL, when(seg, "Dari kata itu")), ("aljabar linear  (ep009)", CORAL, when(seg, "Dari kata itu") + 2.0)]
    for i, (lab, col, t0) in enumerate(items):
        c = appear(t, t0); y = 260 + i * 190
        rbox(d, (560, y, 1360, y + 130), mix(PANEL, c), r=30, outline=mix(col, c), width=3)
        ctext(d, (960, y + 65), lab, FI(64) if i == 0 else FT(60), mix(col, c))
        if i: d.line([(960, y - 58), (960, y - 4)], fill=mix(GREY, c), width=5)
    e = appear(t, when(seg, "yang artinya"))
    d.text((1400, 325), "\u2248 melengkapi /", font=FM(34), fill=mix(GREY, e), anchor="lm")
    d.text((1400, 370), "memulihkan", font=FM(34), fill=mix(GREY, e), anchor="lm")

# ---------- kode ----------
KL = KODE.split("\n")
KW = {"for", "in", "if", "else", "print", "range"}
def code_panel(d, a, hl=(), x0=70, y0=112, dim=False, lines=KL, numbered=True):
    rbox(d, (x0, y0, x0 + 1000, y0 + 46 * len(lines) + 70), mix(PANEL, a), r=24)
    d.text((x0 + 30, y0 + 22), "Python", font=FS(26), fill=mix(TEAL, a))
    for i, l in enumerate(lines):
        y = y0 + 66 + i * 46
        if (i + 1) in hl: d.rectangle((x0 + 8, y - 2, x0 + 992, y + 42), fill=mix((60, 54, 30), a))
        if numbered: d.text((x0 + 22, y + 21), f"{i + 1:>2}", font=FMONO(24), fill=mix((90, 98, 112), a), anchor="lm")
        x = x0 + 70; code, _, com = l.partition("#")
        base_a = a * (0.45 if (dim or (hl and (i + 1) not in hl)) else 1)
        for tok in re.findall(r"\s+|\w+|[^\w\s]", code):
            col = CORAL if tok in KW else YEL if tok.isdigit() else WHITE
            d.text((x, y + 21), tok, font=FMONO(29), fill=mix(col, base_a), anchor="lm"); x += FMONO(29).getlength(tok)
        if com: d.text((x, y + 21), "#" + com, font=FMONO(29), fill=mix(GREY, base_a), anchor="lm")

def addition(d, a, state, x0=1150, y0=170):
    # state: dict(col=-1..2, written=n kolom, carry=[...], ribuan=bool)
    rbox(d, (x0, y0, x0 + 690, y0 + 470), mix(PANEL, a), r=24)
    cx = [x0 + 150, x0 + 285, x0 + 420, x0 + 555]  # ribuan, ratusan, puluhan, satuan
    labs = ["ribuan", "ratusan", "puluhan", "satuan"]
    for j, lb in enumerate(labs): ctext(d, (cx[j], y0 + 36), lb, FM(28), mix(GREY, a))
    colmap = {0: 3, 1: 2, 2: 1}
    if state.get("col", -1) >= 0:
        j = colmap[state["col"]]
        d.rectangle((cx[j] - 52, y0 + 60, cx[j] + 52, y0 + 450), fill=mix((52, 46, 28), a))
    for k, c in enumerate(state.get("carry", [])):
        if c: ctext(d, (cx[colmap[k] - 1], y0 + 90), "1", FT(36), mix(CORAL, a))
    for j, dg in enumerate("478"): ctext(d, (cx[j + 1], y0 + 160), dg, FT(70), mix(WHITE, a))
    ctext(d, (cx[0], y0 + 250), "+", FT(70), mix(GREY, a))
    for j, dg in enumerate("565"): ctext(d, (cx[j + 1], y0 + 250), dg, FT(70), mix(WHITE, a))
    d.line([(cx[0] - 50, y0 + 310), (cx[3] + 55, y0 + 310)], fill=mix(GREY, a), width=4)
    res = [3, 4, 0]
    for k in range(state.get("written", 0)): ctext(d, (cx[colmap[k]], y0 + 385), str(res[k]), FT(70), mix(YEL, a))
    if state.get("ribuan"): ctext(d, (cx[0], y0 + 385), "1", FT(70), mix(YEL, a))

def vartable(d, a, v, x0=1150, y0=670):
    rbox(d, (x0, y0, x0 + 690, y0 + 200), mix(PANEL, a), r=24)
    keys = ["i", "jumlah", "simpan", "hasil"]
    for j, k in enumerate(keys):
        d.text((x0 + 30, y0 + 22 + j * 42), k, font=FMONO(32), fill=mix(TEAL, a))
        d.text((x0 + 230, y0 + 22 + j * 42), str(v.get(k, "-")), font=FMONO(32), fill=mix(WHITE, a))

def note(d, a, baris, x0=1150, y0=670):
    rbox(d, (x0, y0, x0 + 690, y0 + 200), mix(PANEL2, a), r=24)
    for j, (tx, col) in enumerate(baris):
        d.text((x0 + 30, y0 + 40 + j * 56), tx, font=FS(34), fill=mix(col, a), anchor="lm")

def sc_kode_intro(im, d, t, seg):
    a = appear(t, seg["start"])
    ctext(d, (560, 220), "Bedah dengan kode", FT(70), mix(CORAL, a))
    b = appear(t, when(seg, "Kita ambil"))
    ctext(d, (560, 330), "penjumlahan bersusun", FS(52), mix(WHITE, b))
    c = appear(t, when(seg, "Seperti resep"))
    for i, (k, v, col) in enumerate([("bahan", "dua bilangan: 478 dan 565", TEAL), ("langkah", "kolom demi kolom", YEL), ("hasil", "jumlah keduanya", CORAL)]):
        cc = appear(t, when(seg, "Seperti resep") + 0.8 * i)
        rbox(d, (110, 430 + i * 120, 1010, 530 + i * 120), mix(PANEL, cc), r=22, outline=mix(col, cc), width=3)
        d.text((150, 480 + i * 120), k, font=FS(40), fill=mix(col, cc), anchor="lm")
        d.text((380, 480 + i * 120), v, font=FM(38), fill=mix(WHITE, cc), anchor="lm")
    e = appear(t, when(seg, "Kita tulis ulang"))
    ctext(d, (560, 830), "resep SD \u2192 algoritma \u2192 Python", FM(38), mix(GREY, e))
    addition(d, b, dict())

def kode_scene(im, d, t, seg, hl, state, vars_):
    a = 1.0
    code_panel(d, a, hl=hl)
    addition(d, a, state)
    vartable(d, a, vars_)

def sc_kode_data(im, d, t, seg):
    k = sub_index(seg, t); txt = seg["subs"][max(k, 0)]["text"]
    hl = (1, 2); v = {}; nt = None
    if "dibalik" in txt or "kanan" in txt or "dari kiri" in txt:
        nt = [("478  \u2192  [8, 7, 4]", YEL), ("simpanan pindah ke kiri,", WHITE), ("jadi mulai dari satuan", WHITE)]
    if "indeks dimulai" in txt or "elemen a" in txt or "Nomor kotak" in txt or "kotak nol" in txt:
        hl = (1,); nt = [("a[0] = 8  satuan", TEAL), ("a[1] = 7  puluhan", TEAL), ("a[2] = 4  ratusan", TEAL)]
    if "Untuk hasil" in txt: hl = (3,); v = {"hasil": "[0, 0, 0, 0]"}
    if "Terakhir" in txt: hl = (4,); v = {"simpan": 0, "hasil": "[0, 0, 0, 0]"}
    code_panel(d, 1.0, hl=hl); addition(d, 1.0, dict())
    if nt: note(d, appear(t, seg["subs"][max(k, 0)]["t0"]), nt)
    else: vartable(d, 1.0, v)

def sc_kode_loop(im, d, t, seg):
    k = sub_index(seg, t); txt = seg["subs"][max(k, 0)]["text"]
    hl = (5,); nt = None; st = dict(col=-1)
    if "memberi tiga angka" in txt or "nilai i" in txt or "lalu 2" in txt or "Angka 3" in txt:
        nt = [("range(3)  \u2192  0, 1, 2", YEL), ("3 tidak ikut", CORAL), ("= tiga putaran", WHITE)]
    if "menjorok" in txt: hl = tuple(range(6, 13))
    if "Di tiap kolom" in txt: hl = (6,)
    if "Di satuan" in txt: hl = (4, 6); st = dict(col=0)
    code_panel(d, 1.0, hl=hl); addition(d, 1.0, st)
    if nt: note(d, appear(t, seg["subs"][max(k, 0)]["t0"]), nt)
    else: vartable(d, 1.0, {"i": "0, 1, 2", "simpan": 0, "hasil": "[0, 0, 0, 0]"})

def sc_kode_if(im, d, t, seg):
    k = sub_index(seg, t); txt = seg["subs"][max(k, 0)]["text"]
    hl = (7, 8, 9); nt = None; st = dict(col=0)
    if "Kenapa begitu" in txt or "nilai tempat" in txt or "sepuluh yang berlebih" in txt:
        nt = [("10 satuan = 1 puluhan", YEL), ("sepuluh pindah ke kiri", WHITE), ("sebagai simpanan 1", CORAL)]; st = dict(col=0, carry=[1])
    if "paling besar" in txt: nt = [("paling banyak 9 + 9 + 1", WHITE), ("= 19", YEL), ("simpanan paling besar 1", CORAL)]
    if "kurang dari 10" in txt or "Itu percabangan" in txt: hl = (7, 10, 11); st = dict()
    if "tanda sama dengan" in txt or "jumlah = jumlah" in txt:
        hl = (8,); nt = [("=  artinya  isi", YEL), ("jumlah = jumlah - 10", WHITE), ("isi dengan nilai lama - 10", GREY)]
    if "baris 12" in txt: hl = (12,)
    if "sejajar" in txt: hl = (7, 12)
    code_panel(d, 1.0, hl=hl); addition(d, 1.0, st)
    if nt: note(d, appear(t, seg["subs"][max(k, 0)]["t0"]), nt)
    else: vartable(d, 1.0, {"i": "0, 1, 2", "simpan": 0, "hasil": "[0, 0, 0, 0]"})

def sc_kode_jalan(im, d, t, seg):
    state = dict(col=-1, written=0, carry=[], ribuan=False); v = {"i": "-", "jumlah": "-", "simpan": 0, "hasil": "[0, 0, 0, 0]"}
    hl = (5,); res = [3, 4, 0]; sums = [13, 14, 10]; hasil = [0, 0, 0, 0]
    col = -1; out = False
    for s in seg["subs"]:
        if t < s["t0"] - 0.05: break
        tx = s["text"]
        for name, c in (("Satuan", 0), ("Puluhan", 1), ("Ratusan", 2)):
            if tx.startswith(name): col = c; state["col"] = c; hl = (5, 6); v.update(i=c, jumlah=sums[c])
        if tx.startswith("Tulis"):
            state["written"] = col + 1; state["carry"] = [1] * (col + 1); hasil[col] = res[col]
            hl = (7, 8, 9, 12); v.update(jumlah=res[col], simpan=1, hasil=str(hasil).replace(" ", " "))
        if tx.startswith("Simpanan terakhir"):
            state["ribuan"] = True; state["col"] = -1; hasil[3] = 1; hl = (13,); v.update(hasil=str(hasil))
        if tx.startswith("Baris di luar"): hl = (13,)
        if tx.startswith("Karena kita menulisnya"): out = True; hl = (14,)
    kode_scene(im, d, t, seg, hl, state, v)
    if out:
        a = appear(t, when(seg, "Karena kita menulisnya"))
        rbox(d, (70, 832, 1070, 896), mix((10, 12, 16), a), r=16)
        d.text((100, 864), ">>> [3, 4, 0, 1]   \u2192  dibaca dari belakang: 1043", font=FMONO(30), fill=mix(YEL, a), anchor="lm")

def sc_makna(im, d, t, seg):
    a = appear(t, seg["start"])
    ctext(d, (960, 220), "komputer menjumlah satu angka demi satu angka", FS(48), mix(WHITE, a))
    t0 = when(seg, "Ia mengikuti")
    for i, (lab, col) in enumerate([("ulangi", TEAL), ("bandingkan", CORAL), ("catat", YEL)]):
        c = appear(t, t0 + 1.4 + 0.7 * i); x = 520 + i * 440
        rbox(d, (x - 190, 340, x + 190, 470), mix(PANEL, c), r=30, outline=mix(col, c), width=4)
        ctext(d, (x, 405), lab, FT(56), mix(col, c))
    e = appear(t, when(seg, "Itulah"))
    ctext(d, (960, 580), "= algoritma", FT(80), mix(WHITE, e))
    h = appear(t, when(seg, "pasti selesai"))
    if h > 0 and t < when(seg, "Versi Latin"):
        ctext(d, (960, 730), "jelas  \u00b7  berurutan  \u00b7  pasti selesai (tepat 3 putaran)", FS(42), mix(TEAL, h))
    j = appear(t, when(seg, "Versi Latin"))
    if j > 0 and t < when(seg, "Resep penjumlahan"):
        ctext(d, (960, 730), "buku al-Khawarizmi versi Latin pun mengajarkan cara menjumlah", FM(38), mix(YEL, j))
    g = appear(t, when(seg, "Resep penjumlahan"))
    if g > 0: ctext(d, (960, 730), "diajarkan di sekolah  \u00b7  dipakai komputer dengan langkah yang mirip", FM(38), mix(GREY, g))

def sc_tantangan(im, d, t, seg):
    a = appear(t, seg["start"])
    ctext(d, (960, 200), "Coba sendiri: 999 + 1", FT(80), mix(YEL, a))
    b = appear(t, when(seg, "Tulis a"))
    lines = ["a = [9, 9, 9]          # 999, dari satuan", "b = [1, 0, 0]          # 1, tetap tiga angka"]
    code_panel(d, b, lines=lines, x0=460, y0=300, numbered=True)
    c = appear(t, when(seg, "Berapa kali"))
    ctext(d, (960, 640), "Berapa kali menyimpan 1? Apa hasilnya?", FS(50), mix(WHITE, c))
    e = appear(t, when(seg, "Tulis dulu"))
    ctext(d, (960, 740), "tebak dulu, baru jalankan kodenya", FM(40), mix(TEAL, e))
    f = appear(t, when(seg, "Kode lengkapnya"))
    ctext(d, (960, 820), "kode lengkap ada di deskripsi", FM(34), mix(GREY, f))

def sc_penutup(im, d, t, seg):
    a = appear(t, seg["start"])
    ctext(d, (960, 200), "algoritma = resep", FT(76), mix(WHITE, a))
    b = appear(t, when(seg, "Pertanyaan"))
    rbox(d, (260, 290, 1660, 400), mix(PANEL, b), r=30, outline=mix(TEAL, b), width=3)
    ctext(d, (960, 345), "Resep apa di hidupmu yang sebenarnya algoritma?", FS(46), mix(TEAL, b))
    c = appear(t, when(seg, "Contohnya"))
    rbox(d, (360, 440, 1560, 600), mix(PANEL2, c), r=24)
    d.text((410, 485), "kalau teh terlalu pahit \u2192 tambah gula", font=FM(38), fill=mix(WHITE, c), anchor="lm")
    d.text((1510, 485), "percabangan", font=FS(30), fill=mix(CORAL, c), anchor="rm")
    d.text((410, 555), "aduk tiga kali", font=FM(38), fill=mix(WHITE, c), anchor="lm")
    d.text((1510, 555), "perulangan", font=FS(30), fill=mix(TEAL, c), anchor="rm")
    e = appear(t, when(seg, "Sabtu depan"))
    rbox(d, (460, 660, 1460, 800), mix(PANEL, e), r=28, outline=mix(YEL, e), width=3)
    ctext(d, (960, 700), "Sabtu depan", FS(32), mix(YEL, e))
    ctext(d, (960, 755), "Ceres yang hilang dan lahirnya kuadrat terkecil", FS(40), mix(WHITE, e))

def outro(im, d, t):
    return False  # penutup animasi kanal ditempel terpisah (merek.py --mendatar); hapus baris ini untuk penutup bawaan
    t0 = TL["total"] - TL["outro"] + 0.3; a = appear(t, t0)
    if a <= 0: return False
    d.rectangle((0, 110, W, H), fill=BG)
    lg = LOGO.resize((300, 300))
    if a < 1:
        lg = Image.blend(Image.new("RGB", lg.size, BG), lg, a)
    im.paste(lg, (810, 240))
    ctext(d, (960, 640), f"{KF.NAMA} \u00b7 {KF.SLOGAN}", FT(52), mix(WHITE, a))
    ctext(d, (960, 720), "  \u00b7  ".join(x for x in (KF.HANDLE, KF.JADWAL_PENDEK, KF.JADWAL_PANJANG) if x), FM(34), mix(GREY, a))
    return True

SCENES = dict(kait=sc_kait, judul=sc_judul, kilas=sc_kilas, baghdad=sc_baghdad, tokoh=sc_tokoh, angka=sc_angka,
              naskah=sc_naskah, etimologi=sc_etimologi, aljabar=sc_aljabar, kode_intro=sc_kode_intro,
              kode_data=sc_kode_data, kode_loop=sc_kode_loop, kode_if=sc_kode_if, kode_jalan=sc_kode_jalan,
              makna=sc_makna, tantangan=sc_tantangan, penutup=sc_penutup)

def frame(t):
    im = BASE.copy(); d = ImageDraw.Draw(im)
    if outro(im, d, t): return im
    seg = seg_at(t)
    SCENES[seg["scene"]](im, d, t, seg)
    subtitle(im, d, t)
    return im

def render_chunk(args):
    idx, f0, f1 = args
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", f"{OUT}/part{idx:02d}.mp4"],
                         stdin=subprocess.PIPE)
    for fi in range(f0, f1):
        p.stdin.write(frame(fi / FPS).tobytes())
    p.stdin.close(); p.wait(); return idx

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "frames":  # lembar periksa
        for tt in sys.argv[2:]:
            frame(float(tt)).save(f"{OUT}/f_{float(tt):07.2f}.png")
        sys.exit()
    N = int(TL["total"] * FPS); K = 8; step = math.ceil(N / K)
    jobs = [(i, i * step, min(N, (i + 1) * step)) for i in range(K)]
    with Pool(K) as pool: pool.map(render_chunk, jobs)
    with open(f"{OUT}/list.txt", "w") as f:
        for i in range(K): f.write(f"file 'part{i:02d}.mp4'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt", "-c", "copy", f"{OUT}/video-bisu.mp4"], check=True)
    print("ok", N, "frame")
