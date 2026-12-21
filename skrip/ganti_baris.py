"""Ganti baris narasi tanpa menggeser waktu video. EP=epNNN python3 ganti_baris.py MODE [ID...]
MODE sisip: ambil audio narasi dari rev/isi-kosta-EP.mp4, ganti baris ID (mis. S6_00) dgn TTS baru, samakan RMS.
MODE bangun: TTS ulang semua baris, letakkan di waktu mulai timeline lama (untuk episode tanpa versi narasi saja).
Baris baru harus muat sebelum baris berikutnya (jeda minimal 0,12 dtk)."""
import os, sys, json, asyncio, subprocess, wave, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
EP = os.environ["EP"]; D = f"/home/user/kosta/{EP}"; sys.path.insert(0, D)
from naskah import SEGMEN
import importlib.util
spec = importlib.util.spec_from_file_location("ttsmod", os.path.join(os.path.dirname(__file__), "tts_fungsi.py")); 
SR = 48000
def load(p):
    raw = subprocess.run(["ffmpeg","-v","quiet","-i",p,"-vn","-f","s16le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32)/32768
def trim(a):
    idx = np.where(np.abs(a) > 0.01)[0]; s0 = max(0, idx[0]-int(0.03*SR)); s1 = min(len(a), idx[-1]+int(0.08*SR)); return a[s0:s1]
async def main():
    import tts_fungsi as T
    mode, ids = sys.argv[1], sys.argv[2:]
    tl = json.load(open(D + "/timeline.json")); lines = tl["lines"]
    meta = []
    for sid, rate, pitch, ks in SEGMEN:
        for i, k in enumerate(ks): meta.append((f"{sid}_{i:02d}", rate, pitch, k))
    assert len(meta) == len(lines), (len(meta), len(lines))
    os.makedirs(D + "/tts_ganti", exist_ok=True)
    if mode == "sisip": y = load(f"{D}/rev/isi-kosta-{EP}.mp4")
    else: y = np.zeros(int((tl["dur"] + 0.5) * SR), np.float32); ids = [m[0] for m in meta]
    lap = []
    for j, (lid, rate, pitch, k) in enumerate(meta):
        if lid not in ids: continue
        disp, tts, _ = T.pisah(k); p = f"{D}/tts_ganti/{lid}.mp3"
        for coba in range(6):
            try: await T.one(tts, rate, pitch, p); break
            except Exception as e: await asyncio.sleep(5 + 5*coba)
        else: raise SystemExit("gagal TTS " + lid)
        a = trim(load(p)); s = lines[j]["start"]
        batas = lines[j+1]["start"] - 0.12 if j + 1 < len(lines) else tl["dur"] - 0.3
        akhir = s + len(a)/SR
        if akhir > batas: raise SystemExit(f"{lid} tidak muat: {akhir:.3f} > {batas:.3f}")
        i0 = int(s*SR)
        if mode == "sisip":
            lama = y[i0:int(lines[j]["end"]*SR)]; g = float(np.sqrt(np.mean(lama**2)) / np.sqrt(np.mean(a**2)))
            y[i0:int((lines[j]["end"]+0.02)*SR)] = 0
        else: g = 1.0
        y[i0:i0+len(a)] = a * g
        lap.append({"id": lid, "tts": tts, "mulai": round(s,3), "akhir_lama": round(lines[j]["end"],3), "akhir_baru": round(akhir,3), "gain": round(g,3)})
    w = wave.open(D + "/narasi.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(y, -1, 1)*32767).astype(np.int16).tobytes()); w.close()
    json.dump(lap, open(D + "/rev/ganti-baris.json", "w"), ensure_ascii=False, indent=1)
    for l in lap if mode == "sisip" else lap[:0]: print(l)
    print("ok", mode, len(lap), "baris; puncak", round(float(np.abs(y).max()),3))
asyncio.run(main())
