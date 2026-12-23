"""Gerbang lafal singkatan (aturan 23 Des 2026: setiap singkatan dieja huruf demi huruf, pendek, tanpa koma di dalam).
Pakai: python3 skrip/ukur_singkatan.py BPS "B pe es" [IHK "i ha ka,"] ...   (atau SINGKATAN=berkas.json berisi [[singkatan, ejaan], ...])
Tiap pasangan disintesis dalam tiga kalimat (tengah, awal, akhir) pada tempo +0% dan +5% (RATES), lalu diukur:
- bunyi i: label per bingkai 10 ms (i: F1 < 300 & F2 > 2200; e: F1 300-720 & F2 >= 1900; a: F1 >= 600 & F2 < 1900), 30 ms di tiap ujung dibuang.
  Untuk singkatan yang hurufnya tidak memuat I/Q, deretan i >= I_MAKS (0,05 dtk) = gagal ("bi" untuk "be"). Urutan vokal padat dicatat sebagai info.
- rentang singkatan <= RENTANG_PER_HURUF (0,30 dtk) x jumlah huruf; jeda tak bersuara terpanjang di dalam <= JEDA_MAKS (0,12 dtk).
Hasil uji 23 Des 2026 (id-ID-ArdiNeural, +0%/+5%, tiga posisi kalimat): ejaan pendek tanpa koma 0,50-0,88 dtk untuk 3-4 huruf, jeda dalam 0,03-0,09 dtk;
ejaan lama "beh, peh, es" 1,62-1,85 dtk, jeda dalam 0,43-0,49 dtk. "be pe es": B terdengar "bi" (i 50-70 ms, F1 ~240, F2 ~2400) di semua posisi; "B pe es" lulus.
- bila sherpa-onnx dan model Whisper ada (VB_ASR=folder model), hasil ASR dicatat (huruf singkatan harus muncul berurutan).
Hasil: rev/lafal-singkatan.json di VB_KERJA (atau EP), cetak LULUS/PERIKSA."""
import asyncio, json, os, re, subprocess, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import konfig as K
PROXY = K.siapkan_proxy()
import edge_tts, parselmouth
VOKAL = {**{c: "e" for c in "BCDEFGJLMNPRSTVWXYZ"}, **{c: "a" for c in "AHK"}, "I": "i", "Q": "i"}
RPH = float(os.environ.get("RENTANG_PER_HURUF", "0.30")); IMAKS = float(os.environ.get("I_MAKS", "0.05")); JEDA = float(os.environ.get("JEDA_MAKS", "0.12"))
KAL = [("Menurut data {X}, angkanya naik.", "tengah"), ("{X} merilis angka itu setiap bulan.", "awal"), ("Angka ini dihitung oleh {X}.", "akhir")]
def lab(F1, F2):
    if F1 != F1 or F2 != F2: return "?"
    if F1 < 300 and F2 > 2200: return "i"
    if 300 <= F1 <= 720 and F2 >= 1900: return "e"
    if F1 >= 600 and F2 < 1900: return "a"
    return "?"
def padat(s, minrun=3):
    runs = []
    for c in s:
        if runs and runs[-1][0] == c: runs[-1][1] += 1
        else: runs.append([c, 1])
    out = []
    for c, n in runs:
        if c in "iea" and n >= minrun and not (out and out[-1] == c): out.append(c)
    return "".join(out)
def harap(singkatan):
    out = []
    for c in singkatan.upper():
        v = VOKAL.get(c)
        if v and not (out and out[-1] == v): out.append(v)
    return "".join(out)
async def tts(text, path, rate):
    for k in range(6):
        try:
            c = edge_tts.Communicate(text, K.SUARA, rate=rate, proxy=PROXY, boundary="WordBoundary"); w = []
            with open(path, "wb") as f:
                async for ch in c.stream():
                    if ch["type"] == "audio": f.write(ch["data"])
                    elif ch["type"] == "WordBoundary": w.append((ch["offset"]/1e7, ch["duration"]/1e7, ch["text"]))
            return w
        except Exception as e: await asyncio.sleep(4 + 4*k)
    raise SystemExit("gagal TTS")
