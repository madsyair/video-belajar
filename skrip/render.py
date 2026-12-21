"""Perender video pendek vertikal (EP=epNNN): 1080x1920 30 fps, Pillow + ffmpeg. Render 2x lalu diperkecil (antialias)."""
import json, math, os, random, subprocess, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, S = 1080, 1920, 30, 2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))) if "__file__" in globals() else None
import konfig as K
EP, D = K.folder_ep(); sys.path.insert(0, D)
import naskah
TL = json.load(open(D + "/timeline.json"))
DUR = TL["dur"]
LINES = TL["lines"]

# zona aman (px pada 1080x1920): atas 250, bawah 450, kanan 150
TOP, BOT, RIGHT, LEFT = 250, 1920 - 450, 1080 - 150, 70
CX = (LEFT + RIGHT) // 2  # pusat area isi = 500

BG = (18, 20, 27); FG = (240, 240, 235); MUTED = (150, 156, 170)
TEAL = (64, 200, 180); AMBER = (255, 184, 76); CORAL = (255, 112, 96); BLUE = (110, 160, 255)
PANEL = (32, 36, 47)

FD = "/usr/share/fonts/opentype/inter/"
_fc = {}
def F(name, size):
    k = (name, size)
    if k not in _fc:
        path = "/usr/share/fonts/truetype/dejavu/" + name if name.startswith("DejaVu") else FD + name
        _fc[k] = ImageFont.truetype(path, int(size * S))
    return _fc[k]
BOLD, XB, SEMI, MED, MONO, MONOB = "Inter-Bold.otf", "InterDisplay-ExtraBold.otf", "Inter-SemiBold.otf", "Inter-Medium.otf", "DejaVuSansMono.ttf", "DejaVuSansMono-Bold.ttf"

# ---------- waktu ----------
def line(seg, i):
    return [l for l in LINES if l["seg"] == seg][i]
def ts(seg, i): return line(seg, i)["start"]
def te(seg, i): return line(seg, i)["end"]
def wt(seg, i, k): return line(seg, i)["words"][k]["t"]
def segs(seg): ls = [l for l in LINES if l["seg"] == seg]; return ls[0]["start"], ls[-1]["end"]
ORDER = [x[0] for x in naskah.SEGMEN]
def seg_window(seg):
    j = ORDER.index(seg)
    a = 0 if j == 0 else (segs(ORDER[j-1])[1] + segs(seg)[0]) / 2
    b = DUR if j == len(ORDER) - 1 else (segs(seg)[1] + segs(ORDER[j+1])[0]) / 2
    return a, b

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def prog(t, t0, d=0.35): return ease((t - t0) / d)
def pop(t, t0, d=0.35):
    x = clamp((t - t0) / d)
    if x <= 0: return 0
    return 1 + 0.12 * math.sin(math.pi * x) if x < 1 else 1

# ---------- gambar ----------
def P(v): return int(round(v * S))
RISE = 26   # px: elemen yang sedang muncul/hilang bergeser sedikit (naik saat muncul)
def _dy(alpha): return RISE * (1 - alpha) ** 2 if alpha < 1 else 0
def text(d, xy, s, font, fill, anchor="mm", alpha=1.0):
    if alpha <= 0: return
    xy = (xy[0], xy[1] + _dy(alpha))
    fill = tuple(list(fill[:3]) + [int(255 * alpha)])
    d.text((P(xy[0]), P(xy[1])), s, font=font, fill=fill, anchor=anchor)
def rrect(d, box, r, fill=None, outline=None, width=0, alpha=1.0):
    if alpha <= 0: return
    dy = _dy(alpha); box = (box[0], box[1] + dy, box[2], box[3] + dy)
    f = tuple(list(fill[:3]) + [int(255 * alpha * (fill[3]/255 if len(fill) > 3 else 1))]) if fill else None
    o = tuple(list(outline[:3]) + [int(255 * alpha)]) if outline else None
    d.rounded_rectangle([P(box[0]), P(box[1]), P(box[2]), P(box[3])], P(r), fill=f, outline=o, width=P(width))
