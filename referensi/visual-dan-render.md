# Ilustrasi, render, pembuka/penutup, subtitle, dan gerak

## Gerbang ilustrasi

- Semua visual dibuat dari skrip (Python + Pillow, dirender 2x lalu diperkecil untuk antialias).
  - Video pendek: `skrip/render.py` + `epNNN/scenes.py`. `scenes.py` wajib berisi `header(d, t)` dan `scene_<ID>(d, t)` untuk tiap segmen naskah. Pembantu yang tersedia: `text`, `label`, `rrect`, `circ`, `lin`, `sorot`, `sorot_baris`, `tex`, `tlabel`, `ikon`, warna, dan fungsi waktu (`ts`, `te`, `wt`, `prog`, `pop`). Contoh: `contoh/scenes_pendek.py`.
  - Video panjang: contoh perender `contoh/panjang/render.py`.
- Rumus dirender dengan LaTeX sungguhan bila tersedia (texlive + amsmath + dvipng, cache `/tmp/texcache`). `render.py` memakai matplotlib mathtext (Computer Modern) sebagai cadangan. Warna isi grafik memakai alpha agar tidak menimpa teks.
- **Zona aman video pendek:** atas 250, bawah 450, kanan 150, kiri 70 px. Konten di atas y ≈ 1260, takarir di bawahnya. Teks kecil minimal ±34 px. Tidak ada yang tumpang tindih.
- Setiap visual cocok dengan kalimat yang sedang diucapkan; sorot angka atau baris kode yang sedang dibahas.
- Pemeriksa: pakar visualisasi (jenis grafik, skala), pakar rumus (notasi, indeks, kecocokan dengan narasi), ilustrasi-naskah (visual sesuai kalimat), sejarah (potret).

## Gerbang render dan tampilan

1. Render video bisu: `python3 skrip/render.py epNNN/bisu.mp4` (`RANGE=a,b` untuk potongan; argumen detik tambahan membuat cuplikan PNG). Lalu `skrip/mux.py` (lihat `referensi/musik-dan-keras-suara.md`).
2. **Pembuka dan penutup:** `skrip/merek.py` membuat `pembuka.mp4` (bawaan 1,2 dtk) dan `penutup.mp4` (3 dtk) dari `kanal.json` (nama, slogan, handle, jadwal, ajakan, logo) dengan jingle sintesis; `--mendatar` untuk versi 16:9. Cukup sekali per kanal, lalu ditinjau pemakai. `skrip/bungkus.py` memasangnya ke kedua versi video (jingle −6 dB, audio isi tidak dinormalkan ulang; isi lama disimpan di `rev/isi-*.mp4`).
3. **Subtitle** tertanam (karaoke dari WordBoundary). SRT dibuat dari potongan yang sama (`skrip/srt.py`, sudah digeser sepanjang pembuka; `skrip/geser_srt.py` untuk SRT lain). Jangan unggah SRT ke platform bila subtitle sudah tertanam, agar tidak dobel.
4. **Cek otomatis:**
   - ffprobe: ukuran sesuai format, isi pendek ≤ 120 dtk, ada audio.
   - Keras suara: −14 LUFS ±1, true peak ≤ −1 dBTP.
   - Setelah dibungkus: `skrip/cek_setara.py ISI JADI` (korelasi audio isi vs jadi > 0,98, durasi ≤ `MAKS_S` bawaan 180) dan `skrip/cek_bungkus.py VIDEO SRT` (WER kasar per cue dan cue pertama sesudah pembuka).
   - Lembar kontak tiap ±5 dtk dengan garis zona aman: cuplikan dari `render.py epNNN/cuplik 1 5 10 ...`, lalu `skrip/kontak.py epNNN/cuplik kontak.png`. Lihat lembarnya sebelum menyatakan lulus.
5. Pemeriksa tampilan (bingkai, subtitle, zona aman) dan panel pakar memeriksa video jadi beserta subtitle dan judul-deskripsi.

Potongan yang salah bisa dirender ulang saja: `RANGE=a,b python3 skrip/render.py potongan.mp4`, lalu `skrip/sambung.py LAMA POTONGAN a b KELUARAN`.

## Gerbang gerak (layar diam)

- `skrip/gerak.py VIDEO`: cuplikan 4 fps di area isi (y 270–1255, x 70–930). Layar dianggap diam bila piksel yang berubah jelas (> 40) kurang dari 0,15%. **Lulus bila bentang diam terpanjang ≤ 4 dtk.** Laporan ke `rev/gerbang-gerak.json`.
- Perbaikan utama ada di `scenes.py`: animasi masuk bertahap, sorotan, penghitung, grafik yang tumbuh. `render.py` sudah memberi latar titik berdenyut dan bilah kemajuan, tetapi itu sengaja di bawah ambang.
- Video lama yang gagal: tambah lapisan gerak tanpa membungkus ulang dengan `EP=.. VID=.. OUT=.. python3 skrip/lapis_jadi.py` (lapisan dari `epNNN/gerak_tambah.py` fungsi `extra(d, t)`, mulai setelah pembuka sampai sebelum penutup). Audio disalin bit-identik; buktikan dengan md5 audio. `skrip/lapis_gerak.py` untuk video isi tanpa pembuka. Jangan render penuh ulang episode lama bila `render.py` sudah berubah gaya.
