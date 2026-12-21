import asyncio, json, os, re, sys, subprocess, edge_tts
sys.path.insert(0, os.path.dirname(__file__))
from naskah import SEG
OUT = "/home/user/s02/audio"; os.makedirs(OUT, exist_ok=True)
VOICE = "id-ID-ArdiNeural"; RATE = os.environ.get("RATE", "-3%")
only = sys.argv[1:]
async def one(sid, text):
    c = edge_tts.Communicate(text, VOICE, rate=RATE, boundary="WordBoundary", proxy=os.environ.get("HTTPS_PROXY"))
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
