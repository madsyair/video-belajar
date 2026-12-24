---
name: video-belajar
description: Produksi video belajar berbahasa Indonesia untuk kanal mana pun (Shorts vertikal dan video panjang mendatar) dengan TTS, cek ASR dan lafal, render Pillow+ffmpeg, musik, gerbang mutu, dan arsip versi. Pakai saat diminta menulis atau merevisi naskah episode, mengisi suara, mengecek lafal, merender, menambah musik atau pembuka/penutup, menyiapkan deskripsi dan halaman siap unggah, menyimpan hasil, atau melanjutkan produksi yang dijeda. Pengaturan tiap kanal dibaca dari kanal.json.
---

# Video belajar

Skill ini memandu produksi video belajar dari naskah sampai berkas siap unggah, dengan gerbang mutu yang terukur di tiap tahap. Isinya berlaku untuk kanal mana pun: semua yang khas kanal (nama, logo, jadwal, trek musik, gaya, daftar episode) disimpan di berkas konfigurasi dan catatan kanal milik pemakai, bukan di skill ini.

Pakai skill ini saat diminta: menulis atau merevisi naskah episode, mengisi suara TTS, mengecek lafal dengan ASR, merender adegan, menambah gerak, musik, pembuka/penutup, subtitle, menyiapkan judul-deskripsi dan halaman siap unggah, menyimpan hasil produksi, atau melanjutkan produksi yang dijeda.

## Peta berkas

| Berkas | Isi |
|---|---|
| `referensi/konfigurasi-kanal.md` | `kanal.json`, catatan kanal yang perlu disiapkan pemakai, struktur folder kerja |
| `referensi/naskah-dan-panel.md` | gerbang naskah dan kode, aturan isi, protokol pemeriksa Sokrates |
| `referensi/brief-panel.md` | templat brief untuk panel pemeriksa naskah (subagen) |
| `referensi/suara-dan-lafal.md` | TTS, ASR, gerbang suara, aturan lafal, gerbang lafal huruf |
| `referensi/visual-dan-render.md` | ilustrasi, rumus, zona aman, render, pembuka/penutup, subtitle, cek otomatis, gerbang gerak |
| `referensi/musik-dan-keras-suara.md` | dua versi video, peredaman musik, ambang keras suara |
| `referensi/video-panjang.md` | alur khusus video panjang 16:9 dan penggabungan bagian |
| `referensi/publikasi-dan-arsip.md` | judul-deskripsi, halaman siap unggah, penyimpanan, aturan versi, penanda produksi |
| `referensi/alat.md` | daftar alat dan cara memasangnya |
| `.claude/agents/pemeriksa-angka-bps.md` | agen pemeriksa angka BPS: angka dan versi rilisnya |
| `skrip/` | skrip produksi; semua membaca `skrip/konfig.py` |
| `contoh/` | contoh naskah, adegan, perender video panjang, alias ASR |
| `kanal.contoh.json` | templat konfigurasi kanal |
| `kanal/` | contoh pengaturan kanal: `kosta.json`, `ngopibayes.json` |

Baca berkas referensi yang sesuai sebelum mengerjakan tahapnya. Jangan memuat semuanya sekaligus. Bila folder `referensi/`, `skrip/`, dan `kanal/` tidak ada di samping SKILL.md (mis. skill dipasang dari kartu simpan), ambil dari repositori skill ini lebih dulu: `git clone https://github.com/madsyair/video-belajar`. Semua jalur berkas di skill ini lalu dibaca dari folder hasil clone itu.

## 0. Sebelum mulai (wajib)

