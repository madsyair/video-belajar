"""Gerbang animasi (otomatis): EP=epNNN python3 skrip/gerak.py VIDEO
Ambil 4 fps di area isi (y 270-1255, x 70-930; takarir di bawahnya tidak dihitung).
Layar dianggap 'diam' bila piksel yang berubah jelas (> 40) kurang dari 0,15% antara dua cuplikan berturut.
Laporkan bentang diam terpanjang (batas: 4 detik) dan jumlah perubahan per 10 detik."""
import os, sys, json, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import konfig as K
EP, D = K.folder_ep()
FPS = 4; W, H = 1080, 1920
raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", sys.argv[1], "-vf", f"fps={FPS},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W)[:, 270:1255, 70:930].astype(np.int16)
ch = [(np.abs(fr[i] - fr[i - 1]) > 40).mean() for i in range(1, len(fr))]
diam = [c < 0.0015 for c in ch]
spans, cur, st = [], 0, 0
for i, dd in enumerate(diam):
    if dd:
        if cur == 0: st = i
        cur += 1
    else:
        if cur: spans.append((st / FPS, cur / FPS)); cur = 0
if cur: spans.append((st / FPS, cur / FPS))
spans.sort(key=lambda x: -x[1])
per10 = [int(sum(1 for c in ch[k:k + 10 * FPS] if c >= 0.0015)) for k in range(0, len(ch), 10 * FPS)]
out = {"durasi_s": round(len(fr) / FPS, 1), "bentang_diam_terpanjang": [{"mulai_s": a, "lama_s": b} for a, b in spans[:5]],
       "cuplikan_berubah_per_10_detik": per10, "LULUS": (spans[0][1] if spans else 0) <= 4.0}
json.dump(out, open(D + "/rev/gerbang-gerak.json", "w"), indent=1); print(json.dumps(out, indent=1))
