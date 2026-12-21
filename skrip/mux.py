"""Gabung video (tanpa audio) dengan narasi: dua keluaran.
EP=epNNN python3 lib/mux.py VIDEO_TANPA_AUDIO [TREK_MUSIK]
  -> epNNN/kosta-epNNN-musik.mp4         (narasi + musik latar, -14 LUFS)
  -> epNNN/kosta-epNNN.mp4               (narasi saja, -14 LUFS)
  -> epNNN/rev/stem-musik.wav, stem-suara.wav (untuk gerbang musik)
"""
import os, sys, subprocess, json
CRF = os.environ.get("CRF", "28")   # Drive lewat konektor menerima paling besar sekitar 7 MB per berkas
VENC = ["-c:v", "libx264", "-preset", "slow", "-tune", "animation", "-crf", CRF, "-pix_fmt", "yuv420p"]
EP = os.environ["EP"]; D = f"/home/user/kosta/{EP}"
vid = sys.argv[1]
musik = sys.argv[2] if len(sys.argv) > 2 else "/home/user/kosta/musik/bersama/kosta-baris-demi-baris.mp3"
dur = json.load(open(D + "/timeline.json"))["dur"]
MVOL = float(os.environ.get("MVOL", "0.22"))   # tingkat musik sebelum diredam di bawah suara
def run(a): subprocess.run(["ffmpeg", "-y", "-v", "error"] + a, check=True)
ln = ["loudnorm=I=-14:TP=-1.5:LRA=11"]
# 1) tanpa musik
run(["-i", vid, "-i", D + "/narasi.wav", "-map", "0:v", "-map", "1:a"] + VENC + [
     "-af", ln[0], "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart",
     f"{D}/kosta-{EP}.mp4"])
# 2) dengan musik: musik diredam otomatis saat ada suara (sidechain), mengecil di akhir
fo = max(0.0, dur - 2.5)
fc = (f"[1:a]aresample=48000,aformat=channel_layouts=stereo,asplit=3[v][vk][vs];"
      f"[2:a]aresample=48000,atrim=0:{dur:.3f},volume={MVOL},afade=t=in:d=1.0,afade=t=out:st={fo:.3f}:d=2.5[m];"
      f"[m][vk]sidechaincompress=threshold=0.015:ratio=8:attack=15:release=400:makeup=1[md];"
      f"[md]asplit=2[mm][ms];[v][mm]amix=inputs=2:normalize=0:duration=first,{ln[0]}[a]")
run(["-i", vid, "-i", D + "/narasi.wav", "-i", musik, "-filter_complex", fc,
     "-map", "0:v", "-map", "[a]", "-map", "[ms]", "-map", "[vs]",
     "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart",
     f"{D}/tmp-mux.mp4"])
# pisahkan: video final hanya trek pertama; stem untuk diukur
os.makedirs(D + "/rev", exist_ok=True)
tmp = f"{D}/tmp-mux.mp4"
run(["-i", tmp, "-map", "0:v", "-map", "0:a:0"] + VENC + ["-c:a", "copy", "-movflags", "+faststart", f"{D}/kosta-{EP}-musik.mp4"])
run(["-i", tmp, "-map", "0:a:1", f"{D}/rev/stem-musik.wav"])
run(["-i", tmp, "-map", "0:a:2", f"{D}/rev/stem-suara.wav"])
os.remove(tmp)
for f in (f"kosta-{EP}-musik.mp4", f"kosta-{EP}.mp4"): print(f, round(os.path.getsize(f"{D}/{f}") / 1e6, 2), "MB")
print("ok", f"kosta-{EP}-musik.mp4", f"kosta-{EP}.mp4")
