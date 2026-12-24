# Konfigurasi kanal dan folder kerja

Semua yang khas kanal tinggal di folder kerja kanal, bukan di skill. Skrip membacanya lewat `skrip/konfig.py`.

## kanal.json

Salin `kanal.contoh.json` ke folder kerja sebagai `kanal.json`, lalu isi bersama pemakai. Urutan baca: variabel lingkungan > `kanal.json` > bawaan. Jalur relatif dibaca dari folder kerja.

| Kunci | Variabel lingkungan | Bawaan | Dipakai untuk |
|---|---|---|---|
| `nama_kanal` | `VB_NAMA` | Nama Kanal | pembuka, penutup, header video panjang |
| `slogan` | `VB_SLOGAN` | Belajar pelan-pelan, paham beneran | baris kedua pembuka |
| `handle` | `VB_HANDLE` | kosong | penutup (kosong = tidak tampil) |
| `prefiks_berkas` | `VB_PREFIKS` | video | nama berkas `<prefiks>-epNNN[-musik].mp4` |
| `jadwal_pendek`, `jadwal_panjang` | `VB_JADWAL_PENDEK`, `VB_JADWAL_PANJANG` | kalimat umum | baris jadwal di penutup |
| `label_panjang` | `VB_LABEL_PANJANG` | Video panjang | label di header video panjang |
| `ajakan_penutup` | `VB_AJAKAN` | Subscribe biar nggak ketinggalan | baris terakhir penutup |
| `logo` | `VB_LOGO` | kosong | PNG logo; kosong = lencana huruf awal nama kanal |
| `folder_merek` | `VB_MEREK` | merek | keluaran `merek.py`, masukan `bungkus.py` |
| `trek_musik` | `VB_MUSIK` | musik/trek.mp3 | trek latar bawaan `mux.py` dan `panjang/mix.py` |
| `suara_tts` | `VB_SUARA` | id-ID-ArdiNeural | suara edge-tts |
| `model_asr` | `VB_ASR` | ~/asr/sherpa-onnx-whisper-small | folder model Whisper sherpa-onnx |
| `bahasa_asr` | `VB_BAHASA_ASR` | id | bahasa ASR |
| `pembuka_detik`, `penutup_detik` | `VB_PEMBUKA_S`, `VB_PENUTUP_S` | 1,2 dan 3,0 | panjang animasi merek dan geser subtitle |
| `crf` | `CRF` | 28 | mutu enkode; 28 menjaga berkas pendek di bawah ±7 MB |

Variabel lain: `VB_KERJA` (folder kerja, bawaan folder saat ini), `VB_KANAL` (jalur kanal.json), `EP` (folder episode pendek), `PJ` (folder video panjang), `VB_CA` (bundel CA proxy, bawaan `~/.ccr/ca-bundle.crt`).

Kunci `catatan_kanal`, `kamus_lafal`, `daftar_episode` tidak dibaca skrip. Kunci itu menunjuk catatan yang harus dibaca Claude sebelum bekerja.

## Kunci lanjutan (`_lanjutan`)

Bagian `_lanjutan` di `kanal.json` tidak dibaca skrip. Bagian ini dibaca Claude sebelum bekerja dan mengalahkan bawaan skill:

| Kunci | Isi |
|---|---|
| `topik`, `gaya` | tema kanal dan gaya bicara |
| `bahasa_kode`, `bahasa_kode_utama`, `aturan_kode` | bahasa kode yang boleh dipakai dan aturannya (mis. R memakai `=`) |
| `format_pendek`, `format_panjang` | ukuran, batas durasi, bentuk video panjang |
| `putaran_maks`, `gerbang` | batas putaran per gerbang dan nama gerbang kanal |
| `panel` | peran pemeriksa wajib dan peran bila perlu; "pemeriksa konsep dan definisi sesuai rujukan" selalu ada di daftar wajib, "pemeriksa angka BPS" wajib bila episode memakai data BPS |
| `aturan_isi` | rumusan definisi, istilah baku, larangan |
| `lafal` | ejaan TTS khusus kanal (melengkapi kamus lafal) |
| `musik`, `ambang` | trek dan ambang yang berbeda dari bawaan |

Contoh lengkap: `kanal/kosta.json` (koding dan statistik, R/Python/Julia) dan `kanal/ngopibayes.json` (statistika Bayesian, R). Jadwal tayang, tempat simpan, dan data pribadi lain ditulis di salinan `kanal.json` milik pemakai, tidak di repositori.

## Catatan kanal yang disiapkan pemakai

Minta pemakai menyediakan (atau susun bersama dari keterangannya) dan simpan di folder kerja:

1. **Catatan kanal** (`catatan/kanal.md`): tema dan sasaran penonton, gaya bicara, bahasa kode yang dipakai, aturan isi khusus (istilah baku, rumusan definisi yang harus dipakai persis, larangan), format dan jadwal tayang, stok yang harus siap, ambang yang berbeda dari bawaan skill, batas putaran, aturan jam kerja atau kredit.
2. **Daftar episode** (`catatan/episode.md`): nomor, judul, tanggal tayang, konsep yang sudah diajarkan. Ini daftar prasyarat untuk panel: konsep yang belum tayang tidak boleh dipakai tanpa dijelaskan. Sertakan juga konsep yang dijadwalkan nanti (mis. "perulangan while baru di ep044").
3. **Kamus lafal** (`catatan/kamus-lafal.md`): ejaan TTS untuk istilah, nama, dan huruf, beserta hasil ujinya. Mulai dari daftar di `referensi/suara-dan-lafal.md`.
4. **Trek musik** dan **logo**, beserta lisensinya.
5. **Tempat simpan** hasil (folder Drive atau folder lain) dan siapa yang mengunggah ke platform.

## Struktur folder kerja

```
<folder kerja kanal>/
  kanal.json
  catatan/        kanal.md  episode.md  kamus-lafal.md
  merek/          pembuka.mp4 penutup.mp4 (+ -169 untuk video panjang)   <- merek.py
  musik/          trek.mp3
  epNNN/
    naskah.py     SEGMEN = [(id, tempo, nada, [kalimat ...])], markup {tampil|lafal}, opsional JEDA
    scenes.py     header(d, t) dan scene_<ID>(d, t) untuk render.py (contoh: contoh/scenes_pendek.py)
    gerak_tambah.py  extra(d, t) untuk lapisan gerak (opsional)
    tts/          mp3 per kalimat + meta.json
    narasi.wav  timeline.json
    rev/          asr.json alias.json gerbang-*.json stem-*.wav isi-*.mp4 laporan panel
    <prefiks>-epNNN.mp4  <prefiks>-epNNN-musik.mp4  <prefiks>-epNNN.id.srt
    narasi-final.md  judul-deskripsi.md  harness-log.md  musik.md  sumber/
  sNN/            video panjang (PJ): naskah.py audio/ aset/ render/ timeline.json voice.wav
```

Folder kerja di komputer awan hilang saat sesi diganti. Simpan skrip episode (`naskah.py`, `scenes.py`, kode) bersama hasilnya.
