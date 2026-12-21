# Alat

Pasang hanya dengan izin pemakai (lihat SKILL.md bagian 0). Sebut nama paketnya sekali saat bertanya.

| Keperluan | Alat |
|---|---|
| Dasar | Python 3, Pillow, numpy, scipy, soundfile, jiwer, matplotlib; ffmpeg/ffprobe (libx264 `-preset slow -tune animation`) |
| Suara | edge-tts (suara Microsoft neural, mis. id-ID-ArdiNeural) |
| ASR | sherpa-onnx + model Whisper small/medium (rilis GitHub k2-fsa/sherpa-onnx); faster-whisper sebagai alternatif |
| Lafal | praat-parselmouth (formant dan pitch) |
| Kode episode | R (+ paket survey bila perlu), Python, Julia |
| Rumus | texlive-latex-base/recommended, texlive-fonts-recommended, dvipng, cm-super-minimal; cadangan matplotlib mathtext |
| Huruf | Inter (`/usr/share/fonts/opentype/inter/`) dan DejaVu Sans Mono untuk kode |

Pemasangan cepat (setelah izin):

```
python3 -m pip install edge-tts sherpa-onnx praat-parselmouth jiwer soundfile scipy matplotlib pillow numpy
mkdir -p ~/asr && cd ~/asr
# unduh arsip sherpa-onnx-whisper-small dari halaman rilis asr-models k2-fsa/sherpa-onnx di GitHub, lalu ekstrak
```

Catatan komputer awan:

- Folder kerja hilang saat sesi diganti; alat perlu dipasang ulang. Simpan skrip episode bersama hasilnya.
- Sebagian host bisa diblokir (layanan suara, huggingface, repositori paket). Laporkan host yang diblokir ke pemakai; jangan mencari jalan memutar. Bila apt atau CRAN diblokir, R dan Julia bisa dipasang lewat conda-forge (micromamba) dengan izin pemakai.
- Bila ada proxy dengan bundel CA sendiri, `skrip/konfig.py` mengarahkan certifi ke `~/.ccr/ca-bundle.crt` (ubah lewat `VB_CA`).
