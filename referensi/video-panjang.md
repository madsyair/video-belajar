# Video panjang mendatar (1920x1080)

## Alur isi

Kait (≤ 20 dtk) → kilas balik 15–30 dtk ("di ep0xx kita belajar ...") → cerita (sejarah, kasus, atau riset) → bedah dengan kode 1–2 menit → pertanyaan untuk komentar. Bedah kode hanya memakai perintah yang sudah tayang; perintah baru dijelaskan satu kalimat di layar. Batas episode yang boleh dirujuk mengikuti catatan kanal (mis. video pekan k hanya memakai episode yang sudah tayang).

## Langkah

Semua skrip memakai `PJ=<folder video panjang>`. Salin `contoh/panjang/naskah.py` dan `contoh/panjang/render.py` ke `PJ/` (atau `PJ/sumber/`) sebagai titik awal.

1. Naskah dan panel seperti video pendek (`referensi/naskah-dan-panel.md`), ditambah pemeriksa prasyarat dan pakar sejarah.
2. `python3 skrip/panjang/tts.py` → `PJ/audio/<id>.wav/.json`.
3. `python3 skrip/panjang/asr.py` → `PJ/asr.json` (WER per segmen dan kata yang berbeda). `skrip/panjang/uji_lafal.py "varian 1" "varian 2"` untuk memilih ejaan.
4. `python3 skrip/panjang/timeline.py` → `PJ/voice.wav` + `PJ/timeline.json`.
5. `python3 skrip/panjang/mix.py` → `PJ/audio-musik.wav`, `PJ/audio-tanpa-musik.wav`; lalu `skrip/panjang/asr_mix.py`.
6. Render: `python3 PJ/render.py` → `PJ/render/video-bisu.mp4` (`frames t1 t2 ...` untuk cuplikan). Gabung dengan audio, pasang `merek.py --mendatar` (berkas `-169`) dengan pola `bungkus.py`.
7. Thumbnail: maksimal 4 kata, objek kasus, bukan wajah orang tanpa izin.
8. Simpan sumber sebagai `<id>-sumber-vX.tar.gz`.

## Menggabung bagian

Video panjang boleh dirender per bagian. Gabung dengan `ffmpeg -f concat -c copy -movflags +faststart` bila semua bagian sama codec (h264 High 1080p30 + AAC 48 kHz stereo). Lalu cek: tidak ada celah stempel waktu, versi musik dan tanpa musik selaras 0 ms, sambungan tanpa jeda atau klik, −14 LUFS, subtitle selesai sebelum akhir video.

Berkas yang terlalu besar untuk konektor penyimpanan disimpan di folder bersama proyek dan dilampirkan; katakan terus terang mana yang belum masuk penyimpanan utama.