def circ(d, c, r, fill, alpha=1.0):
    if alpha <= 0 or r <= 0: return
    c = (c[0], c[1] + _dy(alpha))
    f = tuple(list(fill[:3]) + [int(255 * alpha)])
    d.ellipse([P(c[0]-r), P(c[1]-r), P(c[0]+r), P(c[1]+r)], fill=f)
def lin(d, a, b, fill, w, alpha=1.0):
    if alpha <= 0: return
    dy = _dy(alpha); a = (a[0], a[1] + dy); b = (b[0], b[1] + dy)
    f = tuple(list(fill[:3]) + [int(255 * alpha)])
    d.line([P(a[0]), P(a[1]), P(b[0]), P(b[1])], fill=f, width=P(w))
def tw(s, font): return font.getlength(s) / S

def label(d, cx, cy, s, col, size=40, alpha=1.0, fg=BG):
    f = F(BOLD, size)
    w = tw(s, f) + 44
    rrect(d, (cx - w/2, cy - size*0.85, cx + w/2, cy + size*0.85), size*0.85, fill=col, alpha=alpha)
    text(d, (cx, cy + 1), s, f, fg, alpha=alpha)


def sorot(d, box, t, t0, t1=None, col=AMBER, r=16):
    """kotak sorotan pada angka/kode yang sedang dibahas: muncul berdenyut sekali, lalu tetap tipis"""
    a = prog(t, t0, 0.25)
    if t1 is not None: a *= 1 - prog(t, t1, 0.3)
    if a <= 0: return
    x = clamp((t - t0) / 0.6); wd = 3 + 5 * math.sin(math.pi * x) if x < 1 else 3
    g = 6 * (1 - ease(x))
    d.rounded_rectangle([P(box[0] - g), P(box[1] - g), P(box[2] + g), P(box[3] + g)], P(r), outline=tuple(col[:3]) + (int(255 * a),), width=P(wd))

def sorot_baris(d, t, times, ys, x0, x1, h=24, end=None):
    """sorot baris yang sedang dibahas: tiap baris aktif dari waktunya sampai baris berikutnya muncul"""
    for k, tk in enumerate(times):
        t1 = times[k + 1] if k + 1 < len(times) else end
        if tk <= t and (t1 is None or t < t1 + 0.3):
            sorot(d, (x0, ys[k] - h, x1, ys[k] + h), t, tk, t1, r=10)

def ikon(d, t, jenis, x=895, y=297):
    """jangkar visual per seri, kecil di kanan header (tetap di dalam zona aman, x <= 930)"""
    a = clamp(t / 0.6)
    if jenis == "peluang":       # pohon peluang mini, jalur yang disorot berpindah pelan
        hi = int(t / 2.5) % 4
        lin(d, (x - 28, y), (x, y - 18), MUTED, 3, a); lin(d, (x - 28, y), (x, y + 18), MUTED, 3, a)
        for k, (yy, y2) in enumerate([(y - 18, y - 27), (y - 18, y - 9), (y + 18, y + 9), (y + 18, y + 27)]):
            on = (k == hi)
            lin(d, (x, yy), (x + 26, y2), AMBER if on else MUTED, 3, a)
            circ(d, (x + 28, y2), 4.5, AMBER if on else MUTED, a)
        if hi < 2: lin(d, (x - 28, y), (x, y - 18), AMBER, 3, a)
        else: lin(d, (x - 28, y), (x, y + 18), AMBER, 3, a)
        circ(d, (x - 28, y), 5, TEAL, a); circ(d, (x, y - 18), 4.5, MUTED, a); circ(d, (x, y + 18), 4.5, MUTED, a)
    elif jenis == "aljabar":     # panah vektor yang berayun pelan
        ang = math.radians(35 + 12 * math.sin(t * 0.9)); L = 46
        x0, y0 = x - 20, y + 20; x1, y1 = x0 + L * math.cos(ang), y0 - L * math.sin(ang)
        lin(d, (x0 - 6, y0), (x0 + 50, y0), MUTED, 2, a); lin(d, (x0, y0 + 6), (x0, y0 - 46), MUTED, 2, a)
        lin(d, (x0, y0), (x1, y1), TEAL, 4, a)
        for s_ in (-1, 1):
            b = ang + math.pi + s_ * 0.45
            lin(d, (x1, y1), (x1 + 13 * math.cos(b), y1 - 13 * math.sin(b)), TEAL, 4, a)
    elif jenis == "bahasa":      # kartu simbol yang berganti: Σ Π
        sym = "ΣΠ"[int(t / 3) % 2]
        rrect(d, (x - 26, y - 26, x + 26, y + 26), 10, fill=PANEL, outline=TEAL, width=2, alpha=a)
        text(d, (x, y + 1), sym, F(XB, 34), TEAL, alpha=a)
    elif jenis == "algoritma":   # dua kotak dengan panah putar
        rrect(d, (x - 30, y - 22, x - 6, y - 2), 5, fill=TEAL, alpha=a)
        rrect(d, (x + 6, y + 2, x + 30, y + 22), 5, fill=AMBER, alpha=a)
        ph = (t * 1.2) % 1
        circ(d, (x - 18 + 36 * ph, y - 12 + 24 * ph), 4, FG, a)

