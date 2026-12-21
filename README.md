# video-belajar

Skill Claude untuk memproduksi video belajar berbahasa Indonesia: video pendek vertikal dan video panjang mendatar,
dari naskah sampai berkas siap unggah, dengan gerbang mutu terukur (naskah, kode, suara, lafal, render, musik, gerak).

- `SKILL.md`: kapan dipakai, alur, ringkasan ambang.
- `referensi/`: rincian tiap gerbang, templat brief panel, konfigurasi kanal, alat.
- `skrip/`: skrip produksi (Python + ffmpeg); semua membaca `skrip/konfig.py`.
- `contoh/`: contoh naskah, adegan, perender video panjang, alias ASR.
- `kanal.contoh.json`: templat konfigurasi kanal (nama, logo, jadwal, trek musik, suara TTS, model ASR).

Mulai: salin `kanal.contoh.json` ke folder kerja kanal sebagai `kanal.json`, isi, lalu jalankan skrip dari folder itu.
Rincian di `referensi/konfigurasi-kanal.md`.

Memasang sebagai skill Claude Code:

```
git clone <alamat-repositori-ini> ~/.claude/skills/video-belajar
```
