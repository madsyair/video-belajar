"""Rakit narasi video panjang: PJ=folder python3 skrip/panjang/timeline.py -> PJ/voice.wav + PJ/timeline.json
Jeda: INTRO 0,4, antarsegmen 0,7, OUTRO 1,5 dtk. Takarir per kalimat diselaraskan ke WordBoundary bila jumlah kalimat cocok."""
import json, re, os, sys, subprocess, numpy as np, soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import konfig as K
PJ = K.folder_panjang(); sys.path.insert(0, PJ)
from naskah import SEG
A=os.path.join(PJ, "audio"); SR=48000
INTRO=0.4; GAP=0.7; OUTRO=1.5
def sentences(t):
    parts=re.split(r'(?<=[.?!:])\s+', t.strip()); return [p for p in parts if p]
def ntok(s): return len(s.split())
tl=[]; t=INTRO; voice=[np.zeros(int(INTRO*SR))]
for sid,scene,scr,tts in SEG:
    tts=tts or scr
    x,sr=sf.read(f"{A}/{sid}.wav"); assert sr==SR
    words=json.load(open(f"{A}/{sid}.json"))
    ss, ts = sentences(scr), sentences(tts)
    subs=[]
    if len(ss)==len(ts):
        k=0
        for s_scr,s_tts in zip(ss,ts):
            n=max(1,len([w for w in s_tts.split() if re.search(r'\w', w)]))
            # cari kata-kata TTS berurutan (WordBoundary tanpa tanda baca)
            w0=min(k,len(words)-1); w1=min(k+n-1,len(words)-1)
            subs.append(dict(text=s_scr, t0=words[w0]["t"], t1=words[w1]["t"]+words[w1]["d"]))
            k+=n
        ok = abs(k-len(words))<=3
    else: ok=False
    if not ok:
        dur=len(x)/SR; tot=sum(len(s) for s in ss); c=0; subs=[]
        for s_scr in ss:
            subs.append(dict(text=s_scr, t0=dur*c/tot, t1=dur*(c+len(s_scr))/tot)); c+=len(s_scr)
    tl.append(dict(sid=sid, scene=scene, start=t, dur=len(x)/SR, subs=[dict(text=s["text"], t0=t+s["t0"], t1=t+s["t1"]) for s in subs], aligned=ok,
                   words=[dict(t=t+w["t"], d=w["d"], w=w["w"]) for w in words]))
    voice.append(x); t+=len(x)/SR
    voice.append(np.zeros(int(GAP*SR))); t+=GAP
voice.append(np.zeros(int(OUTRO*SR))); t+=OUTRO
v=np.concatenate(voice)
sf.write(os.path.join(PJ, "voice.wav"), v, SR)
json.dump(dict(total=len(v)/SR, intro=INTRO, outro=OUTRO, seg=tl), open(os.path.join(PJ, "timeline.json"),"w"), ensure_ascii=False, indent=1)
for s in tl: print(s["sid"], s["scene"], round(s["start"],2), round(s["dur"],2), "align" if s["aligned"] else "PROPORSIONAL", len(s["subs"]))
print("total", round(len(v)/SR,2))
