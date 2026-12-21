"""Ukur vokal huruf dalam kalimat (Praat/parselmouth). Pakai: vokal_huruf.py "templat {X}" kata_kunci_index varian...
Cari segmen bersuara terpanjang di jendela kata (WordBoundary), ukur F1/F2 di 40% tengah."""
import asyncio, os, sys, json, numpy as np, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from uji_huruf import tts
import parselmouth
import konfig as K
UJI = os.environ.get("UJI", os.path.join(K.KERJA, "hurufuji")); os.makedirs(UJI, exist_ok=True)
def analisa(mp3, t0, d):
    wav = mp3.replace('.mp3', '.wav'); subprocess.run(["ffmpeg","-v","quiet","-y","-i",mp3,"-ac","1","-ar","22050",wav])
    s = parselmouth.Sound(wav); a, b = max(0, t0-0.03), t0+max(d, 0.12)+0.12
    seg = s.extract_part(a, min(b, s.duration))
    p = seg.to_pitch(time_step=0.005, pitch_floor=70, pitch_ceiling=250); f = seg.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    ts = p.xs(); v = [p.get_value_at_time(t) > 0 if not np.isnan(p.get_value_at_time(t)) else False for t in ts]
    runs, cur = [], []
    for t, ok in zip(ts, v):
        if ok: cur.append(t)
        elif cur: runs.append(cur); cur = []
    if cur: runs.append(cur)
    if not runs: return None
    r = max(runs, key=len); n = len(r); mid = r[int(n*0.3):max(int(n*0.3)+1, int(n*0.7))]
    F1 = np.nanmedian([f.get_value_at_time(1, t) for t in mid]); F2 = np.nanmedian([f.get_value_at_time(2, t) for t in mid])
    return dict(F1=int(F1), F2=int(F2), vokal_s=round((r[-1]-r[0]), 3))
async def main():
    tmpl = sys.argv[1]; out = []
    for i, v in enumerate(sys.argv[2:]):
        txt = tmpl.replace("{X}", v); mp3 = os.path.join(UJI, f"v{i}.mp3"); w = await tts(txt, mp3)
        key = v.strip(",.").split()[0].lower()
        hit = [x for x in w if x[2].strip(",.").lower() == key]
        if not hit: print(json.dumps({"varian": v, "galat": "kata tak ditemukan", "kata": [x[2] for x in w]})); continue
        r = analisa(mp3, hit[0][0], hit[0][1]) or {}
        lab = "é (e)" if r.get("F2", 0) > 1700 else "ə (pepet)" if r.get("F2", 0) < 1550 else "ragu"
        print(json.dumps({"varian": v, "file": mp3, **r, "vokal": lab}, ensure_ascii=False))
asyncio.run(main())