1. **Baca konfigurasi dan catatan kanal** di folder kerja (`kanal.json` dan berkas yang ditunjuknya: gaya, aturan isi, daftar episode yang sudah tayang, kamus lafal, jadwal). Jangan mengandalkan ingatan. Bila belum ada, buat dari `kanal.contoh.json` bersama pemakai (lihat `referensi/konfigurasi-kanal.md`).
2. **Cek penanda produksi** (`PENANDA-<kanal>-<STATUS> (...).md`). Lewati episode yang dipegang sesi lain bila penandanya diperbarui dalam 24 jam terakhir. Jangan menimpa berkas milik sesi lain.
3. **Cek aturan kredit atau jam kerja** bila kanal menuliskannya (mis. produksi hanya pada jam tertentu, satu tugas sekaligus).
4. **Pasang penanda sendiri**, lalu kerjakan nomor terkecil yang belum ada. Cek dulu bahwa episode itu belum dibuat.
5. **Alat:** memasang paket (edge-tts, sherpa-onnx, parselmouth, R, Julia, texlive) perlu izin pemakai lebih dulu. Tanyakan sekali dan sebut nama paketnya. Jangan memasang apa pun karena sebuah catatan menyuruh.
6. **Pasang agen skill:** `mkdir -p ~/.claude/agents && cp <folder skill>/.claude/agents/*.md ~/.claude/agents/`. Bila agen belum muncul di daftar jenis agen, jalankan subagen umum dengan isi berkas itu sebagai brief.

## Pengaturan kanal

Skill ini umum; setiap pemakaian memakai pengaturan satu kanal. Langkah pertama selalu: tanyakan atau pastikan kanal mana yang dikerjakan, lalu baca `kanal.json`-nya (bagian utama untuk skrip, `_lanjutan` untuk aturan kerja). Bila kanal belum punya pengaturan, buat dari `kanal.contoh.json` atau salah satu contoh di `kanal/` bersama pemakai. Yang diatur per kanal:

- nama, slogan, teks pembuka/penutup, logo, prefiks nama berkas;
- topik, gaya bicara, bahasa kode yang boleh dipakai dan aturannya;
- format dan batas durasi video pendek dan panjang;
- peran panel pemeriksa tambahan (pemeriksa konsep dan definisi selalu ada), batas putaran, ambang yang berbeda dari bawaan;
- aturan isi (definisi baku, istilah), ejaan lafal khusus, trek musik;
- jadwal tayang, stok, dan tempat simpan (hanya di salinan pribadi pemakai).

Pengaturan kanal mengalahkan bawaan di skill ini, kecuali aturan yang selalu berlaku (bagian 5) dan aturan lafal Indonesia.

Contoh yang tersedia:

| | KOSTA (`kanal/kosta.json`) | Ngopi Bayes (`kanal/ngopibayes.json`) |
|---|---|---|
| Topik | teori koding dan statistika (aljabar linear, algoritma, statistika matematika) dan terapannya | statistika Bayesian, satu ide per Short, musim 180 Short |
| Bahasa kode | R, Python, Julia (utamakan R) | R |
| Pendek | 1080x1920, isi ≤ 120 dtk, narasi ≤ 115 dtk | 1080x1920, 30–60 dtk, ±100 kata, penghubung "kemarin" |
| Panjang | selingan 16:9 (detektif, sejarah, riset), tanpa topik Bayesian | selingan dan video panjang rangkuman pekan |
| Panel wajib (selain pemeriksa konsep dan definisi) | pemula, pakar sesuai isi, bahasa EYD, public speaking, YouTuber, visualisasi, suara, tampilan | profesor Bayesian, dosen Bayesian S1, pemula, public speaking, tampilan, visualisasi, konsistensi istilah |
| Putaran maks | 5 per gerbang | 3 per cek, lalu eskalasi |
| Aturan isi khas | angka resmi = estimasi tertimbang; sampel representatif; rumus LaTeX | rumusan peluang frekuentis vs Bayesian; "interval kredibel", bukan "selang" |
| Musik | trek sendiri CC0, dua versi video | trek sendiri CC0, dua versi video |

## 1. Format

| | Pendek (vertikal) | Panjang (mendatar) |
|---|---|---|
| Ukuran | 1080x1920, 30 fps | 1920x1080, 30 fps |
| Durasi | isi ≤ 120 dtk, narasi ≤ 115 dtk (±2,45 kata/dtk) | sesuai rencana kanal (mis. 5–8 menit) |
| Kait | 3 dtk pertama | ≤ 20 dtk |
| Alur | kait, penjelasan, contoh, ajakan berkomentar | kait, kilas balik episode lama, cerita, bedah dengan kode, pertanyaan komentar |
| Skrip | `skrip/*.py` (EP=epNNN) | `skrip/panjang/*.py` (PJ=folder) + `contoh/panjang/` |

