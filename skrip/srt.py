"""SRT dari potongan takarir yang sama dengan takarir tertanam (render.SUBS): EP=epNNN python3 lib/srt.py
Dengan begitu SRT unggah tidak memecah bilangan dan sama persis dengan teks di video."""
import os, sys
EP = os.environ["EP"]; D = f"/home/user/kosta/{EP}"
sys.argv = ["srt"]
src = open("/home/user/kosta/lib/render.py").read().split("# ---------- adegan")[0]
g = {"__name__": "srt"}; exec(src, g)
OFF = float(os.environ.get("OFFSET", "1.2"))   # pembuka 1,2 dtk di depan isi
def fmt(x):
    x = x + OFF
    ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
with open(f"{D}/kosta-{EP}.id.srt", "w", encoding="utf-8") as o:
    for i, (a, b, toks) in enumerate(g["SUBS"], 1):
        o.write(f"{i}\n{fmt(max(0, a))} --> {fmt(b)}\n" + " ".join(x[0] for x in toks) + "\n\n")
print(len(g["SUBS"]), "cue")
