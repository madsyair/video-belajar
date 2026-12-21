"""Bukti audio isi tidak berubah: cari geser terbaik (sekitar panjang pembuka) lalu korelasi gelombang isi vs jadi.
Juga cek loudness, puncak, dan durasi (MAKS_S, bawaan 180). python3 cek_setara.py ISI JADI"""
import os, sys, subprocess, json, re, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import konfig as K
MAKS = float(os.environ.get("MAKS_S", "180"))
def load(p, sr=8000):
    raw = subprocess.run(["ffmpeg","-v","quiet","-i",p,"-f","s16le","-ac","1","-ar",str(sr),"-"],capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32)/32768
a, b = load(sys.argv[1]), load(sys.argv[2]); sr = 8000
best = None
for d in range(int(max(0, K.PEMBUKA_S - 0.1)*sr), int((K.PEMBUKA_S + 0.15)*sr)):
    n = min(len(a), len(b)-d, 20*sr); c = np.dot(a[sr:n], b[d+sr:d+n]) / (np.linalg.norm(a[sr:n])*np.linalg.norm(b[d+sr:d+n])+1e-9)
    if best is None or c > best[0]: best = (c, d)
c0, d = best; n = min(len(a), len(b)-d)
r = float(np.dot(a[:n], b[d:d+n]) / (np.linalg.norm(a[:n])*np.linalg.norm(b[d:d+n])))
o = subprocess.run(["ffmpeg","-nostats","-i",sys.argv[2],"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1]); tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", o)[-1])
dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",sys.argv[2]],capture_output=True,text=True).stdout)
print(json.dumps({"jadi": sys.argv[2].split("/")[-1], "geser_s": round(d/sr,3), "korelasi_isi_vs_jadi": round(r,4), "LUFS": I, "puncak_dBTP": tp, "durasi_s": round(dur,2),
  "LULUS": r > 0.98 and abs(I+14) <= 1 and tp <= -1.0 and dur <= MAKS}))
