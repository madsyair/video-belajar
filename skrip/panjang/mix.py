"""Campur narasi + musik video panjang: PJ=folder python3 skrip/panjang/mix.py [UNDER_LU]
Musik diulang (silang 3 dtk), turun 7 dB saat narasi, UNDER LU (bawaan 12) di bawah suara; keluaran
PJ/audio-musik.wav dan PJ/audio-tanpa-musik.wav (-14 LUFS). Trek: PJ/aset/trek.mp3 bila ada, selain itu trek_musik kanal.json."""
import json, os, subprocess, re, numpy as np, soundfile as sf, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import konfig as K
PJ = K.folder_panjang(); sys.path.insert(0, PJ)
S=PJ+"/"; SR=48000
TREK = S+"aset/trek.mp3" if os.path.exists(S+"aset/trek.mp3") else K.MUSIK
TL=json.load(open(S+"timeline.json"))
UNDER=float(sys.argv[1]) if len(sys.argv)>1 else 12.0
def lufs(path):
    r=subprocess.run(["ffmpeg","-nostats","-i",path,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr
    I=float(re.findall(r"I:\s+(-?[\d.]+) LUFS",r)[-1]); tp=re.findall(r"Peak:\s+(-?[\d.]+) dBFS",r); return I,(float(tp[-1]) if tp else None)
def loudnorm(inp,out,extra=[]):
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",inp,"-af","loudnorm=I=-14:TP=-1.5:LRA=11:linear=true","-ar","48000"]+extra+[out],check=True)
v,_=sf.read(S+"voice.wav"); L=len(v)
# musik: ulang dengan silang 3 detik
subprocess.run(["ffmpeg","-y","-loglevel","error","-i",TREK,"-ar","48000","-ac","2","/tmp/m.wav"],check=True)
m,_=sf.read("/tmp/m.wav"); xf=3*SR
out=m.copy()
while len(out)<L+SR:
    ramp=np.linspace(0,1,xf)[:,None]
    out=np.concatenate([out[:-xf], out[-xf:]*(1-ramp)+m[:xf]*ramp, m[xf:]])
m=out[:L]
# selubung: masuk 1 dtk, keluar 3 dtk, turun 7 dB saat narasi (60 ms sebelum kata, naik 0,15 dtk di jeda)
g=np.ones(L)
speech=np.zeros(L,bool)
for s in TL["seg"]:
    for w in s["words"]:
        a=int((w["t"]-0.06)*SR); b=int((w["t"]+w["d"]+0.15)*SR); speech[max(0,a):min(L,b)]=True
duck=np.where(speech,10**(-7/20),1.0)
k=int(0.06*SR); duck=np.convolve(duck,np.ones(k)/k,mode="same")
g*=duck
fi=SR; g[:fi]*=np.linspace(0,1,fi); fo=3*SR; g[-fo:]*=np.linspace(1,0,fo)
# kalibrasi: musik (tanpa duck) UNDER LU di bawah suara
sf.write("/tmp/v.wav",v,SR); sf.write("/tmp/mraw.wav",m,SR)
Iv,_=lufs("/tmp/v.wav"); Im,_=lufs("/tmp/mraw.wav")
gain=10**((Iv-UNDER-Im)/20)
mm=m*gain*g[:,None]
mix=np.stack([v,v],1)+mm
sf.write("/tmp/mix.wav",mix,SR); sf.write("/tmp/voice2.wav",np.stack([v,v],1),SR)
loudnorm("/tmp/mix.wav",S+"audio-musik.wav"); loudnorm("/tmp/voice2.wav",S+"audio-tanpa-musik.wav")
# gerbang: selisih suara vs musik di 0,4 dtk awal tiap kalimat
mins=[]
for s in TL["seg"]:
    for sb in s["subs"]:
        a=int(sb["t0"]*SR); b=a+int(0.4*SR)
        rv=np.sqrt(np.mean(v[a:b]**2)+1e-12); rm=np.sqrt(np.mean(mm[a:b]**2)+1e-12)
        mins.append(20*np.log10(rv/rm))
print(f"musik {UNDER} LU di bawah suara; selisih awal kalimat min {min(mins):.1f} dB, median {np.median(mins):.1f} dB")
for f in ["audio-musik.wav","audio-tanpa-musik.wav"]:
    print(f, "LUFS/TP", lufs(S+f))
