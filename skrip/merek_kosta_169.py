"""Animasi pembuka dan penutup KOSTA versi mendatar untuk selingan (dari merek_kosta.py draf1), 1920x1080, 30 fps, dengan jingle sintesis.
Logo: pilihan A 'Kursor K' dari kosta_profil.py. Pakai: python3 merek_kosta.py <folder_keluaran>"""
import os, sys, math, wave, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
W,H,FPS,SR=1920,1080,30,48000
BG=(18,20,27); FG=(240,240,235); TEAL=(64,200,180); AMBER=(255,184,76); CORAL=(255,112,96); MUTED=(150,156,170)
FD="/usr/share/fonts/opentype/inter/"
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
SS=2
def ease(x): x=min(1,max(0,x)); return 1-(1-x)**3
def F(name,s): return ImageFont.truetype(FD+name,int(s*SS))
# logo A di ruang 800, dipetakan ke layar: skala S, pusat (540, 760)
S=0.72; CX,CY=960,400
def P(x,y): return ((CX+(x-400)*S)*SS,(CY+(y-400)*S)*SS)
def logo(d,t_bat,t_kur,kursor_on,alpha=1.0):
    dx=-54; w=88
    # batang tumbuh dari bawah
    if t_bat>0:
        y0=600-400*ease(t_bat)
        a=P(200+dx,y0); b=P(200+w+dx,600)
        d.rounded_rectangle([a[0],a[1],b[0],b[1]],18*S*SS,fill=mix(TEAL,alpha))
    # kurung '<' digambar dari ujung atas ke ujung bawah
    if t_kur>0:
        pts=[(548+dx,232),(368+dx,400),(548+dx,568)]
        L1=math.dist(pts[0],pts[1]); L2=math.dist(pts[1],pts[2]); L=(L1+L2)*ease(t_kur)
        seg=[pts[0]]
        if L<=L1: f=L/L1; seg.append((pts[0][0]+(pts[1][0]-pts[0][0])*f,pts[0][1]+(pts[1][1]-pts[0][1])*f))
        else:
            seg.append(pts[1]); f=(L-L1)/L2; seg.append((pts[1][0]+(pts[2][0]-pts[1][0])*f,pts[1][1]+(pts[2][1]-pts[1][1])*f))
        Q=[P(*p) for p in seg]; col=mix(AMBER,alpha); r=w*S*SS/2
        d.line(Q,fill=col,width=int(w*S*SS),joint="curve")
        for x,y in Q: d.ellipse([x-r,y-r,x+r,y+r],fill=col)
    if kursor_on:
        a=P(608+dx,570); b=P(708+dx,600); d.rounded_rectangle([a[0],a[1],b[0],b[1]],10*S*SS,fill=mix(CORAL,alpha))
def mix(c,a): return tuple(int(BG[i]+(c[i]-BG[i])*a) for i in range(3))
def teks(d,y,s,font,size,col,a):
    if a<=0: return
    f=F(font,size); d.text((960*SS,y*SS),s,font=f,fill=mix(col,a),anchor="ms")
def frame(fn):
    im=Image.new("RGB",(W*SS,H*SS),BG); d=ImageDraw.Draw(im); fn(d); return im.resize((W,H),Image.LANCZOS)
def tulis_video(nama,dur,gambar,audio):
    fr=f"/tmp/fr169_{nama}"; os.makedirs(fr,exist_ok=True)
    n=int(round(dur*FPS))
    for i in range(n): frame(lambda d:gambar(d,i/FPS)).save(f"{fr}/{i:04d}.png")
    wav=f"{out}/jingle-{nama}-169.wav"; simpan_wav(wav,audio)
    subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate",str(FPS),"-i",f"{fr}/%04d.png","-i",wav,
      "-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-c:a","aac","-b:a","192k","-ar","48000","-ac","2","-shortest",f"{out}/kosta-{nama}-169.mp4"],check=True)
# ---------- jingle ----------
def mtof(m): return 440*2**((m-69)/12)
def epiano(m,dur,vel):
    n=int((dur+1.0)*SR); t=np.arange(n)/SR; f=mtof(m)
    mod=np.sin(2*np.pi*f*t)*1.2*np.exp(-t/0.25)
    car=np.sin(2*np.pi*f*t+mod)+0.25*np.sin(4*np.pi*f*t)*np.exp(-t/0.4)
    e=np.minimum(1,t/0.006)*np.exp(-t/1.4)*np.clip((dur+1.0-t)/1.0,0,1)
    return car*e*vel
def kick():
    n=int(0.35*SR); t=np.arange(n)/SR; f=45+70*np.exp(-t/0.04)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/0.12)
def bunyi(dur,catatan):
    N=int(dur*SR); x=np.zeros(N)
    for t0,s in catatan:
        i=int(t0*SR); j=min(N,i+len(s)); x[i:j]+=s[:j-i]
    # low-pass lembut ala trek "Baris demi Baris"
    y=np.empty_like(x); acc=0.0
    for k,v in enumerate(x): acc+=0.32*(v-acc); y[k]=acc
    y/=np.max(np.abs(y))*1.25
    fo=int(0.25*SR); y[-fo:]*=np.linspace(1,0,fo)
    return np.stack([y,y],1)
def simpan_wav(p,a):
    a=(np.clip(a,-1,1)*32767).astype(np.int16)
    with wave.open(p,"wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes())
# ---------- PEMBUKA: 1,2 detik, singkat supaya hook tetap masuk di 3 detik pertama ----------
DP=1.2
def gp(d,t):
    logo(d,t/0.35,(t-0.2)/0.4,(0.6<t<0.8) or (t>0.95))
    teks(d,800,"KOSTA","InterDisplay-Black.otf",130,FG,ease((t-0.45)/0.3))
    teks(d,875,"Belajar Koding dan Statistik","Inter-SemiBold.otf",44,MUTED,ease((t-0.6)/0.3))
ap=bunyi(DP,[(0,kick()*0.5)]+[(0.02+0.09*k,epiano(m,0.9,0.35)) for k,m in enumerate([53,57,60,64,67])]+[(0.62,epiano(72,0.5,0.22))])
tulis_video("pembuka",DP,gp,ap)
# ---------- PENUTUP: 3 detik ----------
DT=3.0
def gt(d,t):
    logo(d,1,1,int(t*2.5)%2==0)
    teks(d,770,"KOSTA","InterDisplay-Black.otf",120,FG,1)
    teks(d,860,"Selingan baru tiap Sabtu, 10.00 WIB","Inter-Bold.otf",54,TEAL,ease((t-0.3)/0.4))
    teks(d,940,"@ngajikosta","Inter-SemiBold.otf",48,AMBER,ease((t-0.7)/0.4))
    teks(d,1010,"Subscribe biar nggak ketinggalan","Inter-Medium.otf",40,MUTED,ease((t-1.1)/0.4))
prog=[(0.0,[57,60,64,67]),(0.75,[55,59,62,67]),(1.5,[57,60,64,65]),(2.1,[55,59,62,64,72])]
cat=[]
for t0,ch in prog:
    for k,m in enumerate(ch): cat.append((t0+0.015*k,epiano(m,0.8,0.25)))
for t0,m in [(0,41),(0.75,40),(1.5,38),(2.1,36)]: cat.append((t0,epiano(m,0.7,0.3)))
cat.append((2.1,kick()*0.4))
tulis_video("penutup",DT,gt,bunyi(DT,cat))
print("selesai")
