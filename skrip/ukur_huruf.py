"""Ukur vokal kata huruf di kalimat nyata (pakai batas kata TTS persis, seperti timeline). 
ukur_huruf.py "templat {X}" kunci varian..."""
import asyncio, os, sys, json, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from uji_huruf import tts
import parselmouth
import konfig as K
UJI = os.environ.get("UJI", os.path.join(K.KERJA, "hurufuji")); os.makedirs(UJI, exist_ok=True)
def ukur(wav, t, d):
    s=parselmouth.Sound(wav); seg=s.extract_part(t, min(t+d, s.duration)); f=seg.to_formant_burg(0.005,5,5000); p=seg.to_pitch(0.005,70,250)
    ts=[x for x in p.xs() if p.get_value_at_time(x)==p.get_value_at_time(x) and p.get_value_at_time(x)>0]
    if not ts: return {}
    n=len(ts); mid=ts[int(n*.4):int(n*.8)+1]; F=[(f.get_value_at_time(1,x),f.get_value_at_time(2,x)) for x in mid]
    return dict(F1=int(np.nanmedian([a for a,b in F])), F2=int(np.nanmedian([b for a,b in F])), bersuara_s=round(ts[-1]-ts[0],3))
async def main():
    tmpl, kunci, vs = sys.argv[1], sys.argv[2:3], sys.argv[3:]
    rate = os.environ.get("RATE","-3%")
    for i,v in enumerate(vs):
        txt=tmpl.replace("{X}",v); mp3=os.path.join(UJI, f"u{i}.mp3"); w=await tts(txt,mp3)
        wav=mp3.replace('.mp3','.wav'); subprocess.run(["ffmpeg","-v","quiet","-y","-i",mp3,"-ac","1","-ar","22050",wav])
        key=v.strip(",.").lower(); hits=[x for x in w if x[2].strip(",.:?").lower()==key]
        res=[ukur(wav,a,b) for a,b,_ in hits]
        print(json.dumps({"varian":v,"kalimat":txt,"ukur":res,"jeda_setelah":[round(w[w.index(h)+1][0]-(h[0]+h[1]),3) for h in hits if w.index(h)+1<len(w)]},ensure_ascii=False))
if __name__=="__main__": asyncio.run(main())