DOTS = [(gx, gy) for gx in range(LEFT, 1080, 90) for gy in range(330, 1600, 90)]
def latar(d, t):
    """latar hidup tapi tenang: titik samar yang berdenyut seperti gelombang pelan"""
    for (gx, gy) in DOTS:
        w = 0.5 + 0.5 * math.sin(0.9 * t - 0.012 * (gx + gy))
        circ(d, (gx + 6 * math.sin(0.3 * t + gy * 0.01), gy), 2.2, (90, 98, 120), 0.10 + 0.14 * w)

def kemajuan(d, t):
    """bilah kemajuan tipis di bawah batas atas zona aman"""
    rrect(d, (LEFT, 256, RIGHT, 262), 3, fill=PANEL, alpha=1)
    rrect(d, (LEFT, 256, LEFT + (RIGHT - LEFT) * clamp(t / DUR), 262), 3, fill=TEAL, alpha=0.9)

# ---------- rumus (matplotlib mathtext, fontset Computer Modern) ----------
# Cadangan bila latex + dvipng tidak tersedia. Untuk LaTeX sungguhan lihat referensi/visual-dan-render.md.
import hashlib
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as _plt
from matplotlib import patheffects as _pe
matplotlib.rcParams.update({"mathtext.fontset": "cm", "font.family": "serif", "font.serif": ["cmr10", "DejaVu Serif"], "axes.unicode_minus": False})
TEXC = "/tmp/texcache"; _tc = {}
def tex_img(src, size, col, bold=True):
    """src = teks dengan rumus di dalam $...$ (sintaks mathtext). size ~ ukuran font Inter setara (px)."""
    key = hashlib.md5(f"mt|{src}|{size}|{col}|{bold}".encode()).hexdigest()
    if key in _tc: return _tc[key]
    p = f"{TEXC}/{key}.png"
    if not os.path.exists(p):
        os.makedirs(TEXC, exist_ok=True)
        fs = size * 1.12 * S
        fig = _plt.figure(figsize=(0.01, 0.01), dpi=72)
        tx = fig.text(0, 0, src, fontsize=fs, color=tuple(c / 255 for c in col[:3]))
        if bold: tx.set_path_effects([_pe.withStroke(linewidth=fs * 0.035, foreground=tuple(c / 255 for c in col[:3]))])
        fig.savefig(p + ".tmp.png", dpi=72, transparent=True, bbox_inches="tight", pad_inches=0.04)
        _plt.close(fig)
        im = Image.open(p + ".tmp.png").convert("RGBA")
        al = im.getchannel("A"); im = Image.new("RGBA", im.size, tuple(col[:3]) + (255,)); im.putalpha(al)
        im.save(p + ".o.png"); os.replace(p + ".o.png", p); os.remove(p + ".tmp.png")
    _tc[key] = Image.open(p).convert("RGBA")
    return _tc[key]
