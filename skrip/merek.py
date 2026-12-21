"""Animasi pembuka dan penutup kanal, 30 fps, dengan jingle sintesis (tanpa lagu berhak cipta).
Pakai: python3 skrip/merek.py [--mendatar] [folder_keluaran]
  bawaan: 1080x1920 (video pendek vertikal); --mendatar: 1920x1080 (video panjang), berkas berakhiran -169.
  keluaran: pembuka[-169].mp4, penutup[-169].mp4, jingle-*.wav di folder_keluaran (bawaan VB_MEREK).
Teks diambil dari kanal.json: nama_kanal, slogan, handle, jadwal_pendek / jadwal_panjang, ajakan_penutup.
Logo: berkas PNG di kunci "logo" (diberi efek muncul); bila kosong, digambar lencana huruf awal nama kanal
dengan kursor berkedip. Lama pembuka/penutup: pembuka_detik / penutup_detik (bawaan 1,2 dan 3 dtk)."""
import os, sys, math, wave, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import konfig as K

arg = [a for a in sys.argv[1:] if not a.startswith("--")]
DATAR = "--mendatar" in sys.argv
out = arg[0] if arg else K.MEREK; os.makedirs(out, exist_ok=True)
W, H = (1920, 1080) if DATAR else (1080, 1920)
FPS, SR, SS = 30, 48000, 2
BG = (18, 20, 27); FG = (240, 240, 235); TEAL = (64, 200, 180); AMBER = (255, 184, 76); CORAL = (255, 112, 96); MUTED = (150, 156, 170)
FD = "/usr/share/fonts/opentype/inter/"
CX = W // 2
LOGO_Y = 400 if DATAR else 760          # pusat logo
TY = (800, 875) if DATAR else (1330, 1410)   # baris nama dan slogan
SK = 0.72 if DATAR else 0.9             # skala logo
AKHIR = "-169" if DATAR else ""


def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def mix(c, a): return tuple(int(BG[i] + (c[i] - BG[i]) * a) for i in range(3))


def F(name, s):
    try: return ImageFont.truetype(FD + name, int(s * SS))
    except OSError: return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(s * SS))


_logo = Image.open(K.LOGO).convert("RGBA") if K.LOGO and os.path.exists(K.LOGO) else None
INISIAL = "".join(w[0] for w in K.NAMA.split()[:2]).upper() or "V"


def logo(im, d, t_muncul, kursor_on, alpha=1.0):
    """t_muncul 0..1: logo membesar dan menebal; kursor berkedip di kanan bawah"""
    a = ease(t_muncul) * alpha
    if a <= 0: return
    ukuran = 400 * SK * (0.85 + 0.15 * ease(t_muncul))
    x0, y0 = (CX - ukuran / 2) * SS, (LOGO_Y - ukuran / 2) * SS
    if _logo is not None:
        lg = _logo.copy(); lg.thumbnail((int(ukuran * SS), int(ukuran * SS)), Image.LANCZOS)
        lg.putalpha(lg.getchannel("A").point(lambda v: int(v * a)))
        im.paste(lg, (int(CX * SS - lg.size[0] / 2), int(LOGO_Y * SS - lg.size[1] / 2)), lg)
        return
    r = 70 * SK * SS
    d.rounded_rectangle([x0, y0, x0 + ukuran * SS, y0 + ukuran * SS], r, fill=mix(TEAL, a))
    d.text((CX * SS, LOGO_Y * SS), INISIAL, font=F("InterDisplay-Black.otf", 230 * SK if len(INISIAL) == 1 else 170 * SK),
           fill=BG, anchor="mm")
    if kursor_on:
        kx, ky = CX + ukuran * 0.30, LOGO_Y + ukuran * 0.30
        d.rounded_rectangle([kx * SS, ky * SS, (kx + 70 * SK) * SS, (ky + 22 * SK) * SS], 8 * SK * SS, fill=mix(AMBER, alpha))


def teks(d, y, s, font, size, col, a):
    if a <= 0 or not s: return
    d.text((CX * SS, y * SS), s, font=F(font, size), fill=mix(col, a), anchor="ms")


def tulis_video(nama, dur, gambar, audio):
    fr = f"/tmp/merek_{nama}{AKHIR}"; os.makedirs(fr, exist_ok=True)
    n = int(round(dur * FPS))
    for i in range(n):
        im = Image.new("RGB", (W * SS, H * SS), BG); d = ImageDraw.Draw(im); gambar(im, d, i / FPS)
        im.resize((W, H), Image.LANCZOS).save(f"{fr}/{i:04d}.png")
    wav = f"{out}/jingle-{nama}{AKHIR}.wav"; simpan_wav(wav, audio)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{fr}/%04d.png", "-i", wav,
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                    "-shortest", f"{out}/{nama}{AKHIR}.mp4"], check=True)


