"""Rakit narasi.wav + timeline.json dari potongan TTS: EP=epNNN python3 skrip/rakit_audio.py
Jeda: 0,25 awal, 0,45 antarsegmen, 0,34 setelah tanya, 0,20 antarkalimat; JEDA di naskah.py menimpa per kalimat; PAD_AKHIR."""
import json, subprocess, numpy as np, wave, re, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import konfig as K
EP, D = K.folder_ep(); sys.path.insert(0, D)
import naskah
JEDA = getattr(naskah, "JEDA", {})
SR = 48000
meta = json.load(open(""+D+"/tts/meta.json"))
def load(p):
    raw = subprocess.run(["ffmpeg","-v","quiet","-i",p,"-f","s16le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32)/32768
norm = lambda s: re.sub(r"[^\w]", "", s.lower())
def waktu_layar(m, offset):
    """petakan WordBoundary (kata TTS) ke token layar"""
    ttoks = m["tts"].split()
    wb = m["words"]
    # tiap token TTS -> indeks boundary (pencocokan berurutan per karakter)
    tt = []
    j = 0
    for tok in ttoks:
        nt = norm(tok)
        k = j
        while k < len(wb) and norm(wb[k]["w"]) == "" : k += 1
        if k < len(wb) and (norm(wb[k]["w"]) == nt or nt.startswith(norm(wb[k]["w"])) or norm(wb[k]["w"]).startswith(nt)):
            tt.append((wb[k]["t"], wb[k]["t"] + wb[k]["d"]))
            # boundary bisa memuat lebih dari satu token (mis. tanda hubung): maju bila habis
            j = k + 1
        else:
            tt.append(None)
    # isi yang kosong dengan interpolasi
    for i, v in enumerate(tt):
        if v is None:
            prev = next((tt[x][1] for x in range(i-1, -1, -1) if tt[x]), wb[0]["t"] if wb else 0)
            nxt = next((tt[x][0] for x in range(i+1, len(tt)) if tt[x]), prev + 0.4)
            tt[i] = (prev, max(prev + 0.05, nxt))
    out, ti = [], 0
    for tokd, n in m["peta"]:
        seg = tt[ti:ti+n]; ti += n
        out.append({"t": offset + seg[0][0], "d": seg[-1][1] - seg[0][0], "w": tokd})
    return out
out = []; t = 0.0; timeline = []; prev = None
for m in meta:
    a = load(m["file"])
    idx = np.where(np.abs(a) > 0.01)[0]
    s0 = max(0, idx[0]-int(0.03*SR)); s1 = min(len(a), idx[-1]+int(0.08*SR))
    a = a[s0:s1]
    if prev is None: gap = 0.25
    elif m["seg"] != prev["seg"]: gap = 0.45
    elif prev["disp"].endswith("?"): gap = 0.34
    elif prev["disp"] in JEDA: gap = JEDA[prev["disp"]]
    else: gap = 0.20
    out.append(np.zeros(int(gap*SR), np.float32)); t += gap
    start = t
    timeline.append({"seg": m["seg"], "text": m["disp"], "start": start, "end": start + len(a)/SR,
                     "words": waktu_layar(m, start - s0/SR)})
    out.append(a); t += len(a)/SR; prev = m
PAD = float(os.environ.get("PAD_AKHIR", "0.9")); out.append(np.zeros(int(PAD*SR), np.float32)); t += PAD
y = np.concatenate(out)
w = wave.open(""+D+"/narasi.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes()); w.close()
json.dump({"dur": t, "lines": timeline}, open(""+D+"/timeline.json","w"), ensure_ascii=False, indent=1)
print("durasi", round(t,2))
for s in sorted(set(l["seg"] for l in timeline)):
    ls=[l for l in timeline if l["seg"]==s]; print(s, round(ls[0]["start"],1), round(ls[-1]["end"],1))