def tex_w(src, size, bold=True): return tex_img(src, size, FG, bold).size[0] / S
def tex(d, xy, src, size, col, anchor="mm", alpha=1.0, bold=True):
    """gambar rumus LaTeX pada layer d; anchor seperti Pillow: l/m/r lalu t/m/b"""
    if alpha <= 0: return
    im = tex_img(src, size, col, bold)
    if alpha < 1:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    w, h = im.size; x, y = P(xy[0]), P(xy[1] + _dy(alpha))
    x -= {"l": 0, "m": w // 2, "r": w}[anchor[0]]; y -= {"t": 0, "m": h // 2, "b": h, "s": h}[anchor[1]]
    base = d._image
    if x < 0 or y < 0:
        im = im.crop((max(0, -x), max(0, -y), w, h)); x, y = max(0, x), max(0, y)
    base.alpha_composite(im, dest=(x, y))


def tlabel(d, cx, cy, src, col, size=40, alpha=1.0, fg=BG):
    """label pil dengan isi rumus LaTeX"""
    w = tex_w(src, size) + 44
    rrect(d, (cx - w/2, cy - size*0.85, cx + w/2, cy + size*0.85), size*0.85, fill=col, alpha=alpha)
    tex(d, (cx, cy + 1), src, size, fg, alpha=alpha)

# ---------- subtitle ----------
SUBF = F(BOLD, 50)
SUB_MAXW = 800
def sub_chunks(l):
    toks = l["text"].split(); ws = l["words"]
    chunks, cur = [], []
    for k, tok in enumerate(toks):
        trial = " ".join(toks[j] for j in cur + [k])
        if cur and len(wrap_tokens([(toks[j], 0) for j in cur + [k]], SUBF, SUB_MAXW)) > 2:  # dua baris maksimum
            chunks.append(cur); cur = []
        cur.append(k)
        if tok.endswith((",", ":")) and len(cur) >= 2 and k < len(toks) - 3:
            chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    # rangkaian kata bilangan jangan terpotong antarpotongan: ekor bilangan pindah ke potongan berikut
    NUMW = set("nol satu dua tiga empat lima enam tujuh delapan sembilan sepuluh sebelas belas puluh ratus seratus ribu seribu juta koma setengah".split())
    isnum = lambda k: toks[k].strip(",.:;?!").lower() in NUMW
    for ci in range(1, len(chunks)):
        a_, b_ = chunks[ci-1], chunks[ci]
        if isnum(a_[-1]) and isnum(b_[0]) and not toks[a_[-1]].endswith((",", ".", ":", ";", "?", "!")):
            m = len(a_)
            while m > 1 and isnum(a_[m-1]) and not toks[a_[m-2]].endswith((",", ".", ":", ";", "?", "!")) and isnum(a_[m-2]): m -= 1
            if m > 1:
                moved = a_[m-1:]; del a_[m-1:]; b_[:0] = moved
                while len(wrap_tokens([(toks[j], 0) for j in b_], SUBF, SUB_MAXW)) > 2 and len(b_) > len(moved) + 1:
                    tail = b_.pop()
                    if ci + 1 < len(chunks): chunks[ci+1].insert(0, tail)
                    else: chunks.append([tail])
    # jangan pisahkan dua token pendek berurutan (mis. "p i,"): pindahkan token pendek terakhir ke potongan berikut
    for ci in range(1, len(chunks)):
        a_, b_ = chunks[ci-1], chunks[ci]
        if len(a_) > 1 and len(toks[a_[-1]].strip(",.:;?!")) <= 2 and len(toks[b_[0]].strip(",.:;?!")) <= 2:
            b_.insert(0, a_.pop())
    if len(chunks) > 1 and len(chunks[-1]) <= 2:
        m = chunks[-2] + chunks[-1]
        if len(wrap_tokens([(toks[j], 0) for j in m], SUBF, SUB_MAXW)) <= 2:
            chunks[-2] = m; chunks.pop()
    out = []
    for ci, c in enumerate(chunks):
        t0 = ws[c[0]]["t"] if ci > 0 else l["start"] - 0.05
        t1 = ws[chunks[ci+1][0]]["t"] if ci + 1 < len(chunks) else l["end"] + 0.12
        out.append((t0, t1, [(toks[k], ws[k]["t"]) for k in c]))
    return out

def wrap_tokens(toks, font, maxw):
    rows, cur = [], []
    for tok in toks:
        if cur and tw(" ".join(x[0] for x in cur + [tok]), font) > maxw:
            rows.append(cur); cur = []
        cur.append(tok)
    if cur: rows.append(cur)
    return rows

SUBS = [c for l in LINES for c in sub_chunks(l)]

def draw_sub(d, t):
    for t0, t1, toks in SUBS:
        if t0 <= t < t1:
            rows = wrap_tokens(toks, SUBF, SUB_MAXW)
            lh = 64; total = lh * len(rows)
            ybase = BOT - 40 - total
            maxw = max(tw(" ".join(x[0] for x in r), SUBF) for r in rows)
            rrect(d, (CX - maxw/2 - 28, ybase - 18, CX + maxw/2 + 28, ybase + total + 10), 22, fill=(0, 0, 0, 170))
            for ri, r in enumerate(rows):
                rw = tw(" ".join(x[0] for x in r), SUBF)
                x = CX - rw / 2; y = ybase + ri * lh + lh / 2 - 4
                for tok, wtime in r:
                    col = AMBER if wtime <= t else FG
                    text(d, (x, y), tok, SUBF, col, anchor="lm")
                    x += tw(tok + " ", SUBF)
            return


# ---------- adegan ----------
exec(open(D + "/scenes.py").read())
SCENES = {s: globals()["scene_" + s] for s in ORDER}
WIN = {s: seg_window(s) for s in ORDER}

def frame(fi):
    t = fi / FPS
    im = Image.new("RGBA", (W * S, H * S), BG + (255,))
    base = ImageDraw.Draw(im)
    latar(base, t)
    kemajuan(base, t)
    header(base, t)
    for s in ORDER:
        a, b = WIN[s]
        if a <= t < b:
            fade = min(clamp((t - a) / 0.25), clamp((b - t) / 0.25)) if s != ORDER[0] else clamp((b - t) / 0.25)
            if s == ORDER[-1]: fade = clamp((t - a) / 0.25)
            lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ld = ImageDraw.Draw(lay)
            SCENES[s](ld, t)
            if fade < 1:
                al = lay.getchannel("A").point(lambda v: int(v * fade))
                lay.putalpha(al)
                # transisi geser: adegan baru masuk dari kanan, adegan lama keluar ke kiri
                entering = (t - a) < (b - t)
                dx = int((1 - ease(fade)) * 60 * S) * (1 if entering else -1)
                sh = Image.new("RGBA", lay.size, (0, 0, 0, 0)); sh.paste(lay, (dx, 0)); lay = sh
            im.alpha_composite(lay)
    draw_sub(base := ImageDraw.Draw(im), t)
    return im.resize((W, H), Image.LANCZOS).convert("RGB").tobytes()

if __name__ == "__main__":
    out = sys.argv[1]
    only = sys.argv[2:]  # opsional: daftar detik untuk cuplikan PNG
    if only:
        for sec in only:
            fi = int(float(sec) * FPS)
            Image.frombytes("RGB", (W, H), frame(fi)).save(f"{out}/f_{float(sec):06.2f}.png")
        sys.exit()
    n = int(math.ceil(DUR * FPS))
    rng_ = os.environ.get("RANGE")   # "a,b" detik: render hanya potongan ini (untuk disambung)
    f0, f1 = (0, n) if not rng_ else (int(float(rng_.split(",")[0]) * FPS), min(n, int(float(rng_.split(",")[1]) * FPS)))
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                           "-an", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for i, buf in enumerate(pool.imap(frame, range(f0, f1), chunksize=8)):
            ff.stdin.write(buf)
            if i % 300 == 0: print(i, "/", n, flush=True)
    ff.stdin.close(); ff.wait()
    print("selesai", out)
