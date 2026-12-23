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
- Huruf dan singkatan dibaca lafal Indonesia, **pendek dan cepat** (aturan sejak 23 Des 2026):
  - Nama huruf berakhiran e dibaca dengan e seperti pada "bebas", "cetak", "Depok": B `{B|be}`, C `{C|ce}`, D `{D|de}`, P `{P|pe}`, S `{S|es}`, G "ge", W "we". Bukan "beh, ceh, deh, peh": h dan koma membuat bunyinya panjang dan lambat.
  - Singkatan dieja huruf demi huruf dalam satu tarikan, **tanpa koma** di antara huruf: BPS `{BPS|be pe es}`, IHK `{IHK|i ha ka}`, sd `{sd|es de}`. Koma boleh di akhir singkatan bila kata sesudahnya ikut tertelan.
  - A "a" (jangan "aa"), H "ha", K "ka". Di akhir kalimat: E "e.", Y "ye.".
  - Huruf R tetap dibaca baku **"er"**: `{R|er,}`, juga di nama fungsi, mis. `{rbinom;|er, binom;}`. Tanpa koma, "er" di tengah frasa cenderung tereduksi.
  - Suara id-ID-ArdiNeural pernah membaca "be, ce, de, pe" polos mendekati "bi, ci, di, pi" (uji Des 2026). Karena itu ejaan pendek wajib lolos gerbang lafal huruf sebelum dipakai. Bila gagal, coba berurutan "bé pé és", lalu "be-pe-es", dan catat ejaan yang lulus di kamus lafal kanal. Jangan kembali ke "beh, peh, es" tanpa persetujuan pemakai.
  - Ejaan lama "beh, ceh, deh, peh," hanya ada di episode yang dibuat sebelum 23 Des 2026. Episode itu tidak diubah kecuali pemakai meminta.
- Aturan lafal huruf khusus kanal (bila ada) dicatat di kamus lafal kanal dan mengalahkan daftar ini.

## Gerbang lafal huruf

- **Dari episode jadi:** `EP=epNNN python3 skrip/ukur_huruf_id.py` mengukur semua kata huruf di `tts/meta.json` (be, ce, de, pe, es, ge, we, e, ye, er, dan ejaan lama beh, ceh, deh, peh) dan menulis `rev/lafal-huruf-id.json`, termasuk lama tiap huruf dan jeda antarhuruf. `EP=epNNN python3 skrip/ukur_er.py` khusus huruf R ("er") dan menulis `rev/lafal-r.json`.
- **Mencoba varian ejaan:** `skrip/ukur_huruf.py "templat {X}" kunci varian...` (Praat/parselmouth, batas kata TTS), `skrip/uji_huruf.py` (LPC cepat), `skrip/vokal_huruf.py`.
- **Ambang vokal e** (be, ce, de, pe, es, ge, we, ye, dan huruf e dalam singkatan seperti BPS): lulus bila F1 380–720 Hz dan F2 ≥ 1900 Hz. Contoh "beh," ≈ F1 420–510 / F2 2070–2240. Bunyi i (F1 < 300, F2 > 2400) **tidak** lulus. Patokan lama "F2 ≳ 2200 dan F1 ≤ 450" jangan dipakai lagi karena ikut meloloskan bunyi i.
- **Ambang pendek** (patokan awal, sahkan dengan uji pertama ejaan pendek dan catat hasilnya): tiap huruf ≤ 0,35 dtk dan jeda antarhuruf dalam satu singkatan ≤ 0,10 dtk. Vokal e yang pendek boleh sedikit lebih rendah F1-nya; bila uji menunjukkan e taling pendek yang terdengar benar jatuh di F1 340–380 Hz, turunkan batas bawah F1 ke 340 Hz dan catat alasannya di sini. Batas bunyi i tidak berubah.
- **Ambang huruf R "er"** (jendela 10–50% bagian bersuara): lulus bila F1 450–700 Hz dan F2 ≥ 1850 Hz. Pembanding: "er," ≈ 575/2010; "ar" ≈ 850/1650.
- F2 < 1550 Hz berarti pepet atau tertelan. Nilai di dekat batas didengar ulang sebelum diputuskan.
- Jalankan untuk setiap huruf tunggal dan singkatan di naskah.
