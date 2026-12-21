---
name: video-belajar
description: Membuat, merevisi, atau memeriksa video belajar berbahasa Indonesia untuk kanal YouTube KOSTA (@ngajikosta, koding dan statistik, R/Python/Julia) dan Ngopi Bayes (@ngopibayes, statistika Bayesian, R), baik video pendek vertikal harian (Shorts) maupun video panjang mendatar (selingan mingguan dan video panjang Minggu). Pakai skill ini setiap kali diminta menulis naskah episode, mengisi suara edge-tts, mengecek lafal dengan ASR, merender adegan Pillow + ffmpeg, menambah gerak, musik, pembuka/penutup, subtitle, deskripsi YouTube, halaman siap unggah, atau menyimpan hasil produksi ke Google Drive, juga saat melanjutkan produksi yang dijeda lewat berkas penanda.
---

# Video belajar KOSTA dan Ngopi Bayes

Skill ini merangkum alur produksi yang benar-benar dipakai untuk dua kanal milik Syahrul (per 21 Des 2026). Isinya: langkah, gerbang lulus beserta ambang angkanya, struktur folder, alat, dan skrip. Skrip pendamping ada di Google Drive akun madsyair@stis.ac.id:

- Folder skill: `Claude Duet/channel/kosta/youtube-kosta/skill-video-belajar/` (id `1PV4eavl10nwi4BW8FjkROa7vDi16DxZ6`)
- Skrip: subfolder `skrip/` (id `1FQCOd0vhAktvCeS5jY7eDqvvzypBim2-`), juga satu arsip `skrip-video-belajar.zip` (id `16LLvGpQU1T0YKt3ggugXi003ej6IkUmq`).
- Harness Ngopi Bayes tetap di tempatnya: `ngopibayes-claude-code/ngopibayes/harness/` (id `19gp6X5DG64NGV3g0CjjAXma5gUjnWLA1`).

Skill lain yang dipakai: **sokratik-feynman** (gaya naskah dan loop tulis-baca-periksa-perbaiki) dan **eyd** (agen bahasa, EYD V). Muat keduanya saat menulis atau merevisi naskah. Isinya tidak disalin di sini.

## 0. Sebelum mulai (wajib)

1. **Baca catatan kanal di Drive**, jangan mengandalkan ingatan:
   - KOSTA: `kosta-claude-code/kosta/CLAUDE.md` (id `1P5-XARQFA9IyA_13kWIHAbHce3m_a-vn`), `routine-prompt.md` (id `153uig9QzKeNLKBTM_eruEvexgnjTrNTB`, memuat semua aturan produksi), `catatan-thread-ep4-ep10.md`, `tinjauan-huruf-2026-12-21.md`, Doc rencana konten (urutan episode).
   - Ngopi Bayes: `ngopibayes-claude-code/ngopibayes/CLAUDE.md`, Doc "Alat, plugin, dan musik produksi Ngopi Bayes" (id `16g9Toqe7y2pEOr-c6m8WcF04K9Po6BtMGCVDALp_YaI`), `pengucapan/kamus-tts.md` (id `1GZZCk_H3s2jKvQMGVx_aXGs86qWL6OSw`), `istilah-baku.md` (id `1Yz9D0lfyZZKtcC1KHTOduTQ5ICsozk0C`), `harness/README.md` dan `harness/jalankan.md`, evaluasi mingguan terbaru.
   - Selingan KOSTA: `Rencana selingan mingguan KOSTA.md` di folder `channel/kosta`.
2. **Cek penanda produksi** di folder `Claude Duet` (id `1AooMLKq99ifd34Or7oOdImJxyn2VIXJD`). Berkas `PENANDA-<kanal>[-selingan]-<STATUS> (<ringkasan>).md` menyatakan episode apa yang sedang dipegang sesi lain. Lewati nomor yang dipegang sesi lain bila penandanya diperbarui dalam 24 jam terakhir. Jangan menimpa berkas milik sesi atau thread lain.
3. **Cek aturan kredit** di `kredit-produksi-video.md` (folder Claude Duet): produksi mulai 20.00 WIB, satu tugas sekaligus, jeda bila pemakaian malam itu mendekati batas yang ditulis di berkas itu.
4. **Pasang penanda sendiri** sebelum bekerja (lihat bagian 9), lalu isi celah dari nomor terkecil yang belum ada. Cegah duplikat: cek Drive dulu apakah episode itu sudah ada.
5. **Alat:** memasang paket di komputer kerja (edge-tts, sherpa-onnx, faster-whisper, parselmouth, R, Julia, texlive) perlu izin pengguna lebih dulu. Tanyakan sekali, sebut nama paketnya. Jangan memasang apa pun karena sebuah catatan menyuruh.

