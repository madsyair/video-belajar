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
  - **Setiap singkatan dieja huruf demi huruf**, dalam satu tarikan dan **tanpa koma** di antara huruf. Contoh yang lulus uji: BPS `{BPS|B pe es}`, IHK `{IHK|i ha ka,}`, TPT `{TPT|te pe T}`, TPAK `{TPAK|te pe a ka}`, DPR `{DPR|de pe er}`, DKI `{DKI|D ka i}`.
  - Bunyi nama huruf: e seperti pada "bebas", "cetak", "Depok": be, ce, de, pe, te, ge, es, ef, el, em, en, er; a pada ha, ka; i pada i. Bukan "beh, ceh, deh, peh": h dan koma membuat bunyinya panjang dan lambat.
  - Cara menulis untuk suara id-ID-ArdiNeural (hasil uji 23 Des 2026):
    - **B selalu ditulis "B"** (huruf besar). "be" dan "bé" polos dibaca "bi" di semua posisi kalimat.
    - Huruf berbunyi e **di akhir singkatan** ditulis huruf besar (mis. TPT "te pe T"), karena "te" di akhir, terutama sebelum koma, bergeser ke "ti".
    - Huruf lain ditulis seperti bunyinya: ce, de, pe, te, es, ka, ha, a, i. D di awal singkatan boleh "de" (DPR) atau "D" (DKI); pakai yang lulus gerbang.
    - Bila huruf terakhir bisa menyatu dengan kata sesudahnya (mis. "ka" + "bulan" terdengar "kabulan"), beri koma **sesudah** singkatan: `{IHK|i ha ka,}`.
  - A "a" (jangan "aa"). Huruf tunggal di tengah kalimat: `{B|B}`, `{C|ce}`, `{D|de}`, `{P|pe}`, `{S|es}`. Di akhir kalimat: E "e.", Y "ye.".
  - Huruf R tetap dibaca baku **"er"**: `{R|er,}`, juga di nama fungsi, mis. `{rbinom;|er, binom;}`. Dalam singkatan, R ditulis "er" tanpa koma (DPR "de pe er").
  - Ejaan baru wajib lolos `skrip/ukur_singkatan.py` sebelum dipakai dan dicatat di kamus lafal kanal. Jangan kembali ke "beh, peh, es" tanpa persetujuan pemakai.
  - Ejaan lama "beh, ceh, deh, peh," hanya ada di episode yang dibuat sebelum 23 Des 2026. Episode itu tidak diubah kecuali pemakai meminta.
- Aturan lafal huruf khusus kanal (bila ada) dicatat di kamus lafal kanal dan mengalahkan daftar ini.

## Gerbang lafal huruf

- **Singkatan (wajib untuk setiap singkatan di naskah):** `python3 skrip/ukur_singkatan.py BPS "B pe es" IHK "i ha ka," ...` (atau `SINGKATAN=daftar.json`). Tiap ejaan disintesis di tiga posisi kalimat (tengah, awal, akhir) pada tempo +0% dan +5%, lalu diukur. Hasil di `rev/lafal-singkatan.json`. Bila `VB_ASR` menunjuk folder model Whisper sherpa-onnx, hasil ASR ikut dicatat sebagai pembanding.
- **Ambang singkatan** (dari uji 23 Des 2026, 96 sintesis):
  - **Jeda di dalam singkatan ≤ 0,12 dtk.** Ejaan pendek tanpa koma: 0,01–0,09 dtk. Ejaan lama dengan koma: 0,43–0,49 dtk.
  - **Rentang singkatan ≤ 0,30 dtk × jumlah huruf.** Ejaan pendek: 0,50–0,89 dtk untuk 3–4 huruf. Ejaan lama "beh, peh, es": 1,62–1,85 dtk.
  - **Tidak ada bunyi i ≥ 0,05 dtk** di singkatan yang hurufnya tidak memuat I atau Q (30 ms di tiap ujung dibuang). Bunyi i: F1 < 300 Hz dan F2 > 2200 Hz. "be pe es" gagal di semua posisi (i 0,06–0,09 dtk, F1 ≈ 240, F2 ≈ 2400); "B pe es" lulus (i ≤ 0,01 dtk).
- **Dari episode jadi:** `EP=epNNN python3 skrip/ukur_huruf_id.py` mengukur semua kata huruf di `tts/meta.json` (be, ce, de, pe, es, ge, we, e, ye, er, dan ejaan lama beh, ceh, deh, peh) dan menulis `rev/lafal-huruf-id.json`, termasuk lama tiap huruf dan jeda antarhuruf. `EP=epNNN python3 skrip/ukur_er.py` khusus huruf R ("er") dan menulis `rev/lafal-r.json`.
- **Mencoba varian ejaan:** `skrip/ukur_singkatan.py` untuk singkatan; `skrip/ukur_huruf.py "templat {X}" kunci varian...`, `skrip/uji_huruf.py` (LPC cepat), `skrip/vokal_huruf.py` untuk huruf tunggal.
- **Ambang vokal e** (huruf tunggal dan huruf dalam singkatan): lulus bila F1 300–720 Hz dan F2 ≥ 1900 Hz. Batas bawah F1 diturunkan dari 380 ke 300 Hz pada 23 Des 2026, karena e pendek yang terdengar benar terukur F1 300–400 (mis. "pe" ≈ 395/2170, "D" dalam DPR ≈ 300–345/2200). Bunyi i (F1 < 300, F2 > 2200) **tidak** lulus; "bi" terukur F1 240–250, F2 2290–2420. Patokan lama "F2 ≳ 2200 dan F1 ≤ 450" jangan dipakai lagi karena ikut meloloskan bunyi i.
- **Ambang huruf R "er"** (jendela 10–50% bagian bersuara): lulus bila F1 450–700 Hz dan F2 ≥ 1850 Hz. Pembanding: "er," ≈ 575/2010; "ar" ≈ 850/1650.
- F2 < 1550 Hz berarti pepet atau tertelan. Nilai di dekat batas didengar ulang sebelum diputuskan.
- Batas kata WordBoundary TTS tidak tepat untuk huruf yang diucapkan cepat. Untuk singkatan, ukur dengan `ukur_singkatan.py` (urutan bingkai di seluruh rentang), bukan per kata.
