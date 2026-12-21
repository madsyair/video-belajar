"""ASR per segmen video panjang: PJ=folder python3 skrip/panjang/asr.py [ID_SEGMEN ...] -> PJ/asr.json
Whisper maks 30 dtk, jadi audio dipotong di titik paling sunyi tiap 16-25 dtk. Fungsi juga dipakai asr_mix.py."""
import sys, os, json, re, wave, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import konfig as K
PJ = K.folder_panjang(); sys.path.insert(0, PJ)
from naskah import SEG
rec = K.pengenal_asr()
SAT=["nol","satu","dua","tiga","empat","lima","enam","tujuh","delapan","sembilan","sepuluh","sebelas"]
def terbilang(n):
    if n<12: return SAT[n]
    if n<20: return SAT[n-10]+" belas"
    if n<100: return SAT[n//10]+" puluh"+("" if n%10==0 else " "+SAT[n%10])
    if n<200: return "seratus"+("" if n==100 else " "+terbilang(n-100))
    if n<1000: return SAT[n//100]+" ratus"+("" if n%100==0 else " "+terbilang(n%100))
    if n<2000: return "seribu"+("" if n==1000 else " "+terbilang(n-1000))
    return terbilang(n//1000)+" ribu"+("" if n%1000==0 else " "+terbilang(n%1000))
def norm(s):
    s=s.lower().replace("+"," tambah ").replace("="," ")
    s=re.sub(r"(\d)\.(\d{3})",r"\1\2",s)
    s=re.sub(r"\d+",lambda m:" "+terbilang(int(m.group()))+" ",s)
    s=s.replace("-"," "); s=re.sub(r"[^a-z\s]"," ",s); return s.split()
def wer(r,h):
    d=np.zeros((len(r)+1,len(h)+1),int); d[:,0]=range(len(r)+1); d[0,:]=range(len(h)+1)
    for i in range(1,len(r)+1):
        for j in range(1,len(h)+1):
            d[i,j]=min(d[i-1,j]+1,d[i,j-1]+1,d[i-1,j-1]+(r[i-1]!=h[j-1]))
    return d[-1,-1]/max(1,len(r))
def read(p):
    import soundfile as sf
    x,sr=sf.read(p); 
    if sr!=16000:
        import subprocess
        subprocess.run(["ffmpeg","-y","-loglevel","error","-i",p,"-ar","16000","-ac","1","/tmp/a16.wav"],check=True); x,sr=sf.read("/tmp/a16.wav")
    return x.astype(np.float32),sr
def dengar(x, sr):
    """transkripsi audio panjang: potong per <=25 dtk di titik paling sunyi"""
    cuts = [0]
    while len(x) - cuts[-1] > sr * 26:
        a = cuts[-1] + sr * 16; b = cuts[-1] + sr * 25; win = int(sr * 0.05)
        e = [np.mean(x[i:i + win] ** 2) for i in range(a, b, win)]
        cuts.append(a + int(np.argmin(e)) * win + win // 2)
    cuts.append(len(x)); hyp = []
    for k0, k1 in zip(cuts[:-1], cuts[1:]):
        st = rec.create_stream(); st.accept_waveform(sr, x[k0:k1]); rec.decode_stream(st); hyp.append(st.result.text)
    return " ".join(hyp)


if __name__ == "__main__":
    import difflib
    only = sys.argv[1:]; res = {}
    for sid, _, s, t in SEG:
        if only and sid not in only: continue
        x, sr = read(os.path.join(PJ, "audio", f"{sid}.wav"))
        h = dengar(x, sr); r = t or s; w = wer(norm(r), norm(h)); res[sid] = dict(wer=w, ref=r, hyp=h)
        rr, hh = norm(r), norm(h)
        diff = [(" ".join(rr[a1:a2]), " ".join(hh[b1:b2])) for op, a1, a2, b1, b2 in difflib.SequenceMatcher(None, rr, hh).get_opcodes() if op != "equal"]
        print(f"{sid} WER {w:.3f} {diff}", flush=True)
    json.dump(res, open(os.path.join(PJ, "asr.json"), "w"), ensure_ascii=False, indent=1)
