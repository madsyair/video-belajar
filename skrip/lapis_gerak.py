"""Tambah gerak di atas video asli tanpa mengubah tampilan lama: EP=epNNN python3 lapis_gerak.py VIDEO_ISI KELUAR
Lapisan transparan dari epNNN/gerak_tambah.py (fungsi extra(d, t)) ditumpuk ke video isi; audio disalin apa adanya."""
import os, sys, math, subprocess
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import konfig as K
EP, D = K.folder_ep()
sys.argv = ["lapis"]
src = open(os.path.join(K.LIB, "render.py")).read().split("# ---------- adegan")[0]
g = {"__name__": "lapis"}; exec(src, g)
sc = open(D + "/scenes.py").read(); exec(sc.split("def scene_")[0], g)   # konstanta adegan (mis. CODEC)
exec(open(D + "/gerak_tambah.py").read(), g)
W, H, S, FPS = g["W"], g["H"], g["S"], g["FPS"]
Image, ImageDraw = g["Image"], g["ImageDraw"]
def frame(fi):
    t = fi / FPS
    im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    g["extra"](d, t)
    return im.resize((W, H), Image.LANCZOS).tobytes()
if __name__ == "__main__":
    vid, out = os.environ["VID"], os.environ["OUT"]
    dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",vid],capture_output=True,text=True).stdout)
    n = int(math.ceil(dur * FPS))
    ff = subprocess.Popen(["ffmpeg","-y","-v","error","-i",vid,"-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
        "-filter_complex","[0:v][1:v]overlay=0:0:eof_action=pass:format=auto[v]","-map","[v]","-map","0:a",
        "-c:v","libx264","-preset","slow","-tune","animation","-crf",K.CRF,"-pix_fmt","yuv420p",
        "-c:a","copy","-movflags","+faststart",out], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for i, buf in enumerate(pool.imap(frame, range(n), chunksize=8)):
            ff.stdin.write(buf)
    ff.stdin.close(); ff.wait(); print("selesai", out, n)
