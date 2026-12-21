"""ASR per baris pada audio video jadi (EP=epNNN, argumen: file mp4)"""
import json, os, sys, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import konfig as K
EP, D = K.folder_ep()
rec = K.pengenal_asr()
raw = subprocess.run(["ffmpeg","-v","quiet","-i",sys.argv[1],"-f","s16le","-ac","1","-ar","16000","-"],capture_output=True).stdout
y = np.frombuffer(raw, np.int16).astype(np.float32)/32768
tl = json.load(open(D + "/timeline.json")); meta = json.load(open(D + "/tts/meta.json"))
out = []
for l, m in zip(tl["lines"], meta):
    a = y[max(0,int((l["start"]-0.15)*16000)):int((l["end"]+0.15)*16000)]
    s = rec.create_stream(); s.accept_waveform(16000, np.concatenate([a, np.zeros(8000,np.float32)])); rec.decode_stream(s)
    out.append({"id": f'{m["seg"]}_{m["i"]:02d}', "tts": m["tts"], "asr": s.result.text.strip()})
json.dump(out, open(D + "/rev/asr.json", "w"), ensure_ascii=False, indent=1)
print("ok", len(out))