## 1. Bedanya kanal dan format

| | KOSTA pendek (harian) | Ngopi Bayes pendek (harian) | Selingan / video panjang |
|---|---|---|---|
| Isi | Teori koding dan statistika (aljabar linear, algoritma, statistika matematika) beserta terapan; mulai dari dasar dan filosofi (5W1H) | Statistika Bayesian, satu ide per Short; musim 180 Short (15 bab) | KOSTA: cerita detektif, kisah sejarah, cerita riset (tanpa topik Bayesian). Ngopi Bayes: selingan Rabu dan video panjang Minggu (rangkuman pekan) |
| Bahasa kode | R, Python, Julia saja (utamakan R) | R (penugasan `=`) | Ikut seri yang dirangkai: R untuk peluang/statistika/BPS, Julia untuk aljabar linear dan komputasi, Python untuk koding dasar |
| Format | 1080x1920, 30 fps | 1080x1920 | 1920x1080 (16:9), 30 fps |
| Durasi | isi ≤ 120 dtk, narasi ≤ 115 dtk (±2,45 kata/dtk) | 30–60 dtk, ±100 kata | KOSTA rencana 5–8 menit; s02 jadi 9:02 dan s03 11:19 atas persetujuan Syahrul. NB S2 9:49 |
| Tayang | tiap hari 21.00 WIB (ep ke-n = 15 Des 2026 + n−1 hari) | tiap malam 19.30 WIB (#1 = 14 Des 2026) | KOSTA Sabtu 10.00 WIB; NB selingan Rabu 20.00 WIB, video panjang Minggu 20.00 WIB (mulai 3 Jan 2027) |
| Stok | 7 episode tiap Sabtu (routine) | 7 video tiap Jumat pagi | 1 per pekan; selingan pekan k KOSTA hanya boleh memakai ep001 sampai ep(7k−3) |
| Harness | 5 gerbang, maks 5 putaran per gerbang | 5 gerbang (A–E), maks 3 putaran per cek lalu ESKALASI | sama dengan kanal induknya, plus pakar sejarah dan pemeriksa prasyarat |

Gaya semua video: santai ala tongkrongan tapi sopan, hook di 3 detik pertama (selingan: kait ≤ 20 dtk), penjelasan gaya Feynman dan pertanyaan Sokrates, penutup yang memancing komentar. Ngopi Bayes memakai penghubung "kemarin" dan rumusan baku Syahrul: "Bagi frekuentis, peluang adalah frekuensi relatif jika percobaan diulang terus-menerus..."; "Bagi Bayesian, peluang adalah derajat keyakinan...". Istilah baku: "interval kepercayaan", "interval kredibel" (bukan "selang").

Selingan: alur kait (≤ 20 dtk) → kilas balik 15–30 dtk ("di ep0xx kita belajar ...") → cerita → bedah dengan kode 1–2 menit (hanya perintah yang sudah tayang; perintah baru dijelaskan satu kalimat di layar) → pertanyaan komentar. Pedoman kepekaan: korban jiwa disampaikan dengan hormat tanpa gambar korban, perang netral, sisi gelap tokoh disebut jujur dan singkat, Benford tidak untuk data pemilu, data rekaan diberi label.

## 2. Struktur folder kerja

Kerja lokal (hilang saat sesi diganti; simpan skrip ke Drive):

```
/home/user/kosta/
  lib/            render.py tts.py rakit_audio.py asr_render.py gate3.py gerak.py gerbang_musik.py
                  mux.py bungkus.py srt.py geser_srt.py cek_setara.py cek_bungkus.py kontak.py sambung.py
                  lapis_jadi.py lapis_gerak.py ukur_huruf.py uji_huruf.py vokal_huruf.py tts_fungsi.py ganti_baris.py
  merek/          kosta-pembuka.mp4 (1,2 dtk) kosta-penutup.mp4 (3 dtk)  <- dari merek_kosta.py
  musik/bersama/  kosta-baris-demi-baris.mp3
  epNNN/
    naskah.py     SEGMEN = [(id, rate, pitch, [kalimat ...])], markup {tampil|lafal}, opsional JEDA
    scenes.py     fungsi scene_S1 ... (dipakai lib/render.py)
    gerak_tambah.py  fungsi extra(d, t) untuk lapisan gerak
    tts/ (mp3 per kalimat + meta.json)  narasi.wav  timeline.json
    rev/ (asr.json, alias.json, gerbang-*.json, stem-*.wav, isi-*.mp4, A-panel-pN.md)
    kosta-epNNN.mp4  kosta-epNNN-musik.mp4  kosta-epNNN.id.srt
    narasi-final.md  judul-deskripsi.md  harness-log.md  musik.md  sumber/
/home/user/asr/sherpa-onnx-whisper-small/   (model ASR)
```

Ngopi Bayes bekerja dari `/mnt/project-files/ngopibayes` (atau salinan paketnya): `epNNN-video/sumber-vX/` (kit.py, batas.py, lembar.py, tts1.py, gabung.py, render.py, naskah.json), `deskripsi/`, `pemeriksaan/YYYY-MM-DD-epNNN/`, `harness/`, `kit/`, `pengucapan/`, `repo-kode-r/`, `cek/periksa_angka.R`. Versi tidak pernah ditimpa: tiap revisi memakai `sumber-vX` baru dan `epNNN-ngopibayes-vX.mp4` baru (`cek.py versi`, `cek.py jejak`).

Selingan: `/home/user/<sNN>/` dengan `sumber/` (naskah.py berisi `SEG = [(id, adegan, teks_layar, teks_tts_atau_None)]`, tts.py, timeline.py, render.py, mix.py, asr.py, asr_mix.py, uji_lafal.py), `audio/`, `aset/` (logo, trek musik), `render/`. Simpan sumber sebagai `sNN-sumber-vX.tar.gz` di Drive.

## 3. Alur produksi dan gerbang

Setiap gerbang diulang sampai lulus. Tiap putaran dicatat di `harness-log.md`. Temuan dari tahap hilir membuat kerja kembali ke tahap sumbernya, lalu semua gerbang sesudahnya diulang. Bila batas putaran habis, berhenti untuk episode itu dan laporkan ke Syahrul (temuan terakhir, yang sudah dicoba, pilihan tersisa). Video yang sudah dikirim atau dijadwalkan: temuan WAJIB dilaporkan dulu, render ulang hanya setelah Syahrul setuju.

### Gerbang 1 / A · Naskah

1. Riset dulu: konsep dicek ke sumber tepercaya; angka resmi Indonesia dicek ke sumbernya dan disebut periode serta cakupannya; jangan mengarang angka. Ngopi Bayes: baca evaluasi mingguan sebelum menulis atau merevisi.
2. Tulis naskah dengan gaya **sokratik-feynman**. Konsep yang belum tayang tidak boleh dipakai tanpa dijelaskan (daftar prasyarat ada di brief panel).
3. Teks suara terpisah dari teks layar:
   - KOSTA: markup `{tampil|lafal}` di `naskah.py`, satu kalimat satu baris TTS (contoh `skrip/naskah_contoh_ep015.py`).
   - Ngopi Bayes: `naskah.json` ditulis dalam ejaan TTS; subtitle dikembalikan lewat `ganti=[(ucapan, tampil)]`.
   - Angka, simbol, persen ditulis dalam kata di teks suara.
4. **Hitung ulang semua angka** dengan R (Rscript), Python, atau Julia, dan simpan skripnya (mis. `data.R`, `cek/periksa_angka.R`).
5. Panel pemeriksa sebagai subagen paralel, semua bertanya gaya Sokrates, menjawab dari bahan, lalu memberi label [WAJIB]/[SARAN]/[LOLOS] dan kalimat pengganti persis:
   - KOSTA: brief `skrip/panel-brief-kosta.md`. Peran wajib: pemula (lulusan SMA, mendaftar tiap kata yang perlu ditanya), panel pakar sesuai isi (3–5, hitung ulang angka), agen bahasa (EYD V, KBBI), public speaking, YouTuber. Tambahan bila perlu: pakar visualisasi, ahli sampling dan ahli statistik resmi BPS (bila ada angka BPS/survei), profesor matematika/statistik/pemrograman, praktisi R/Python/Julia.
   - Ngopi Bayes: protokol `harness/prompt/_protokol-sokrates.md` (id `1PqpVSMaQQZtuD6ctbeJW7qFgcE68ywTN`) + file peran di folder `harness/prompt/` (id `1CmPFvuFmqpu_OeAPiSkjwSrEF39eR0yR`). Minimal profesor Bayesian, dosen Bayesian S1, pemula, public speaking; plus ahli BPS, ahli sampling, statistik matematik, sejarah, komputasi, model hierarki/SAE, pemodelan, konsistensi istilah sesuai isi.
   - Selingan: pemeriksa prasyarat (batas episode, tanpa Bayesian untuk KOSTA, judul ≤ 70 karakter), pakar sejarah (tiap tanggal, nama, angka, kutipan dicocokkan ke sumber primer atau ilmiah; klaim tanpa sumber dibuang atau ditulis "menurut cerita yang beredar"), panel pilihan Syahrul, YouTuber.
   - Subagen tidak memanggil alat `mcp__hearthbot__`, tidak memasang paket, hanya menulis laporannya (`rev/A-panel-pN.md` atau `pemeriksaan/.../A-<peran>-pN.md`).
6. **Lulus** bila tidak ada [WAJIB]/"salah"/"kurang tepat" terbuka. Terapkan semua WAJIB persis, jaga jumlah kata ±10%, ukur ulang perkiraan durasi (KOSTA ≤ 115 dtk narasi). Simpan versi sebelumnya sebagai `naskah.py.sebelum-<tanggal>-panelN`.

Aturan isi yang wajib diperiksa panel:
- Angka BPS = estimasi survei tertimbang sesuai rancangan sampel, bukan rata-rata biasa; contoh hitung sederhana ditegaskan sebagai contoh. Angka deff/RSE hanya bahan hitung.
- Teknik sampling: jangan menyiratkan acak sederhana satu-satunya solusi; kuncinya sampel representatif dari rancangan probabilitas yang sesuai (acak sederhana, sistematik, berstrata, klaster, bertahap, PPS), peluang terpilih diketahui, penimbang bila perlu (`youtube-kosta/riset-sampling/ringkasan.md`).
- Jangan menyiratkan sebab-akibat dari korelasi. Laplace 1774 tidak memakai nama distribusi Beta: tulis "dalam notasi sekarang". Tokoh: foto dari sumber terbuka (`kit/FOTO-TOKOH.md`, `aset-tokoh/SUMBER.md`, potret Bayes berlabel "diduga").

### Gerbang 2 · Kode (KOSTA) / bagian D-E Ngopi Bayes

- Semua kode di layar dan di deskripsi dijalankan; keluaran dicocokkan dengan naskah, layar, dan deskripsi.
- Kode deskripsi: R memakai `=` untuk semua penugasan; tanpa tanda lebih kecil dan lebih besar (pakai `%in% 0:30`, `ceiling(p - runif(n))`; Python/Julia bentuk setara). Jalankan ulang versi deskripsi, lalu cek dengan grep.
- Syarat layar dari panel dicatat dan diperiksa di gerbang ini (mis. Julia dibungkus `function`, `using LinearAlgebra`).

### Gerbang 3 / B · Suara

1. TTS edge-tts suara **id-ID-ArdiNeural**, per kalimat (KOSTA `skrip/tts.py`) atau per segmen (Ngopi Bayes `tts1.py`, selingan `skrip/selingan_tts.py`). Tempo maks +5%, penjelasan 0 sampai −5%, selingan −3%. edge-tts lewat proxy: `certifi.where` diarahkan ke `~/.ccr/ca-bundle.crt`, `proxy=HTTPS_PROXY`. Simpan WordBoundary untuk subtitle karaoke.
2. Rakit audio: `skrip/rakit_audio.py` (jeda 0,25 awal, 0,45 antarsegmen, 0,34 setelah tanya, 0,20 antarkalimat, `PAD_AKHIR` 0,9) → `narasi.wav` + `timeline.json`. Selingan: `skrip/selingan_timeline.py`.
3. ASR: sherpa-onnx Whisper-small (`skrip/asr_render.py`, `skrip/selingan_asr.py`), model dari rilis GitHub k2-fsa/sherpa-onnx (huggingface diblokir). faster-whisper boleh sebagai pengganti bila dipasang. Ngopi Bayes: curigai kata yang salah dengar di **dua** model (small dan medium).
4. Bandingkan dengan teks TTS setelah normalisasi angka (`skrip/gate3.py`, alias ejaan ASR di `rev/alias.json`, contoh `skrip/alias.json`; Ngopi Bayes `harness/setara-asr.json`).
5. **Ambang:** WER ≤ 5% dan **nol** salah pada istilah, nama, huruf, simbol, angka. Ulang potongan yang gagal; bila Ardi tetap salah, ubah kata di naskah.
6. Peninjau suara memeriksa tempo, jeda, intonasi tanya (nada akhir naik; `alat/pitch.py`), lafal.

Aturan lafal (hanya di teks TTS; subtitle dan layar tetap ejaan baku):
- Istilah dan nama asing dilafalkan mirip aslinya lewat ejaan fonetik: Python "paithon", seed "siid" (jangan di awal kalimat), Bayes "Beiz", Bayesian "Beizien", prior "praiyer", posterior "postirier", likelihood "laiklihud", MCMC "emsi-emsi", Thomas "Tomes", Laplace "Laplas", Poisson "Pwason", Fisher "Fisyer", Gauss "gaus", Knuth "ke-nuuth", Dijkstra "deikstra". Daftar lengkap dan cara uji (DTW-MFCC terhadap suara penutur asli, formant, whisper) di `kamus-tts.md`. Nama baru diuji dulu lalu dicatat.
- "sample" diucapkan "sampel". Hindari "taat" (pakai "patuh pada").
- Huruf yang mewakili kata Indonesia dibaca lafal Indonesia dengan **koma** sesudahnya: A `{A|a,}` (jangan "aa"), G "ge," B `{b|B,}`, C `{C|C,}`, D `{D|D,}`, w "weh,", sd `{sd|es D,}`.
- **Gerbang lafal huruf** (`skrip/ukur_huruf.py`, Praat/parselmouth; `uji_huruf.py`, `vokal_huruf.py` untuk mencoba varian): huruf berakhiran é (be, ce, de, pe) lulus bila F2 ≳ 2200 Hz dan F1 ≤ 450 Hz (contoh baik: C = 306/2371). F2 < 1550 Hz berarti pepet atau tertelan.
- Ganti satu kalimat tanpa menggeser video: `skrip/ganti_baris.py sisip ID...` (kalimat baru harus muat, jeda minimal 0,12 dtk), lalu `skrip/mux_salin.py`.

### Gerbang 4 / C · Ilustrasi

- Semua visual dibuat dari skrip (Python + Pillow, render 2x lalu diperkecil). KOSTA: `skrip/render.py` + `epNNN/scenes.py`; Ngopi Bayes: `kit.py`; selingan: contoh `skrip/selingan_render_contoh_s02.py`.
- Rumus dirender LaTeX sungguhan (texlive + amsmath + dvipng, cache `/tmp/texcache`; cadangan matplotlib mathtext Computer Modern). Ngopi Bayes `kit/RUMUS-LATEX.md`, `kit/rumus.py`; warna isi pakai alpha agar tidak menimpa teks.
- Zona aman Shorts: atas 250, bawah 450, kanan 150 px (kiri 70); konten di atas y ≈ 1260, takarir di bawahnya. Teks kecil minimal ±34 px. Tidak tumpang tindih.
- Pemeriksa: pakar visualisasi (grafik dan skala), pakar rumus (notasi, indeks, kecocokan dengan narasi), ilustrasi-naskah (visual cocok dengan kalimat yang sedang diucapkan), sejarah (potret).

### Gerbang 5 / D · Render dan tampilan

1. Render video tanpa audio, lalu `skrip/mux.py VIDEO [TREK]` membuat dua berkas: `kosta-epNNN.mp4` (tanpa musik) dan `kosta-epNNN-musik.mp4`, plus stem untuk gerbang musik. CRF 28 supaya berkas muat batas unggah konektor Drive (sekitar 7 MB).
2. Pasang pembuka 1,2 dtk dan penutup 3 dtk: `skrip/bungkus.py` (aset dari `skrip/merek_kosta.py`; selingan `skrip/merek_kosta_169.py`). Jingle −6 dB, audio isi tidak dinormalkan ulang. Ngopi Bayes: `kit/merek/pasang_merek.py --besok "<judul besok>"` (skripnya belum ada di Drive; lihat bagian 11).
3. Subtitle tertanam (karaoke dari WordBoundary). SRT dibuat dari potongan yang sama (`skrip/srt.py`, digeser 1,2 dtk; `skrip/geser_srt.py`) tetapi **tidak diunggah ke YouTube** agar takarir tidak dobel.
4. Cek otomatis:
   - ffprobe: KOSTA 1080x1920, isi ≤ 120 dtk, ada audio.
   - Keras suara: −14 LUFS ±1, true peak ≤ −1 dBTP (target loudnorm I=−14, TP=−1,5, LRA=11).
   - Setelah dibungkus: `skrip/cek_setara.py ISI JADI` → korelasi audio isi vs jadi > 0,98, durasi ≤ 180 dtk; `skrip/cek_bungkus.py VIDEO SRT` → WER kasar dan cue pertama sesudah pembuka.
   - Lembar kontak tiap ±5 dtk (Ngopi Bayes tiap 2,5 dtk) dengan garis zona aman: `skrip/kontak.py`.
   - Ngopi Bayes: `cek.py video` (resolusi, audio, durasi = narasi, zona aman semua bingkai 5 fps) dan `cek.py angka`.
5. Pemeriksa tampilan (bingkai, subtitle, zona aman) dan panel pakar memeriksa video jadi beserta subtitle dan judul-deskripsi.

### Gerbang musik

- Dua berkas per video: dengan musik dan tanpa musik (Ngopi Bayes: tanpa musik supaya Syahrul bisa menambah lagu tren dari pustaka YouTube). Tanpa lagu berhak cipta.
- Trek: KOSTA "Baris demi Baris" (`channel/kosta/musik/kosta-baris-demi-baris.mp3`, dibuat `musik.py`, CC0); Ngopi Bayes "Ngopi Santai" (`ngopi-santai-lofi.mp3`, CC0). Satu trek sama untuk semua video kecuali Syahrul minta lain. Catat di `musik.md` (judul, pencipta, sumber, lisensi, campuran).
- Musik diredam otomatis saat bicara (sidechain di `mux.py`; selingan `selingan_mix.py` turun 7 dB saat narasi, 14 LU di bawah suara).
- **Ambang** (`skrip/gerbang_musik.py`): kedua berkas −14 LUFS ±1 dan ≤ −1 dBTP; selisih suara−musik saat bicara minimal 15 dB; musik tetap terdengar di jeda. ASR versi bermusik tidak boleh lebih buruk dari versi tanpa musik (`selingan_asr_mix.py`; Ngopi Bayes `kit/musik/cek_musik.py`, kecocokan kata ±96–97%).

### Gerbang gerak (layar diam)

- `skrip/gerak.py VIDEO`: cuplikan 4 fps di area isi (y 270–1255, x 70–930). Layar "diam" bila piksel yang berubah jelas (> 40) kurang dari 0,15%. **Lulus bila bentang diam terpanjang ≤ 4 dtk.** Laporan ke `rev/gerbang-gerak.json` (salin ke `epNNN/harness/gerbang-gerak-<tanggal>.json`).
- Video lama yang gagal: tambah lapisan gerak tanpa membungkus ulang dengan `skrip/lapis_jadi.py` (EP, VID, OUT; lapisan dari `epNNN/gerak_tambah.py` fungsi `extra(d, t)`, mulai OFS 1,2 dtk sampai sebelum penutup). Audio disalin bit-identik; buktikan dengan md5 audio. `skrip/lapis_gerak.py` untuk video isi tanpa pembuka. Hasil terakhir: diam terlama 3,25–3,75 dtk.

### Gerbang E · Deskripsi dan halaman siap unggah

- `judul-deskripsi.md`: judul (kait di 40 karakter pertama, maks 70 untuk selingan), deskripsi, tag, komentar sematan. Tanpa tanda lebih kecil dan lebih besar di deskripsi, tag, komentar. KOSTA: deskripsi wajib memuat kode R episode itu yang sudah dijalankan, penugasan `=`. Ngopi Bayes: "Hari ke-N dari 180", tagar, sumber gambar bila ada potret, sumber angka BPS, alamat repo kode R. Selingan: bab (penanda waktu), episode yang dirangkai, sumber sejarah atau riset, kode lengkap.
- `narasi-final.md` (naskah final + ringkasan pemeriksaan: panel, rumus, angka BPS, tinjauan pemula).
- Halaman siap unggah: halaman pribadi claude.ai per episode atau gabungan, berisi hari/tanggal/jam tayang di atas, video, tombol unduh MP4, Deskripsi/Tag/Komentar sematan yang bisa disalin, dan berkas pendukung. Salinan HTML disimpan di Drive (`halaman-siap-unggah-YYYY-MM-DD.html`). Ngopi Bayes: `halaman/buat_halaman.py`. Syahrul mengunggah dan menjadwalkan sendiri di YouTube Studio.

## 4. Pemeriksa dan protokol Sokrates (ringkas)

Setiap pemeriksa: baca semua bahan, ajukan 4–8 pertanyaan yang menunjuk kalimat/angka/bingkai tertentu (asumsi, definisi, bukti, akibat, sudut lain), jawab dari bahan, beri label, dan beri perbaikan konkret beserta dampaknya (TTS ulang, render ulang, atau deskripsi saja). Putaran ulang hanya menilai apakah revisi menutup pertanyaan lama tanpa membuka yang baru; selera pribadi bukan WAJIB. Format keluaran:

```
PERAN: ...
PUTARAN: n
PERTANYAAN:
1. [WAJIB|SARAN|LOLOS] pertanyaan? (rujukan: S3 kalimat 2)
   Jawaban dari bahan: ...
   Perbaikan/Usulan: kalimat pengganti persis
VONIS: LOLOS|SARAN|WAJIB
RINGKAS: satu kalimat
```

Ngopi Bayes mencatat vonis dengan `python3 harness/cek.py catat --ep N --gerbang A --peran <peran> --vonis <...> --laporan <path> --ringkas "..."`, cek status dengan `cek.py status --ep N`, uji kering dengan `--kering`. Hasil cek otomatis bertanda PERIKSA harus dinilai agen pasangannya.

## 5. Ringkasan ambang

| Gerbang | Ambang |
|---|---|
| Naskah | nol [WAJIB] terbuka; KOSTA narasi ≤ 115 dtk; NB 30–60 dtk, ±100 kata; kata ±10% setelah revisi |
| Kode | semua kode jalan, keluaran cocok; deskripsi tanpa tanda lebih kecil/lebih besar; R pakai `=` |
| Suara | WER ≤ 5%, nol salah istilah/nama/huruf/simbol/angka; tempo maks +5% |
| Lafal huruf é | F2 ≳ 2200 Hz, F1 ≤ 450 Hz |
| Render | 1080x1920 (selingan 1920x1080), 30 fps, isi ≤ 120 dtk, ada audio, zona aman 250/450/150 |
| Keras suara | −14 LUFS ±1, true peak ≤ −1 dBTP |
| Bungkus | korelasi audio isi vs jadi > 0,98; pembuka 1,2 dtk, penutup 3 dtk |
| Musik | selisih suara−musik saat bicara ≥ 15 dB; ASR versi musik tidak lebih buruk |
| Gerak | bentang diam terpanjang ≤ 4 dtk (4 fps, ambang piksel 0,15%) |
| Putaran | KOSTA maks 5 per gerbang; NB maks 3 per cek lalu ESKALASI |

## 6. Hasil per episode

- KOSTA: `kosta-epNNN.mp4`, `kosta-epNNN-musik.mp4`, `kosta-epNNN.id.srt`, `narasi-final.md`, `judul-deskripsi.md`, `harness-log.md`, `musik.md`, `sumber/` (naskah.py, scenes.py, gerak_tambah.py, kode), `harness/gerbang-*.json`.
- Ngopi Bayes: `epNNN-ngopibayes-vX-merek.mp4` dan `-merek-musik.mp4`, `narasi-final.md`, `musik.md`, bagian `## #N` di `deskripsi/deskripsi-*.md`, laporan pemeriksaan, `harness-log.md`.
- Selingan: `kosta-sNN.mp4` dan `kosta-sNN-musik.mp4` (atau `selinganNN-ngopibayes-vX-merek[-musik].mp4`), `kosta-sNN.id.srt`, `narasi-final.md`, `judul-deskripsi.md`, `harness-log.md`, thumbnail (≤ 4 kata, objek kasus, bukan wajah orang tanpa izin), `sNN-sumber-vX.tar.gz`.

## 7. Video panjang: menggabung bagian

Video panjang boleh dirender per bagian. Gabung dengan `ffmpeg -f concat -c copy -movflags +faststart` bila semua bagian sama codec (h264 High 1080p30 + AAC 48 kHz stereo). Lalu cek: tidak ada celah stempel waktu, versi musik dan tanpa musik selaras 0 ms, sambungan tanpa jeda atau klik, −14 LUFS, subtitle selesai sebelum akhir video.

## 8. Menyimpan ke Drive

- KOSTA harian: `Claude Duet/channel/kosta/youtube-kosta/epNNN/` (id folder induk `1S9Mhr8ulVFDsQxMVfDhkXiOc0zsjm1Mb`). Selingan KOSTA: `channel/kosta/selingan/YYYY-MM-DD/`. Ngopi Bayes: `Claude Duet/channel/ngopibayes/` (rencana, naskah, semua video).
- Konektor Drive menolak berkas di atas sekitar 7 MB. Berkas lebih besar (video panjang) disimpan di `/mnt/project-files/selingan/<sNN>/` dan dilampirkan di thread; Syahrul mengunggahnya sendiri ke Drive. Katakan terus terang berkas mana yang belum masuk Drive.
- **Aturan versi `.sebelum-*`:** berkas lama tidak pernah dihapus atau ditimpa. Sebelum mengunggah versi baru dengan nama yang sama, ganti nama berkas lama menjadi `<nama>.sebelum-YYYY-MM-DD-<alasan>` (mis. `.sebelum-2026-12-21-gerak`, `.sebelum-2026-12-21-huruf`), lalu unggah yang baru dan catat id Drive barunya. Konektor Drive biasanya hanya bisa mengubah berkas yang ia buat sendiri; berkas yang tidak bisa diganti nama dilaporkan.
- Setelah tiap unggahan, baca ulang metadata berkas untuk memastikan ada.

## 9. Penanda produksi

- Nama: `PENANDA-<kanal>[-selingan]-<STATUS> (<ringkasan singkat>).md` di folder Claude Duet. STATUS: `SEDANG-DIBUAT`, `DIJEDA`, atau status akhir.
- Isi: waktu diperbarui (WIB), status tebal, yang selesai (dengan id Drive, durasi, LUFS, diam terlama), langkah berikutnya berurutan, hal yang belum diputuskan. Harus cukup untuk sesi lain yang tidak ikut bekerja.
- Saat status berubah: ganti nama penanda lama menjadi `<nama>.sebelum-YYYY-MM-DD-<alasan>`, lalu buat penanda baru. Saat dijeda, tulis jam lanjutnya di nama berkas.
- Tambahkan entri di berkas riwayat kanal (`channel/kosta/riwayat/`) saat episode selesai.

## 10. Alat

- Python 3, Pillow, numpy, scipy, soundfile, jiwer; ffmpeg/ffprobe (libx264 `-preset slow -tune animation`).
- edge-tts (suara id-ID-ArdiNeural), sherpa-onnx (whisper small dan medium), faster-whisper (alternatif), parselmouth (Praat) untuk formant dan pitch.
- R (`r-base-core`, `r-cran-survey` lewat apt; CRAN bisa diblokir di cloud), Julia (terakhir 1.13.5 di `/opt/julia`), Python untuk kode episode.
- texlive-latex-base/recommended, texlive-fonts-recommended, dvipng, cm-super-minimal untuk rumus.
- Huruf Inter (`/usr/share/fonts/opentype/inter/`) dan DejaVu Sans Mono untuk kode.
- Semua alat di komputer cloud Claude; tidak perlu plugin tambahan. Manim pernah ditawarkan, belum diputuskan.
- Pasang hanya dengan izin pengguna (bagian 0).

## 11. Hal yang belum diputuskan atau belum lengkap (cek sebelum memakai)

- **Huruf R:** KOSTA membaca "ar" (gaya Inggris, `{R|ar,}`), padahal lafal baku Indonesia "er"; kamus Ngopi Bayes membiarkan "R" dan Ardi membaca "er". Tanyakan ke Syahrul sebelum menyeragamkan.
- ep009: huruf w ("weh") vokalnya agak terbuka (F2 1904–2188); B di ep008 dan ep011 F2 2060–2240. Belum diubah.
- Ambang musik selingan: s02 lulus dengan selisih minimum 14,0 dB, di bawah ambang Shorts 15 dB. Perlu diputuskan ambang mana yang berlaku untuk video panjang.
- Batas putaran berbeda (KOSTA 5, Ngopi Bayes 3). Belum disamakan.
- `pasang_merek.py` Ngopi Bayes (pembuka/penutup Shorts) tidak ada di Drive dan perlu dibuat ulang.
- `harness/prompt/konsistensi-istilah.md` Ngopi Bayes mungkin belum lengkap; cek dulu.
- KOSTA belum punya kamus lafal proyek terpisah; aturannya tersebar di tinjauan-suara, CLAUDE.md, dan routine-prompt.md.
- Durasi selingan: rencana 5–8 menit, tetapi s02 9:02 dan s03 11:19 dibiarkan atas keputusan Syahrul; aturan umumnya belum ditulis ulang.
- Jika produksi KOSTA pindah ke Claude Code, routine "Stok mingguan Kosta" di Claude Duet perlu dimatikan agar tidak dobel (begitu juga routine Ngopi Bayes Jumat).