def rentang(w, ejaan):
    tok = [t.strip(",.").lower() for t in re.split(r"[\s-]+", ejaan) if t.strip(",.")]
    words = [(a, d, re.sub(r"[^\w]", "", x).lower()) for a, d, x in w]
    for i in range(len(words)):
        j, k = i, 0; parts = []
        while j < len(words) and k < len(tok):
            sub = [s for s in re.split(r"-", words[j][2]) if s] or [words[j][2]]
            if words[j][2] == tok[k] or words[j][2] == "".join(tok[k:k+len(sub)]):
                parts.append(words[j]); k += 1 if words[j][2] == tok[k] else len(sub); j += 1
            else: break
        if k == len(tok) and parts: return parts[0][0], parts[-1][0] + parts[-1][1]
    return None
ASR = None
def asr(path):
    global ASR
    d = os.environ.get("VB_ASR")
    if not d: return None
    try:
        import sherpa_onnx
        if ASR is None:
            g = lambda p: os.path.join(d, [x for x in os.listdir(d) if p in x][0])
            ASR = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=g("encoder.int8"), decoder=g("decoder.int8"), tokens=g("tokens"), language="id", task="transcribe")
        raw = subprocess.run(["ffmpeg","-v","quiet","-i",path,"-f","s16le","-ac","1","-ar","16000","-"], capture_output=True).stdout
        s = ASR.create_stream(); s.accept_waveform(16000, np.frombuffer(raw, np.int16).astype(np.float32)/32768); ASR.decode_stream(s); return s.result.text.strip()
    except Exception as e: return f"(ASR gagal: {type(e).__name__})"
async def main():
    pas = json.load(open(os.environ["SINGKATAN"])) if os.environ.get("SINGKATAN") else list(zip(sys.argv[1::2], sys.argv[2::2]))
    out = os.path.join(K.KERJA, os.environ.get("EP", ""), "rev"); os.makedirs(out, exist_ok=True); uji = os.path.join(out, "singkatan-uji"); os.makedirs(uji, exist_ok=True)
    hasil = []
    for sk, ej in pas:
        for kal, posisi in KAL:
            for rate in os.environ.get("RATES", "+0%,+5%").split(","):
                txt = kal.replace("{X}", ej); nama = re.sub(r"[^\w]+", "_", ej).strip("_"); mp3 = os.path.join(uji, f"{sk}-{nama}-{posisi}-{rate.strip('%+-')}.mp3"); bj = mp3[:-4] + ".json"
                if os.path.exists(bj) and os.path.exists(mp3): w = json.load(open(bj))
                else: w = await tts(txt, mp3, rate); json.dump(w, open(bj, "w"))
                wav = mp3[:-4] + ".wav"; subprocess.run(["ffmpeg","-v","quiet","-y","-i",mp3,"-ac","1","-ar","22050",wav])
                r = rentang(w, ej); rec = dict(singkatan=sk, ejaan=ej, posisi=posisi, rate=rate, kalimat=txt)
                if not r: rec.update(lulus=False, catatan="batas kata tidak ditemukan"); hasil.append(rec); continue
                t0, t1 = r; s = parselmouth.Sound(wav); p = s.to_pitch(0.005, 70, 250); f = s.to_formant_burg(0.005, 5, 5000)
                seq = "".join((lab(f.get_value_at_time(1, x), f.get_value_at_time(2, x)) if (lambda h: h == h and h > 0)(p.get_value_at_time(x)) else "-") for x in np.arange(t0 + 0.03, t1 - 0.03, 0.01))
                jeda = max([len(m) for m in re.findall(r"-+", seq.strip("-"))] or [0]) * 0.01
                ob, ex = padat(seq), harap(sk); n = sum(c.isalpha() for c in sk)
                irun = max([len(m) for m in re.findall(r"i+", seq)] or [0]) * 0.01
                vok = True if re.search("[IQ]", sk.upper()) else irun < IMAKS; pendek = (t1 - t0) <= RPH * n and jeda <= JEDA
                rec.update(rentang=round(t1 - t0, 3), batas=round(RPH * n, 2), jeda_terpanjang=round(jeda, 2), vokal=ob, vokal_harapan=ex, i_terpanjang=round(irun, 2), vokal_lulus=vok, pendek_lulus=pendek, asr=asr(mp3), lulus=vok and pendek)
                hasil.append(rec); print(json.dumps(rec, ensure_ascii=False))
    json.dump(hasil, open(os.path.join(out, "lafal-singkatan.json"), "w"), ensure_ascii=False, indent=1)
    print("LULUS" if hasil and all(h["lulus"] for h in hasil) else "PERIKSA")
asyncio.run(main())
