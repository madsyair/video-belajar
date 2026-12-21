"""Uji cepat lafal varian ejaan TTS lewat ASR: python3 skrip/panjang/uji_lafal.py "kalimat 1" "kalimat 2" ...
Tiap kalimat di-TTS (suara kanal, RATE bawaan -3%), lalu didengar ulang Whisper. Pilih ejaan yang ASR-nya cocok."""
import asyncio, os, sys, subprocess, soundfile as sf, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import konfig as K
PROXY = K.siapkan_proxy()
import edge_tts
rec = K.pengenal_asr()
V = sys.argv[1:] or ["Kata itu algorizmus.", "Kata itu algorismus, dengan huruf s."]
async def tts(t, p):
    c = edge_tts.Communicate(t, K.SUARA, rate=os.environ.get("RATE", "-3%"), proxy=PROXY); await c.save(p)
for i, t in enumerate(V):
    asyncio.run(tts(t, f"/tmp/u{i}.mp3"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"/tmp/u{i}.mp3", "-ar", "16000", "-ac", "1", f"/tmp/u{i}.wav"])
    x, sr = sf.read(f"/tmp/u{i}.wav"); st = rec.create_stream(); st.accept_waveform(sr, x.astype(np.float32)); rec.decode_stream(st)
    print(f"{t!r:50} -> {st.result.text}")
