"""TTS edge-tts per kalimat untuk video pendek: EP=epNNN python3 skrip/tts.py [ID_KALIMAT ...]
Membaca SEGMEN dari epNNN/naskah.py (markup {tampil|lafal}); keluaran epNNN/tts/<seg>_<i>.mp3 + meta.json
(berisi WordBoundary untuk takarir karaoke). Dengan argumen ID (mis. S3_02), hanya kalimat itu dan kalimat
yang teks TTS-nya berubah yang dibuat ulang. Bisa juga diimpor (pisah, one) oleh ganti_baris.py."""
import asyncio, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import konfig as K
PROXY = K.siapkan_proxy()
import edge_tts

PAT = re.compile(r"\{([^|}]*)\|([^}]*)\}")


def pisah(k):
    """-> teks layar, teks TTS, daftar (token_layar, jml_token_tts)"""
    disp, tts, peta = [], [], []
    pos = 0
    for m in list(PAT.finditer(k)) + [None]:
        seg = k[pos:m.start()] if m else k[pos:]
        for w in seg.split():
            disp.append(w); tts.append(w); peta.append((w, 1))
        if m is None: break
        a, b = m.group(1).split(), m.group(2).split()
        if len(a) == len(b):
            for x, y in zip(a, b): disp.append(x); tts.append(y); peta.append((x, 1))
        elif len(a) == 1:
            disp.append(a[0]); tts += b; peta.append((a[0], len(b)))
        else:
            raise ValueError(k)
        pos = m.end()
    return " ".join(disp), " ".join(tts), peta


async def one(text, rate, pitch, path):
    c = edge_tts.Communicate(text, K.SUARA, rate=rate, pitch=pitch, proxy=PROXY, boundary="WordBoundary")
    words = []
    with open(path, "wb") as f:
        async for ch in c.stream():
            if ch["type"] == "audio": f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append({"t": ch["offset"]/1e7, "d": ch["duration"]/1e7, "w": ch["text"]})
    return words


async def main(only=None):
    EP, D = K.folder_ep(); sys.path.insert(0, D)
    from naskah import SEGMEN
    OUT = os.path.join(D, "tts"); os.makedirs(OUT, exist_ok=True)
    old = {}
    if only and os.path.exists(f"{OUT}/meta.json"):
        old = {(m["seg"], m["i"]): m for m in json.load(open(f"{OUT}/meta.json"))}
    meta = []
    for sid, rate, pitch, ks in SEGMEN:
        for i, k in enumerate(ks):
            p = f"{OUT}/{sid}_{i:02d}.mp3"
            disp, tts, peta = pisah(k)
            if only and f"{sid}_{i:02d}" not in only and (sid, i) in old and old[(sid,i)]["tts"] == tts:
                meta.append(old[(sid, i)]); continue
            w = None
            for coba in range(4):
                try:
                    w = await one(tts, rate, pitch, p); break
                except Exception as e:
                    print("ulang", sid, i, type(e).__name__, flush=True); await asyncio.sleep(5 * (coba + 1))
            if w is None: raise SystemExit("gagal " + p)
            meta.append({"seg": sid, "i": i, "disp": disp, "tts": tts, "peta": peta, "file": p, "words": w, "rate": rate})
            json.dump(meta, open(f"{OUT}/meta.part.json", "w"), ensure_ascii=False)
    json.dump(meta, open(f"{OUT}/meta.json", "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:] or None))
