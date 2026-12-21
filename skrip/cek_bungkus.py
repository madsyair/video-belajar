"""Cek video berpembuka: ASR per cue SRT (sudah digeser) pada video jadi -> WER, lalu loudness.
python3 cek_bungkus.py VIDEO SRT"""
import re, sys, subprocess, json, numpy as np, sherpa_onnx, jiwer
M = "/home/user/asr/sherpa-onnx-whisper-small/small-"
rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=M+"encoder.int8.onnx", decoder=M+"decoder.int8.onnx", tokens=M+"tokens.txt", language="id", task="transcribe", num_threads=4)
raw = subprocess.run(["ffmpeg","-v","quiet","-i",sys.argv[1],"-f","s16le","-ac","1","-ar","16000","-"],capture_output=True).stdout
y = np.frombuffer(raw, np.int16).astype(np.float32)/32768
blk = open(sys.argv[2], encoding="utf-8").read().strip().split("\n\n")
def sec(s): h,m,r = s.split(":"); a,b = r.split(","); return int(h)*3600+int(m)*60+int(a)+int(b)/1000
cues = []
for b in blk:
    L = b.split("\n"); a, c = L[1].split(" --> "); cues.append((sec(a), sec(c), " ".join(L[2:])))
# gabung cue per ~8 detik agar konteks cukup
groups, cur = [], []
for c in cues:
    cur.append(c)
    if c[1] - cur[0][0] > 7: groups.append(cur); cur = []
if cur: groups.append(cur)
norm = lambda s: " ".join(re.sub(r"[^\w\s]", " ", s.lower()).split())
ref, hyp = [], []
for g in groups:
    a = y[max(0,int((g[0][0]-0.1)*16000)):int((g[-1][1]+0.2)*16000)]
    s = rec.create_stream(); s.accept_waveform(16000, np.concatenate([a, np.zeros(8000,np.float32)])); rec.decode_stream(s)
    ref.append(norm(" ".join(x[2] for x in g))); hyp.append(norm(s.result.text))
w = jiwer.wer(ref, hyp)
# pembuka: tidak boleh ada suara narasi sebelum 1,2 dtk; cue pertama mulai setelah pembuka
o = subprocess.run(["ffmpeg","-nostats","-i",sys.argv[1],"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1]); tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", o)[-1])
print(json.dumps({"video": sys.argv[1].split("/")[-1], "WER_kasar": round(w*100,1), "cue_pertama_s": cues[0][0], "LUFS": I, "puncak_dB": tp}))