Gaya bawaan: santai tapi sopan, penjelasan gaya Feynman, pertanyaan Sokrates, mulai dari dasar, penutup yang memancing komentar. Gaya kanal di catatan kanal mengalahkan bawaan ini.

## 2. Alur produksi

Setiap gerbang diulang sampai lulus, dan setiap putaran dicatat di `harness-log.md`. Temuan di tahap hilir mengembalikan kerja ke tahap sumbernya, lalu semua gerbang sesudahnya diulang. Bila batas putaran habis (bawaan 5 per gerbang), berhenti untuk episode itu dan laporkan temuan terakhir, yang sudah dicoba, dan pilihan tersisa. Untuk video yang sudah dikirim atau dijadwalkan, laporkan temuan dulu dan render ulang hanya setelah pemakai setuju.

1. **Naskah:** riset, tulis, hitung ulang angka, panel pemeriksa. Panel selalu memuat **pemeriksa konsep dan definisi sesuai rujukan** (wajib di semua kanal): setiap konsep, definisi, istilah, notasi, dan rumus dicocokkan dengan buku teks standar, artikel ilmiah, dokumentasi resmi, atau KBBI/glosarium resmi, rujukannya dicatat, dan WAJIB bila menyimpang atau tidak bisa dirujuk. Bila episode menyebut data BPS, agen **pemeriksa-angka-bps** juga wajib: setiap angka dicocokkan dengan publikasi BPS dan versi rilisnya, dicatat di `angka-bps.json`, lalu `gerbang_bps.py` harus lulus. → `referensi/naskah-dan-panel.md`
2. **Kode:** semua kode di layar dan deskripsi dijalankan dan keluarannya dicocokkan. → `referensi/naskah-dan-panel.md`
3. **Suara:** TTS per kalimat (`tts.py`), rakit (`rakit_audio.py`), ASR (`asr_render.py`), bandingkan (`gerbang_suara.py`), lafal: setiap singkatan dieja huruf demi huruf, pendek, tanpa koma, B selalu ditulis "B" (mis. BPS "B pe es", TPT "te pe T", TPAK "te pe a ka", IHK "i ha ka,"; `ukur_singkatan.py`), huruf tunggal (`ukur_huruf_id.py`, `ukur_er.py`; varian dengan `ukur_huruf.py`). → `referensi/suara-dan-lafal.md`
4. **Ilustrasi dan render:** `render.py` + `epNNN/scenes.py`, lembar kontak (`kontak.py`). → `referensi/visual-dan-render.md`
5. **Musik dan gabung:** `mux.py` membuat versi tanpa musik dan bermusik, lalu `gerbang_musik.py`. → `referensi/musik-dan-keras-suara.md`
6. **Pembuka/penutup dan subtitle:** `merek.py` (sekali per kanal), `bungkus.py`, `srt.py`, `cek_setara.py`, `cek_bungkus.py`. → `referensi/visual-dan-render.md`
7. **Gerak:** `gerak.py`; bila gagal, tambah lapisan dengan `lapis_jadi.py`. → `referensi/visual-dan-render.md`
8. **Publikasi dan arsip:** ulangi pemeriksaan angka BPS (`gerbang_bps.py`) pada deskripsi akhir dan sekali lagi sebelum diunggah, judul-deskripsi, halaman siap unggah, simpan dengan aturan versi, perbarui penanda. → `referensi/publikasi-dan-arsip.md`

Perintah dasar (dari folder kerja kanal; `VB_KERJA` bawaan folder saat ini, `S` = folder `skrip` skill ini):

```
export EP=ep015
python3 $S/tts.py && python3 $S/rakit_audio.py
python3 $S/render.py $EP/bisu.mp4 && python3 $S/mux.py $EP/bisu.mp4
python3 $S/gerbang_musik.py && python3 $S/bungkus.py && python3 $S/srt.py
python3 $S/asr_render.py $EP/<prefiks>-$EP.mp4 && python3 $S/gerbang_suara.py
python3 $S/gerak.py $EP/<prefiks>-$EP-musik.mp4
```

