"""Tambah gerak langsung di atas video JADI (sudah berpembuka 1,2 dtk dan berpenutup 3 dtk), tanpa membungkus ulang:
EP=epNNN VID=<prefiks>-epNNN-musik.mp4 OUT=keluar.mp4 python3 skrip/lapis_jadi.py
Lapisan transparan dari epNNN/gerak_tambah.py (fungsi extra(d, t), t = waktu isi) ditumpuk mulai detik OFS (bawaan 1,2)
dan hanya selama isi (sebelum penutup). Audio disalin apa adanya (bit-identik), jadi suara, pembuka, dan penutup tidak berubah."""
import os, sys, math, subprocess
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import konfig as K
EP, D = K.folder_ep()
sys.argv = ["lapis"]
src = open(os.path.join(K.LIB, "render.py")).read().split("# ---------- adegan")[0]
g = {"__name__": "lapis"}; exec(src, g)
sc = open(D + "/scenes.py").read(); exec(sc.split("def scene_")[0], g)   # konstanta adegan (mis. CODEC, data)
exec(open(D + "/gerak_tambah.py").read(), g)
W, H, S, FPS, DUR = g["W"], g["H"], g["S"], g["FPS"], g["DUR"]
Image, ImageDraw = g["Image"], g["ImageDraw"]
OFS = float(os.environ.get("OFS", K.PEMBUKA_S))
KOSONG = bytes(W * H * 4)
def frame(fi):
    t = fi / FPS - OFS
    if t < 0 or t > DUR: return KOSONG
    im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    g["extra"](d, t)
    if im.getbbox() is None: return KOSONG
    return im.resize((W, H), Image.LANCZOS).tobytes()
if __name__ == "__main__":
    vid, out = os.environ["VID"], os.environ["OUT"]
    dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",vid],capture_output=True,text=True).stdout)
    n = int(math.ceil(dur * FPS))
    ff = subprocess.Popen(["ffmpeg","-y","-v","error","-i",vid,"-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
        "-filter_complex","[0:v][1:v]overlay=0:0:eof_action=pass:format=auto[v]","-map","[v]","-map","0:a",
        "-c:v","libx264","-preset","slow","-tune","animation","-crf",K.CRF,"-pix_fmt","yuv420p","-r","30",
        "-c:a","copy","-movflags","+faststart",out], stdin=subprocess.PIPE)
    for fi in range(0, n, 10): frame(fi)   # isi cache rumus dulu (hindari tabrakan antarproses)
    with Pool(4) as pool:
        for i, buf in enumerate(pool.imap(frame, range(n), chunksize=8)):
            ff.stdin.write(buf)
    ff.stdin.close(); ff.wait(); print("selesai", out, n)
