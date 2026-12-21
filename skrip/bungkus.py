"""Pasang animasi pembuka (bawaan 1,2 dtk) dan penutup (bawaan 3 dtk) kanal pada kedua versi video: EP=epNNN python3 skrip/bungkus.py
Masukan: epNNN/<prefiks>-epNNN.mp4 dan -musik.mp4 hasil mux.py (isi saja). Aset merek dari merek.py di folder VB_MEREK. Isi disimpan ke rev/isi-*.mp4,
keluaran menimpa nama yang sama. Audio isi (sudah -14 LUFS) tidak dinormalkan ulang; jingle -6 dB."""
import os, subprocess, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import konfig as K
EP, D = K.folder_ep()
CRF = K.CRF; P0, P1 = K.PEMBUKA_S, K.PENUTUP_S
def run(a): subprocess.run(["ffmpeg", "-y", "-v", "error"] + a, check=True)
os.makedirs(D + "/rev", exist_ok=True)
for nama in (K.nama_video(EP), K.nama_video(EP, True)):
    isi = f"{D}/rev/isi-{nama}"
    if not os.path.exists(isi):
        if not os.path.exists(f"{D}/{nama}"): print("lewati", nama); continue
        shutil.copy(f"{D}/{nama}", isi)
    # tanpa loudnorm dinamis: audio isi (sudah -14 LUFS) dipakai apa adanya; jingle diatur statis
    fc = (f"[0:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{P0},apad=whole_dur={P0},volume=-6dB[a0];"
          f"[1:a]aresample=48000,aformat=channel_layouts=stereo[a1];"
          f"[2:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{P1},apad=whole_dur={P1},volume=-6dB[a2];"
          f"[0:v][a0][1:v][a1][2:v][a2]concat=n=3:v=1:a=1[v][an]")
    run(["-i", K.berkas_merek("pembuka"), "-i", isi, "-i", K.berkas_merek("penutup"), "-filter_complex", fc,
         "-map", "[v]", "-map", "[an]", "-c:v", "libx264", "-preset", "slow", "-tune", "animation", "-crf", CRF,
         "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", f"{D}/{nama}"])
    print(nama, round(os.path.getsize(f"{D}/{nama}") / 1e6, 2), "MB")
