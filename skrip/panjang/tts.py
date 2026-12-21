"""TTS per segmen video panjang: PJ=folder python3 skrip/panjang/tts.py [ID_SEGMEN ...]
Membaca SEG dari PJ/naskah.py: (id, adegan, teks_layar, teks_tts_atau_None). Keluaran PJ/audio/<id>.mp3/.wav/.json."""
import asyncio, json, os, re, sys, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import konfig as K
PJ = K.folder_panjang(); sys.path.insert(0, PJ)
PROXY = K.siapkan_proxy()
import edge_tts
from naskah import SEG
OUT = os.path.join(PJ, "audio"); os.makedirs(OUT, exist_ok=True)
VOICE = K.SUARA; RATE = os.environ.get("RATE", "-3%")
only = sys.argv[1:]
async def one(sid, text):
    c = edge_tts.Communicate(text, VOICE, rate=RATE, boundary="WordBoundary", proxy=PROXY)
    words = []; mp3 = open(f"{OUT}/{sid}.mp3", "wb")
    async for ch in c.stream():
        if ch["type"] == "audio": mp3.write(ch["data"])
        elif ch["type"] == "WordBoundary":
            words.append(dict(t=ch["offset"]/1e7, d=ch["duration"]/1e7, w=ch["text"]))
    mp3.close()
    json.dump(words, open(f"{OUT}/{sid}.json", "w"), ensure_ascii=False)
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"{OUT}/{sid}.mp3","-ar","48000","-ac","1",f"{OUT}/{sid}.wav"], check=True)
async def main():
    for sid, _, s, t in SEG:
        if only and sid not in only: continue
        await one(sid, t or s)
        print(sid, "ok", flush=True)
asyncio.run(main())
