"""Ukur lafal huruf ejaan Indonesia dari tts/meta.json (uji Des 2026): EP=epNNN python3 skrip/ukur_huruf_id.py
Suara id-ID-ArdiNeural membaca "be", "ce", "de", "pe", "B," dan "D," mendekati "bi/pi/di" (F1 ~200-300, F2 ~2400-2550), jadi ditulis "beh, ceh, deh, peh,".
Patokan vokal e (é/è) bukan i: F1 380-720 Hz dan F2 >= 1900 Hz. Jendela: er/es/eh 10-50%, huruf berawal konsonan 40-80% bagian bersuara."""
import json, os, re, sys, subprocess, numpy as np, parselmouth
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import konfig as K
EP, D = K.folder_ep()
JEND = {"er": (.1, .5), "es": (.1, .5), "eh": (.1, .5), "beh": (.4, .8), "ceh": (.4, .8), "peh": (.4, .8), "deh": (.4, .8), "yeh": (.4, .8), "ye": (.4, .8), "e": (.4, .8)}
meta = json.load(open(D + "/tts/meta.json")); hasil = []
for m in meta:
    for w in m["words"]:
        k = re.sub(r"[^\w]", "", w["w"]).lower()
        if k not in JEND: continue
        a0, a1 = JEND[k]
        wav = m["file"].replace(".mp3", ".wav")
        subprocess.run(["ffmpeg","-v","quiet","-y","-i",m["file"],"-ac","1","-ar","22050",wav])
        s = parselmouth.Sound(wav); seg = s.extract_part(max(0, w["t"]), min(s.duration, w["t"] + max(w["d"], 0.12) + 0.05))
        p = seg.to_pitch(0.005, 70, 250); f = seg.to_formant_burg(0.005, 5, 5000)
        ts = [x for x in p.xs() if p.get_value_at_time(x) == p.get_value_at_time(x) and p.get_value_at_time(x) > 0]
        if not ts: hasil.append({"id": f'{m["seg"]}_{m["i"]:02d}', "kata": w["w"], "catatan": "tidak bersuara", "lulus": False}); continue
        n = len(ts); mid = ts[int(n*a0):int(n*a1)+1]
        F1 = int(np.nanmedian([f.get_value_at_time(1, x) for x in mid])); F2 = int(np.nanmedian([f.get_value_at_time(2, x) for x in mid]))
        hasil.append({"id": f'{m["seg"]}_{m["i"]:02d}', "kata": w["w"], "tts": m["tts"], "F1": F1, "F2": F2, "lulus": 380 <= F1 <= 720 and F2 >= 1900})
os.makedirs(D + "/rev", exist_ok=True); json.dump(hasil, open(D + "/rev/lafal-huruf-id.json", "w"), indent=1, ensure_ascii=False)
for h in hasil: print(h)
print("LULUS" if hasil and all(h["lulus"] for h in hasil) else ("TIDAK ADA HURUF" if not hasil else "PERIKSA"))
