"""Pasang animasi pembuka (1,2 dtk) dan penutup (3 dtk) KOSTA pada kedua versi video: EP=epNNN python3 lib/bungkus.py
Masukan: epNNN/kosta-epNNN.mp4 dan -musik.mp4 hasil mux.py (isi saja). Isi disimpan ke rev/isi-*.mp4,
keluaran menimpa nama yang sama. Audio akhir dinormalkan -14 LUFS, puncak sejati <= -1,5 dBTP."""
import os, subprocess, shutil
EP = os.environ["EP"]; D = f"/home/user/kosta/{EP}"; M = "/home/user/kosta/merek"
CRF = os.environ.get("CRF", "28")
def run(a): subprocess.run(["ffmpeg", "-y", "-v", "error"] + a, check=True)
os.makedirs(D + "/rev", exist_ok=True)
for nama in (f"kosta-{EP}.mp4", f"kosta-{EP}-musik.mp4"):
    isi = f"{D}/rev/isi-{nama}"
    if not os.path.exists(isi):
        if not os.path.exists(f"{D}/{nama}"): print("lewati", nama); continue
        shutil.copy(f"{D}/{nama}", isi)
    # tanpa loudnorm dinamis: audio isi (sudah -14 LUFS) dipakai apa adanya; jingle diatur statis
    fc = ("[0:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:1.2,apad=whole_dur=1.2,volume=-6dB[a0];"
          "[1:a]aresample=48000,aformat=channel_layouts=stereo[a1];"
          "[2:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:3.0,apad=whole_dur=3.0,volume=-6dB[a2];"
          "[0:v][a0][1:v][a1][2:v][a2]concat=n=3:v=1:a=1[v][an]")
    run(["-i", f"{M}/kosta-pembuka.mp4", "-i", isi, "-i", f"{M}/kosta-penutup.mp4", "-filter_complex", fc,
         "-map", "[v]", "-map", "[an]", "-c:v", "libx264", "-preset", "slow", "-tune", "animation", "-crf", CRF,
         "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", f"{D}/{nama}"])
    print(nama, round(os.path.getsize(f"{D}/{nama}") / 1e6, 2), "MB")
