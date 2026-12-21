"""Uji lafal huruf tunggal: TTS kalimat pendek, ambil kata huruf lewat WordBoundary, ukur formant vokal (LPC).
/e/ (é, huruf baku Indonesia: be, ce, de) punya F2 tinggi (~1900-2300 Hz pria); /ə/ (pepet) F2 ~1300-1600 Hz.
python3 uji_huruf.py "kalimat dengan {X}" varian1 varian2 ..."""
import asyncio, os, sys, json, subprocess, numpy as np, certifi
certifi.where = lambda: os.path.expanduser('~/.ccr/ca-bundle.crt')
import edge_tts
PROXY = os.environ.get("HTTPS_PROXY")
async def tts(text, path):
    for k in range(6):
        try: return await _tts(text, path)
        except Exception as e: print("ulang", k, type(e).__name__, file=sys.stderr); await asyncio.sleep(4+4*k)
    raise SystemExit("gagal TTS")
async def _tts(text, path):
    c = edge_tts.Communicate(text, "id-ID-ArdiNeural", rate=os.environ.get("RATE","+0%"), proxy=PROXY, boundary="WordBoundary"); w = []
    with open(path, "wb") as f:
        async for ch in c.stream():
            if ch["type"] == "audio": f.write(ch["data"])
            elif ch["type"] == "WordBoundary": w.append((ch["offset"]/1e7, ch["duration"]/1e7, ch["text"]))
    return w
def load(p, sr=16000):
    raw = subprocess.run(["ffmpeg","-v","quiet","-i",p,"-f","s16le","-ac","1","-ar",str(sr),"-"],capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float64)/32768
def formants(x, sr=16000, order=12):
    x = x * np.hamming(len(x)); x = np.append(x[0], x[1:] - 0.63 * x[:-1])
    r = np.correlate(x, x, "full")[len(x)-1:len(x)+order]
    # Levinson-Durbin
    a = np.zeros(order+1); a[0] = 1; e = r[0]
    for i in range(1, order+1):
        k = -(r[i] + np.dot(a[1:i], r[i-1:0:-1])) / e
        a[1:i] = a[1:i] + k * a[i-1:0:-1]; a[i] = k; e *= 1 - k*k
    roots = [z for z in np.roots(a) if np.imag(z) >= 0.01]
    f = sorted(np.angle(roots) * sr / (2*np.pi)); bw = [-0.5*sr/np.pi*np.log(abs(z)) for z in roots]
    return [round(v) for v, b in sorted(zip(np.angle(roots)*sr/(2*np.pi), bw)) if v > 200 and b < 400][:3]
async def main():
    tmpl = sys.argv[1]
    for v in sys.argv[2:]:
        txt = tmpl.replace("{X}", v); p = f"/tmp/uh_{abs(hash(v))}.mp3"; w = await tts(txt, p); y = load(p)
        key = v.strip(",.").split()[0].lower()
        hit = [x for x in w if x[2].strip(",.").lower() == key]
        if not hit: print(v, "kata tidak ditemukan", w); continue
        t0, d, _ = hit[0]; a, b = int((t0 + d*0.45)*16000), int((t0 + d*0.85)*16000)
        fs = [formants(y[i:i+400]) for i in range(a, max(a+1, b-400), 160)]
        F1 = np.median([f[0] for f in fs if len(f) > 1]); F2 = np.median([f[1] for f in fs if len(f) > 1])
        print(json.dumps({"varian": v, "durasi_kata_s": round(d,3), "F1": int(F1), "F2": int(F2), "vokal": "e (é)" if F2 > 1750 else "ə (pepet)?"}))
if __name__ == "__main__": asyncio.run(main())