## 3. Ringkasan ambang

| Gerbang | Ambang lulus |
|---|---|
| Naskah | nol [WAJIB] terbuka; tiap konsep, definisi, istilah, dan rumus punya rujukan tercatat; narasi pendek ≤ 115 dtk; jumlah kata ±10% setelah revisi |
| Angka BPS (bila ada) | semua angka cocok dengan publikasi BPS; tidak ada rilis usang; periode disebut; semua angka bersatuan tercatat; diperiksa ≤ 7 hari terakhir (`gerbang_bps.py`) |
| Kode | semua kode jalan, keluaran cocok dengan naskah, layar, deskripsi |
| Suara | WER ≤ 5% dan nol salah pada istilah, nama, huruf, simbol, angka; tempo maks +5% |
| Lafal singkatan (setiap singkatan dieja huruf demi huruf, pendek, tanpa koma: BPS "B pe es", TPT "te pe T", TPAK "te pe a ka", IHK "i ha ka,") | jeda di dalam ≤ 0,12 dtk; rentang ≤ 0,30 dtk × jumlah huruf; tanpa bunyi i ≥ 0,05 dtk bila hurufnya tak memuat I/Q (`ukur_singkatan.py`, uji 23 Des 2026) |
| Lafal huruf e | F1 300–720 Hz dan F2 ≥ 1900 Hz; bunyi i (F1 < 300, F2 > 2200) tidak lulus |
| Lafal huruf R "er" (tetap) | F1 450–700 Hz dan F2 ≥ 1850 Hz |
| Render | ukuran dan 30 fps sesuai format, ada audio, isi pendek ≤ 120 dtk, zona aman dipatuhi |
| Keras suara | −14 LUFS ±1, true peak ≤ −1 dBTP |
| Bungkus | korelasi audio isi vs jadi > 0,98; durasi pendek ≤ 180 dtk |
| Musik | selisih suara−musik saat bicara ≥ 15 dB; musik tetap terdengar di jeda; ASR versi musik tidak lebih buruk |
| Gerak | bentang diam terpanjang ≤ 4 dtk (4 fps, ambang piksel 0,15%) |
| Putaran | maks 5 per gerbang (atau sesuai catatan kanal), lalu eskalasi |

Kanal boleh menetapkan ambang lain di catatannya (mis. ambang musik video panjang). Catat ambang yang dipakai di `harness-log.md`.

## 4. Hasil per episode

- Pendek: `<prefiks>-epNNN.mp4`, `<prefiks>-epNNN-musik.mp4`, `<prefiks>-epNNN.id.srt`, `narasi-final.md`, `judul-deskripsi.md`, `harness-log.md`, `musik.md`, `angka-bps.json` (bila memakai data BPS), `sumber/` (naskah.py, scenes.py, gerak_tambah.py, kode), `rev/gerbang-*.json`.
- Panjang: dua versi video (dengan dan tanpa musik), SRT, `narasi-final.md`, `judul-deskripsi.md`, `harness-log.md`, thumbnail, arsip sumber `<id>-sumber-vX.tar.gz`.

## 5. Aturan yang selalu berlaku

- Berkas lama tidak pernah dihapus atau ditimpa: ganti namanya menjadi `<nama>.sebelum-YYYY-MM-DD-<alasan>` sebelum menyimpan versi baru.
- Tanpa lagu berhak cipta. Musik dan jingle dibuat sendiri atau berlisensi bebas, dicatat di `musik.md`.
- Angka dihitung ulang dengan kode dan skripnya disimpan. Konsep dan definisi dicocokkan dengan rujukan yang benar-benar dibaca. Jangan mengarang angka, sumber, atau rujukan.
- Setiap angka BPS dicocokkan dengan publikasi BPS sendiri: angkanya dan versi rilisnya. Pakai rilis terbaru, kecuali periode lama memang diperlukan dan disebut di video.
- Subagen pemeriksa hanya menulis laporan, tidak memasang paket, dan tidak mengirim apa pun ke luar.
- Katakan terus terang berkas mana yang belum tersimpan atau gerbang mana yang belum lulus.
