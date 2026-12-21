import json, sys, numpy as np, soundfile as sf, subprocess
sys.argv=[sys.argv[0],"__none__"]  # cegah asr.py menjalankan semua segmen
exec(open("asr.py").read().split("only=sys.argv[1:]")[0])
TL=json.load(open("/home/user/s02/timeline.json")); S="/home/user/s02/"
def seg_wer(path):
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",path,"-ar","16000","-ac","1","/tmp/full16.wav"],check=True)
    x,sr=sf.read("/tmp/full16.wav"); x=x.astype(np.float32); out={}
    for s,(sid,_,scr,tts) in zip(TL["seg"],SEG):
        y=x[int(s["start"]*sr):int((s["start"]+s["dur"])*sr)]
        cuts=[0]
        while len(y)-cuts[-1]>sr*26:
            a=cuts[-1]+sr*16; b=cuts[-1]+sr*25; win=int(sr*0.05)
            e=[np.mean(y[i:i+win]**2) for i in range(a,b,win)]; cuts.append(a+int(np.argmin(e))*win+win//2)
        cuts.append(len(y)); hyp=[]
        for k0,k1 in zip(cuts[:-1],cuts[1:]):
            st=rec.create_stream(); st.accept_waveform(sr,y[k0:k1]); rec.decode_stream(st); hyp.append(st.result.text)
        out[sid]=wer(norm(tts or scr),norm(" ".join(hyp)))
    return out
a=seg_wer(S+"audio-tanpa-musik.wav"); b=seg_wer(S+"audio-musik.wav")
ra=np.mean(list(a.values())); rb=np.mean(list(b.values()))
for k in a: print(k, f"tanpa {a[k]:.3f}  musik {b[k]:.3f}", "LEBIH BURUK" if b[k]>a[k]+0.02 else "")
print(f"rata-rata WER tanpa musik {ra:.3f}, musik {rb:.3f}")
