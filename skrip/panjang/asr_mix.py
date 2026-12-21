"""Bandingkan ASR versi bermusik dan tanpa musik per segmen: PJ=folder python3 skrip/panjang/asr_mix.py
Butuh PJ/timeline.json, PJ/audio-musik.wav, PJ/audio-tanpa-musik.wav (dari mix.py). Lulus bila versi musik tidak lebih buruk."""
import json, os, sys, subprocess, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from asr import SEG, PJ, wer, norm, dengar
TL = json.load(open(os.path.join(PJ, "timeline.json")))
def seg_wer(path):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-ar", "16000", "-ac", "1", "/tmp/full16.wav"], check=True)
    x, sr = sf.read("/tmp/full16.wav"); x = x.astype(np.float32); out = {}
    for s, (sid, _, scr, tts) in zip(TL["seg"], SEG):
        y = x[int(s["start"] * sr):int((s["start"] + s["dur"]) * sr)]
        out[sid] = wer(norm(tts or scr), norm(dengar(y, sr)))
    return out
a = seg_wer(os.path.join(PJ, "audio-tanpa-musik.wav")); b = seg_wer(os.path.join(PJ, "audio-musik.wav"))
ra = np.mean(list(a.values())); rb = np.mean(list(b.values()))
for k in a: print(k, f"tanpa {a[k]:.3f}  musik {b[k]:.3f}", "LEBIH BURUK" if b[k] > a[k] + 0.02 else "")
print(f"rata-rata WER tanpa musik {ra:.3f}, musik {rb:.3f}", "LULUS" if rb <= ra + 0.005 else "PERIKSA")
