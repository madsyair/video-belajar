"""Ganti potongan [a,b) detik di video lama dengan render baru: python3 skrip/sambung.py LAMA POTONGAN a b KELUARAN"""
import subprocess, sys
old, part, a, b, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
fa, fb = int(a * 30), int(b * 30)
n = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", old], capture_output=True, text=True).stdout.strip())
if fb < n:
    fc = (f"[0:v]trim=start_frame=0:end_frame={fa},setpts=PTS-STARTPTS[v0];[1:v]setpts=PTS-STARTPTS[v1];"
          f"[0:v]trim=start_frame={fb},setpts=PTS-STARTPTS[v2];[v0][v1][v2]concat=n=3:v=1:a=0[v]")
else:
    fc = f"[0:v]trim=start_frame=0:end_frame={fa},setpts=PTS-STARTPTS[v0];[1:v]setpts=PTS-STARTPTS[v1];[v0][v1]concat=n=2:v=1:a=0[v]"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", old, "-i", part, "-filter_complex", fc, "-map", "[v]",
                "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart", out], check=True)
print("ok", out)
