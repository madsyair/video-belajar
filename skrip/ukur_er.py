"""Ukur lafal huruf R ("er", lafal baku Indonesia) dari tts/meta.json: EP=epNNN python3 skrip/ukur_er.py
Jendela 10-50% bagian bersuara (vokal sebelum r). Patokan /ɛ/: F1 450-700 Hz, F2 >= 1850 Hz.
Pembanding uji Des 2026: "ar" F1 ~850 F2 ~1650; "er" dalam frasa tanpa koma cenderung tereduksi (F2 ~1650-1800), jadi ditulis "er,"."""
import json, os, sys, subprocess, re, numpy as np, parselmouth
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import konfig as K
EP, D = K.folder_ep()
meta = json.load(open(D + "/tts/meta.json")); hasil = []
for m in meta:
    for w in m["words"]:
        if re.sub(r"[^\w]", "", w["w"]).lower() != "er": continue
        wav = m["file"].replace(".mp3", ".wav")
        subprocess.run(["ffmpeg","-v","quiet","-y","-i",m["file"],"-ac","1","-ar","22050",wav])
        s = parselmouth.Sound(wav); seg = s.extract_part(max(0, w["t"]), min(s.duration, w["t"] + max(w["d"], 0.12) + 0.05))
        p = seg.to_pitch(0.005, 70, 250); f = seg.to_formant_burg(0.005, 5, 5000)
        ts = [x for x in p.xs() if p.get_value_at_time(x) == p.get_value_at_time(x) and p.get_value_at_time(x) > 0]
        n = len(ts); mid = ts[int(n*.1):int(n*.5)+1]
        F1 = int(np.nanmedian([f.get_value_at_time(1, x) for x in mid])); F2 = int(np.nanmedian([f.get_value_at_time(2, x) for x in mid]))
        hasil.append({"id": f'{m["seg"]}_{m["i"]:02d}', "kata": w["w"], "tts": m["tts"], "F1": F1, "F2": F2, "lulus": 450 <= F1 <= 700 and F2 >= 1850})
os.makedirs(D + "/rev", exist_ok=True); json.dump(hasil, open(D + "/rev/lafal-r.json", "w"), indent=1, ensure_ascii=False)
for h in hasil: print(h)
print("LULUS" if hasil and all(h["lulus"] for h in hasil) else "PERIKSA")
