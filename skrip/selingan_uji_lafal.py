import asyncio, os, edge_tts, subprocess, sherpa_onnx, soundfile as sf, numpy as np
M="/home/user/models/sherpa-onnx-whisper-small/"
rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=M+"small-encoder.int8.onnx", decoder=M+"small-decoder.int8.onnx", tokens=M+"small-tokens.txt", language="id", task="transcribe")
V=["Kata itu algorizmus.","Kata itu algorismus, dengan huruf s.","Disebut al gorismus.","Disebut algorismuss.","Disebut alghorismus.","Naskah asli buku itu, yang berbahasa Arab, sudah hilang."]
async def tts(t,p):
    c=edge_tts.Communicate(t,"id-ID-ArdiNeural",rate="-3%",proxy=os.environ.get("HTTPS_PROXY")); await c.save(p)
for i,t in enumerate(V):
    asyncio.run(tts(t,f"/tmp/u{i}.mp3"))
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"/tmp/u{i}.mp3","-ar","16000","-ac","1",f"/tmp/u{i}.wav"])
    x,sr=sf.read(f"/tmp/u{i}.wav"); st=rec.create_stream(); st.accept_waveform(sr,x.astype(np.float32)); rec.decode_stream(st)
    print(f"{t!r:50} -> {st.result.text}")
