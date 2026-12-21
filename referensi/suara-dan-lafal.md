# Suara, ASR, dan lafal

## Gerbang suara

1. **TTS** edge-tts dengan suara kanal (bawaan `id-ID-ArdiNeural`), per kalimat untuk video pendek (`skrip/tts.py`) atau per segmen untuk video panjang (`skrip/panjang/tts.py`). Tempo maks +5%, bagian penjelasan 0 sampai −5%, video panjang sekitar −3%. Di komputer awan dengan proxy, `konfig.siapkan_proxy()` mengarahkan certifi ke bundel CA dan memakai `HTTPS_PROXY`. WordBoundary disimpan untuk takarir karaoke.
2. **Rakit audio:** `skrip/rakit_audio.py` (jeda 0,25 dtk di awal, 0,45 antarsegmen, 0,34 setelah kalimat tanya, 0,20 antarkalimat; `JEDA` di naskah menimpa per kalimat; `PAD_AKHIR` bawaan 0,9) menghasilkan `narasi.wav` dan `timeline.json`. Video panjang: `skrip/panjang/timeline.py`.
3. **ASR:** sherpa-onnx Whisper-small (`skrip/asr_render.py` untuk video jadi, `skrip/panjang/asr.py` per segmen). Model diunduh dari rilis GitHub k2-fsa/sherpa-onnx bila huggingface diblokir. faster-whisper boleh dipakai sebagai pengganti. Untuk istilah yang rawan, curigai kata yang salah dengar di dua model (small dan medium).
4. **Bandingkan** teks TTS dengan ASR setelah normalisasi angka: `skrip/gerbang_suara.py`. Ejaan ASR yang setara (mis. "sribu" = "seribu") dicatat di `epNNN/rev/alias.json` (contoh `contoh/alias.json`), tidak untuk menutupi salah lafal.
5. **Ambang:** WER ≤ 5% dan **nol** salah pada istilah, nama, huruf, simbol, dan angka. Ulang potongan yang gagal; bila suara TTS tetap salah, ubah ejaan atau kata di naskah.
6. **Peninjau suara** memeriksa tempo, jeda, intonasi tanya (nada akhir naik), dan lafal.

Ganti satu kalimat tanpa menggeser video: `EP=epNNN python3 skrip/ganti_baris.py sisip S6_00` (kalimat baru harus muat sebelum kalimat berikutnya, jeda minimal 0,12 dtk; RMS disamakan), lalu `SALIN_VIDEO=1 python3 skrip/mux.py VIDEO_BISU`, lalu bungkus ulang.

## Aturan lafal

Hanya di teks TTS; subtitle dan layar tetap ejaan baku. Simpan semua ejaan yang sudah teruji di kamus lafal kanal.

- Istilah dan nama asing dilafalkan mirip aslinya lewat ejaan fonetik. Contoh yang sudah teruji: Python "paithon", seed "siid" (jangan di awal kalimat), Bayes "Beiz", prior "praiyer", posterior "postirier", likelihood "laiklihud", MCMC "emsi-emsi", Thomas "Tomes", Laplace "Laplas", Poisson "Pwason", Fisher "Fisyer", Gauss "gaus", Knuth "ke-nuuth", Dijkstra "deikstra", range "reinj". Nama baru diuji dulu (`skrip/panjang/uji_lafal.py`, cocokkan dengan ASR), lalu dicatat.
- "sample" diucapkan "sampel". Hindari kata yang sering salah dengar seperti "taat" (pakai "patuh pada").
- Huruf yang mewakili variabel dibaca lafal Indonesia dengan **koma** sesudahnya supaya vokalnya jelas: A `{A|a,}` (jangan "aa"), G "ge,", B `{b|B,}`, C `{C|C,}`, D `{D|D,}`, w "weh,", sd `{sd|es D,}`. Tanpa koma, huruf tunggal sering tertelan.
- Huruf R: tentukan bersama pemakai antara lafal baku "er" `{R|er,}` dan gaya Inggris "ar" `{R|ar,}`, lalu pakai seragam.

## Gerbang lafal huruf

- `skrip/ukur_huruf.py "templat {X}" kunci varian...` mengukur F1/F2 vokal kata huruf di kalimat nyata (Praat/parselmouth, batas kata TTS). `skrip/uji_huruf.py` (LPC cepat) dan `skrip/vokal_huruf.py` untuk membandingkan varian ejaan.
- Huruf berakhiran é (be, ce, de, pe) lulus bila F2 ≳ 2200 Hz dan F1 ≤ 450 Hz (contoh baik: C = F1 306 / F2 2371). F2 < 1550 Hz berarti pepet atau tertelan; F2 1550–2200 ragu dan perlu didengar.
- Jalankan untuk setiap huruf tunggal di naskah (A, C, D, b, e, X, y, R, ...).