# ---------- jingle sintesis ----------
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def epiano(m, dur, vel):
    n = int((dur + 1.0) * SR); t = np.arange(n) / SR; f = mtof(m)
    mod = np.sin(2 * np.pi * f * t) * 1.2 * np.exp(-t / 0.25)
    car = np.sin(2 * np.pi * f * t + mod) + 0.25 * np.sin(4 * np.pi * f * t) * np.exp(-t / 0.4)
    e = np.minimum(1, t / 0.006) * np.exp(-t / 1.4) * np.clip((dur + 1.0 - t) / 1.0, 0, 1)
    return car * e * vel
def kick():
    n = int(0.35 * SR); t = np.arange(n) / SR; f = 45 + 70 * np.exp(-t / 0.04)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.12)
def bunyi(dur, catatan):
    N = int(dur * SR); x = np.zeros(N)
    for t0, s in catatan:
        i = int(t0 * SR); j = min(N, i + len(s)); x[i:j] += s[:j - i]
    y = np.empty_like(x); acc = 0.0          # low-pass lembut
    for k, v in enumerate(x): acc += 0.32 * (v - acc); y[k] = acc
    y /= np.max(np.abs(y)) * 1.25
    fo = int(0.25 * SR); y[-fo:] *= np.linspace(1, 0, fo)
    return np.stack([y, y], 1)
def simpan_wav(p, a):
    a = (np.clip(a, -1, 1) * 32767).astype(np.int16)
    with wave.open(p, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes())


# ---------- PEMBUKA: singkat supaya kait tetap masuk di 3 detik pertama ----------
DP = K.PEMBUKA_S
def gp(im, d, t):
    logo(im, d, t / 0.4, (0.6 < t < 0.8) or (t > 0.95))
    teks(d, TY[0], K.NAMA, "InterDisplay-Black.otf", 130 if DATAR else 150, FG, ease((t - 0.45) / 0.3))
    teks(d, TY[1], K.SLOGAN, "Inter-SemiBold.otf", 44 if DATAR else 48, MUTED, ease((t - 0.6) / 0.3))
ap = bunyi(DP, [(0, kick() * 0.5)] + [(0.02 + 0.09 * k, epiano(m, 0.9, 0.35)) for k, m in enumerate([53, 57, 60, 64, 67])] + [(0.62, epiano(72, 0.5, 0.22))])
tulis_video("pembuka", DP, gp, ap)

# ---------- PENUTUP ----------
DT = K.PENUTUP_S
JADWAL = K.JADWAL_PANJANG if DATAR else K.JADWAL_PENDEK
y0 = TY[0] - (30 if DATAR else 0)
def gt(im, d, t):
    logo(im, d, 1, int(t * 2.5) % 2 == 0)
    teks(d, y0, K.NAMA, "InterDisplay-Black.otf", 120 if DATAR else 150, FG, 1)
    teks(d, y0 + (90 if DATAR else 110), JADWAL, "Inter-Bold.otf", 54 if DATAR else 60, TEAL, ease((t - 0.3) / 0.4))
    teks(d, y0 + (170 if DATAR else 200), K.HANDLE, "Inter-SemiBold.otf", 48 if DATAR else 52, AMBER, ease((t - 0.7) / 0.4))
    teks(d, y0 + (240 if DATAR else 280), K.AJAKAN, "Inter-Medium.otf", 40 if DATAR else 44, MUTED, ease((t - 1.1) / 0.4))
prog = [(0.0, [57, 60, 64, 67]), (0.75, [55, 59, 62, 67]), (1.5, [57, 60, 64, 65]), (2.1, [55, 59, 62, 64, 72])]
cat = []
for t0, ch in prog:
    for k, m in enumerate(ch): cat.append((t0 * DT / 3.0 + 0.015 * k, epiano(m, 0.8, 0.25)))
for t0, m in [(0, 41), (0.75, 40), (1.5, 38), (2.1, 36)]: cat.append((t0 * DT / 3.0, epiano(m, 0.7, 0.3)))
cat.append((2.1 * DT / 3.0, kick() * 0.4))
tulis_video("penutup", DT, gt, bunyi(DT, cat))
print("selesai", out)
