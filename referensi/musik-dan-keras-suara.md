# Musik dan keras suara

- **Dua berkas per video:** dengan musik dan tanpa musik. Versi tanpa musik berguna bila pemakai ingin menambah lagu dari pustaka platform sendiri.
- **Tanpa lagu berhak cipta.** Trek latar dibuat sendiri (sintesis) atau berlisensi bebas (CC0 atau setara). Satu trek sama untuk semua video kanal kecuali pemakai minta lain. Catat di `musik.md`: judul, pencipta, sumber, lisensi, cara campur.
- **Campur video pendek:** `EP=epNNN python3 skrip/mux.py VIDEO_BISU [TREK]` membuat `<prefiks>-epNNN.mp4` dan `<prefiks>-epNNN-musik.mp4`, plus `rev/stem-musik.wav` dan `rev/stem-suara.wav`. Musik diredam otomatis saat bicara (sidechain), masuk 1 dtk dan keluar 2,5 dtk, diulang bila trek lebih pendek dari video. `MVOL` (bawaan 0,22) mengatur tingkat musik. `SALIN_VIDEO=1` menyalin video tanpa enkode ulang. CRF bawaan 28 menjaga berkas di bawah ±7 MB (batas unggah sebagian konektor).
- **Campur video panjang:** `skrip/panjang/mix.py [UNDER_LU]`: musik diulang dengan silang 3 dtk, turun 7 dB saat narasi, bawaan 12 LU di bawah suara.
- **Normalisasi:** loudnorm I=−14, TP=−1,5, LRA=11.

## Gerbang musik

`EP=epNNN python3 skrip/gerbang_musik.py` (laporan `rev/gerbang-musik.json`):

- kedua berkas −14 LUFS ±1 dan true peak ≤ −1 dBTP;
- selisih suara−musik saat bicara minimal 15 dB (per kalimat, nilai terkecil);
- musik tetap terdengar di jeda (tidak hilang total);
- ASR versi bermusik tidak lebih buruk dari versi tanpa musik: video pendek lewat `asr_render.py` + `gerbang_suara.py` pada kedua versi, video panjang lewat `skrip/panjang/asr_mix.py`.

Untuk video panjang, ambang selisih bisa diputuskan lain oleh kanal (mis. 14 dB); catat keputusan itu di catatan kanal.
