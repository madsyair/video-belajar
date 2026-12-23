"""Ukur lafal huruf ejaan Indonesia dari tts/meta.json (uji Des 2026): EP=epNNN python3 skrip/ukur_huruf_id.py
Aturan sejak 23 Des 2026: huruf dibaca pendek ("be pe es"), tanpa koma di dalam singkatan. Uji Des 2026: Ardi pernah membaca "be/ce/de/pe" polos mendekati "bi/ci/di/pi" (F1 ~200-300, F2 ~2400-2550), jadi ejaan pendek wajib lolos skrip ini.
Patokan vokal e (é/è) bukan i: F1 >= F1_MIN (bawaan 300, hasil uji 23 Des 2026) dan <= 720 Hz, F2 >= 1900 Hz. Pendek: jeda antarhuruf berurutan <= JEDA_MAKS (0,12 dtk); lama huruf dicatat saja, karena batas kata TTS untuk huruf cepat tidak tepat. Singkatan diukur dengan ukur_singkatan.py.
Jendela: er/es/eh/e 10-50%, huruf berawal konsonan 40-80% bagian bersuara."""
import json, os, re, sys, subprocess, numpy as np, parselmouth
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import konfig as K
EP, D = K.folder_ep()
JEND = {"er": (.1, .5), "es": (.1, .5), "eh": (.1, .5), "e": (.1, .5), "beh": (.4, .8), "ceh": (.4, .8), "peh": (.4, .8), "deh": (.4, .8), "yeh": (.4, .8),
        "b": (.4, .9), "be": (.4, .9), "ce": (.4, .9), "de": (.4, .9), "pe": (.4, .9), "te": (.4, .9), "t": (.4, .9), "d": (.4, .9), "ge": (.4, .9), "we": (.4, .9), "ye": (.4, .9),
        "bé": (.4, .9), "cé": (.4, .9), "dé": (.4, .9), "pé": (.4, .9), "és": (.1, .5)}
F1_MIN = int(os.environ.get("F1_MIN", "300")); JEDA_MAKS = float(os.environ.get("JEDA_MAKS", "0.12"))
meta = json.load(open(D + "/tts/meta.json")); hasil = []
for m in meta:
    sebelum = None
    for w in m["words"]:
        k = re.sub(r"[^\w]", "", w["w"]).lower()
        if k not in JEND: sebelum = None; continue
        jeda = round(w["t"] - (sebelum["t"] + sebelum["d"]), 3) if sebelum else None
        sebelum = w
        a0, a1 = JEND[k]
        wav = m["file"].replace(".mp3", ".wav")
        subprocess.run(["ffmpeg","-v","quiet","-y","-i",m["file"],"-ac","1","-ar","22050",wav])
        s = parselmouth.Sound(wav); seg = s.extract_part(max(0, w["t"]), min(s.duration, w["t"] + max(w["d"], 0.12) + 0.05))
        p = seg.to_pitch(0.005, 70, 250); f = seg.to_formant_burg(0.005, 5, 5000)
        ts = [x for x in p.xs() if p.get_value_at_time(x) == p.get_value_at_time(x) and p.get_value_at_time(x) > 0]
        if not ts: hasil.append({"id": f'{m["seg"]}_{m["i"]:02d}', "kata": w["w"], "catatan": "tidak bersuara", "lulus": False}); continue
        n = len(ts); mid = ts[int(n*a0):int(n*a1)+1]
        F1 = int(np.nanmedian([f.get_value_at_time(1, x) for x in mid])); F2 = int(np.nanmedian([f.get_value_at_time(2, x) for x in mid]))
        vokal = F1_MIN <= F1 <= 720 and F2 >= 1900; pendek = jeda is None or jeda <= JEDA_MAKS
        hasil.append({"id": f'{m["seg"]}_{m["i"]:02d}', "kata": w["w"], "tts": m["tts"], "F1": F1, "F2": F2, "lama": round(w["d"], 3), "jeda_sebelum": jeda, "vokal_lulus": vokal, "pendek_lulus": pendek, "lulus": vokal and pendek})
os.makedirs(D + "/rev", exist_ok=True); json.dump(hasil, open(D + "/rev/lafal-huruf-id.json", "w"), indent=1, ensure_ascii=False)
for h in hasil: print(h)
print("LULUS" if hasil and all(h["lulus"] for h in hasil) else ("TIDAK ADA HURUF" if not hasil else "PERIKSA"))
