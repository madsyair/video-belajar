"""SRT dari potongan takarir yang sama dengan takarir tertanam (render.SUBS): EP=epNNN python3 skrip/srt.py
Dengan begitu SRT unggah tidak memecah bilangan dan sama persis dengan teks di video."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import konfig as K
EP, D = K.folder_ep()
sys.argv = ["srt"]
src = open(os.path.join(K.LIB, "render.py")).read().split("# ---------- adegan")[0]
g = {"__name__": "srt"}; exec(src, g)
OFF = float(os.environ.get("OFFSET", K.PEMBUKA_S))   # pembuka 1,2 dtk di depan isi
def fmt(x):
    x = x + OFF
    ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
with open(os.path.join(D, K.nama_video(EP).replace(".mp4", ".id.srt")), "w", encoding="utf-8") as o:
    for i, (a, b, toks) in enumerate(g["SUBS"], 1):
        o.write(f"{i}\n{fmt(max(0, a))} --> {fmt(b)}\n" + " ".join(x[0] for x in toks) + "\n\n")
print(len(g["SUBS"]), "cue")
