"""Gerbang musik: EP=epNNN python3 skrip/gerbang_musik.py
Cek: (1) kedua file -14 LUFS (+-1) dan true peak <= -1 dBTP; (2) selisih suara vs musik saat bicara >= 15 dB;
(3) musik terdengar di jeda (tidak hilang total); ASR versi bermusik dicek terpisah lewat asr_render.py + gate3.py."""
import json, os, re, subprocess, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import konfig as K
from scipy.io import wavfile
EP, D = K.folder_ep()
def lufs(f):
    o = subprocess.run(["ffmpeg", "-nostats", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1]); tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", o)[-1])
    return I, tp
hasil = {}; ok = True
for nama in (K.nama_video(EP, True), K.nama_video(EP)):
    I, tp = lufs(f"{D}/{nama}"); lulus = abs(I + 14) <= 1 and tp <= -1.0
    hasil[nama] = {"LUFS": I, "true_peak_dBTP": tp, "lulus": lulus}; ok &= lulus
sr, m = wavfile.read(D + "/rev/stem-musik.wav"); _, v = wavfile.read(D + "/rev/stem-suara.wav")
m = m.astype(float).mean(axis=1) if m.ndim > 1 else m.astype(float); v = v.astype(float).mean(axis=1) if v.ndim > 1 else v.astype(float)
tl = json.load(open(D + "/timeline.json")); n = min(len(m), len(v))
def db(x): return 10 * np.log10(np.mean(x ** 2) + 1e-12)
sel, jeda = [], []
for l in tl["lines"]:
    a, b = int(l["start"] * sr), min(n, int(l["end"] * sr))
    if b - a < sr * 0.05: raise SystemExit(f"stem lebih pendek dari timeline ({n/sr:.1f} dtk): jalankan ulang mux.py")
    sel.append(db(v[a:b]) - db(m[a:b]))
for l0, l1 in zip(tl["lines"], tl["lines"][1:]):
    a, b = int(l0["end"] * sr), int(l1["start"] * sr)
    if b - a > sr * 0.2: jeda.append(db(m[a:b]) - db(v[int(l1["start"] * sr):int(l1["end"] * sr)]))
s = {"selisih_suara_musik_dB_median": round(float(np.median(sel)), 1), "selisih_min_dB": round(float(np.min(sel)), 1),
     "musik_di_jeda_relatif_suara_dB_median": round(float(np.median(jeda)), 1) if jeda else None}
s["lulus"] = s["selisih_min_dB"] >= 15 and (s["musik_di_jeda_relatif_suara_dB_median"] or -99) > -40
ok &= s["lulus"]; hasil["tingkat"] = s; hasil["LULUS"] = bool(ok)
json.dump(hasil, open(D + "/rev/gerbang-musik.json", "w"), indent=1)
print(json.dumps(hasil, indent=1))
