"""ASR per baris pada audio video jadi (EP=epNNN, argumen: file mp4)"""
import json, os, sys, subprocess, numpy as np, sherpa_onnx
EP = os.environ["EP"]; D = f"/home/user/kosta/{EP}"
M = "/home/user/asr/sherpa-onnx-whisper-small/small-"
rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=M+"encoder.int8.onnx", decoder=M+"decoder.int8.onnx", tokens=M+"tokens.txt", language="id", task="transcribe", num_threads=4)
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
