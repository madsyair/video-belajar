# video-belajar

Skill Claude untuk memproduksi video belajar berbahasa Indonesia, dari naskah sampai berkas siap unggah:
video pendek vertikal (Shorts, 1080x1920) dan video panjang mendatar (1920x1080). Setiap tahap punya gerbang
mutu yang terukur: naskah, kode, suara, lafal huruf, render, musik dan keras suara, serta gerak layar.

Skill ini berlaku untuk kanal mana pun. Semua yang khas kanal (nama, logo, jadwal, trek musik, suara TTS, gaya,
daftar episode, kamus lafal) disimpan di `kanal.json` dan catatan kanal di folder kerja masing-masing, bukan di sini.

## Isi repositori

```
SKILL.md              kapan skill dipakai, alur produksi, ringkasan ambang lulus
kanal.contoh.json     templat konfigurasi kanal
kanal/                contoh pengaturan kanal (kosta.json, ngopibayes.json)
referensi/            rincian tiap tahap
  konfigurasi-kanal.md    kunci kanal.json, catatan kanal, struktur folder kerja
  naskah-dan-panel.md     gerbang naskah dan kode, aturan isi, protokol pemeriksa Sokrates
  brief-panel.md          templat brief panel pemeriksa naskah
  suara-dan-lafal.md      TTS, ASR, gerbang suara, aturan lafal, gerbang lafal huruf
  visual-dan-render.md    ilustrasi, rumus, zona aman, render, pembuka/penutup, subtitle, gerak
  musik-dan-keras-suara.md
  video-panjang.md
  publikasi-dan-arsip.md  judul-deskripsi, halaman siap unggah, aturan versi, penanda produksi
  alat.md
skrip/                skrip produksi video pendek; semua membaca skrip/konfig.py
  panjang/            skrip video panjang (TTS, timeline, campur musik, ASR)
.claude/agents/       agen pemeriksa angka BPS (angka dan versi rilisnya)
contoh/               contoh naskah, adegan (scenes.py), perender video panjang, alias ASR
```

## Memasang skill

Claude Code (komputer sendiri atau sesi awan):

```
git clone <alamat-repositori-ini> ~/.claude/skills/video-belajar
```

Pasang agennya: `mkdir -p ~/.claude/agents && cp ~/.claude/skills/video-belajar/.claude/agents/*.md ~/.claude/agents/`.

Perbarui dengan `git pull` di folder itu. Di claude.ai, unggah SKILL.md (atau zip folder ini) lewat menu Skills;
skrip dan referensi tetap diambil dari repositori ini.

## Menyiapkan kanal

1. Buat folder kerja untuk kanal, salin `kanal.contoh.json` ke sana sebagai `kanal.json`, lalu isi: nama kanal,
   slogan, handle, prefiks nama berkas, jadwal, trek musik, logo, suara TTS, folder model ASR, lama pembuka/penutup.
2. Siapkan catatan kanal: gaya dan aturan isi, daftar episode yang sudah tayang (prasyarat untuk pemeriksa),
   dan kamus lafal. Daftar kuncinya ada di `referensi/konfigurasi-kanal.md`.
3. Buat animasi pembuka dan penutup sekali per kanal: `python3 skrip/merek.py` (vertikal) dan
   `python3 skrip/merek.py --mendatar` (16:9), atau taruh berkas merek sendiri di folder `merek/`.

Skrip membaca konfigurasi dengan urutan: variabel lingkungan, lalu `kanal.json`, lalu nilai bawaan.
Variabel utama: `VB_KERJA` (folder kerja, bawaan folder saat ini), `EP` (folder episode pendek), `PJ` (folder video panjang).

## Alur singkat video pendek

Dari folder kerja kanal, dengan `S` = folder `skrip` skill ini:

```
export EP=ep001                      # berisi naskah.py dan scenes.py (lihat contoh/)
python3 $S/tts.py                    # suara per kalimat + batas kata
python3 $S/rakit_audio.py            # narasi.wav + timeline.json
python3 $S/render.py $EP/bisu.mp4    # gambar (Pillow) tanpa suara
python3 $S/mux.py $EP/bisu.mp4       # versi tanpa musik dan bermusik, -14 LUFS
python3 $S/gerbang_musik.py          # cek keras suara dan selisih suara-musik
python3 $S/bungkus.py                # pasang pembuka dan penutup
python3 $S/srt.py                    # SRT dari potongan subtitle yang sama
python3 $S/asr_render.py $EP/<prefiks>-$EP.mp4 && python3 $S/gerbang_suara.py   # cek ucapan dengan ASR
python3 $S/ukur_singkatan.py BPS "B pe es"                          # lafal singkatan (dieja pendek, tanpa koma)
python3 $S/ukur_huruf_id.py && python3 $S/ukur_er.py                 # lafal huruf tunggal dan R "er"
python3 $S/gerak.py $EP/<prefiks>-$EP-musik.mp4                                 # cek layar diam
python3 $S/gerbang_bps.py            # cek catatan angka BPS (ditulis agen pemeriksa-angka-bps)
```

Naskah dan panel pemeriksa dikerjakan sebelum langkah ini; lihat SKILL.md dan `referensi/`.
Video panjang memakai `skrip/panjang/` dan `contoh/panjang/` (lihat `referensi/video-panjang.md`).

## Alat yang dibutuhkan

Python 3 dengan Pillow, numpy, scipy, soundfile, jiwer, matplotlib; ffmpeg dan ffprobe; edge-tts (suara);
sherpa-onnx dengan model Whisper (ASR); praat-parselmouth (lafal huruf); R, Python, atau Julia untuk kode episode;
texlive dan dvipng untuk rumus (cadangan: matplotlib mathtext); huruf Inter dan DejaVu Sans Mono.
Rincian dan cara memasang di `referensi/alat.md`.
