# Gerbang naskah, gerbang kode, dan protokol pemeriksa

## Gerbang naskah

1. **Riset dulu.** Konsep dicek ke sumber tepercaya. Angka resmi dicek ke sumber aslinya, dengan periode dan cakupannya. Jangan mengarang angka atau sumber. Baca evaluasi atau umpan balik terbaru kanal bila ada.
2. **Tulis** dengan gaya kanal (bawaan: Feynman dan Sokrates). Konsep yang belum tayang (lihat daftar episode kanal) tidak boleh dipakai tanpa dijelaskan.
3. **Teks suara terpisah dari teks layar.**
   - Video pendek: markup `{tampil|lafal}` di `epNNN/naskah.py`, satu kalimat satu baris TTS (contoh `contoh/naskah_pendek.py`).
   - Video panjang: `SEG = [(id, adegan, teks_layar, teks_tts_atau_None)]` (contoh `contoh/panjang/naskah.py`).
   - Angka, simbol, dan persen ditulis dalam kata di teks suara.
4. **Hitung ulang semua angka** dengan R, Python, atau Julia, dan simpan skripnya (mis. `sumber/data.R`).
5. **Panel pemeriksa** dijalankan sebagai subagen paralel dengan brief dari `referensi/brief-panel.md`. Peran wajib:
   - pemula (lulusan SMA): mendaftar tiap kata atau frasa yang perlu ditanya maksudnya;
   - pemeriksa konsep dan definisi sesuai rujukan: setiap konsep, definisi, istilah, notasi, dan rumus di naskah, layar, dan deskripsi dicocokkan dengan rujukan tepercaya (buku teks standar, artikel ilmiah atau ulasan bertelaah, dokumentasi resmi bahasa atau paket; KBBI dan glosarium resmi untuk istilah). Rujukan yang dipakai dicatat (penulis, judul, tahun, bab atau halaman, atau URL resmi). WAJIB bila definisi menyimpang dari rujukan, rumus atau notasi tidak cocok, atau klaim tidak bisa dirujuk;
   - pemeriksa angka BPS (wajib bila episode menyebut data BPS): agen `.claude/agents/pemeriksa-angka-bps.md`, lihat bagian di bawah;
   - 3–5 pakar sesuai isi: teori, definisi, kebenaran angka (hitung ulang);
   - agen bahasa (EYD V, KBBI);
   - public speaking (ritme untuk TTS, kalimat terlalu panjang, jeda);
   - YouTuber (kait, retensi, penutup yang memancing komentar).
   Tambahan sesuai isi: pakar visualisasi, ahli sampling dan statistik resmi (bila ada angka survei), profesor matematika/statistik/pemrograman, praktisi bahasa kode yang dipakai. Video panjang bercerita: pemeriksa prasyarat (hanya episode yang sudah tayang, judul ≤ 70 karakter) dan pakar sejarah (tiap tanggal, nama, angka, kutipan dicocokkan ke sumber primer atau ilmiah; klaim tanpa sumber dibuang atau ditulis "menurut cerita yang beredar").
   Subagen tidak memanggil alat pesan, tidak memasang paket, hanya menulis laporannya ke `rev/A-panel-pN.md`.
6. **Lulus** bila tidak ada [WAJIB], "salah", atau "kurang tepat" yang terbuka. Terapkan semua WAJIB persis, jaga jumlah kata ±10%, ukur ulang perkiraan durasi (pendek: narasi ≤ 115 dtk pada ±2,45 kata/dtk). Simpan versi sebelumnya sebagai `naskah.py.sebelum-<tanggal>-panelN`.

### Aturan isi yang wajib diperiksa panel

- Angka statistik resmi dari survei adalah estimasi tertimbang sesuai rancangan sampel, bukan rata-rata biasa. Contoh hitung sederhana ditegaskan sebagai contoh. Sebut periode dan cakupan.
- Teknik sampling: jangan menyiratkan acak sederhana satu-satunya cara. Kuncinya sampel representatif dari rancangan probabilitas yang sesuai (acak sederhana, sistematik, berstrata, klaster, bertahap, PPS), peluang terpilih diketahui, dan penimbang bila perlu.
- Jangan menyiratkan sebab-akibat dari korelasi.
- Fakta sejarah memakai istilah zamannya; notasi modern ditandai "dalam notasi sekarang". Potret tokoh dari sumber terbuka dengan sumber dicatat; potret yang tidak pasti diberi label "diduga".
- Video bercerita: korban disampaikan dengan hormat tanpa gambar korban, perang dibahas netral, sisi gelap tokoh disebut jujur dan singkat, data rekaan diberi label.
- Aturan isi khusus kanal (istilah baku, rumusan definisi) dari catatan kanal.

### Pemeriksa konsep dan definisi (wajib di semua kanal)

- Buat daftar semua konsep, definisi, istilah, notasi, rumus, dan klaim teori di naskah, teks layar, dan deskripsi.
- Untuk tiap butir, cari rumusannya di rujukan tepercaya: buku teks standar di bidangnya, artikel ilmiah atau ulasan bertelaah, dokumentasi resmi bahasa atau paket (untuk fungsi dan perilaku kode), serta KBBI, glosarium, atau padanan istilah resmi untuk istilah. Ensiklopedia daring dan blog hanya untuk mencari rujukan, bukan sebagai rujukan akhir.
- Bandingkan dengan naskah: penyederhanaan boleh asal tidak mengubah makna; syarat penting (asumsi, batas berlaku, kasus khusus) tidak boleh hilang; notasi sama dengan rujukan atau dijelaskan bedanya.
- Label: WAJIB bila definisi menyimpang, rumus atau notasi salah, syarat penting hilang sehingga penonton bisa keliru, atau butir tidak bisa dirujuk sama sekali (ganti kalimatnya atau tulis sebagai pendapat, contoh, atau ilustrasi). SARAN bila benar tetapi bisa lebih tepat. LOLOS bila cocok.
- Catat semua rujukan di laporan (penulis, judul, tahun, bab atau halaman, atau URL resmi) dan salin daftar rujukan inti ke `narasi-final.md`. Rujukan yang relevan untuk penonton boleh dicantumkan di deskripsi.
- Pemeriksa ini juga dipakai di gerbang ilustrasi (rumus dan label di layar) dan gerbang deskripsi.
- Rujukan yang tidak benar-benar dibaca tidak boleh dicantumkan. Bila rujukan tidak terjangkau, katakan begitu dan beri PERIKSA, bukan LOLOS.

### Pemeriksa angka BPS (wajib bila episode menyebut data BPS)

Dijalankan oleh agen `pemeriksa-angka-bps`. Agen menjawab dua hal untuk setiap angka: sama atau tidak dengan publikasi BPS, dan masih rilis terbaru atau tidak.

- Dijalankan tiga kali: di gerbang naskah (sebelum TTS), di gerbang deskripsi, dan sebelum video diunggah, karena BPS bisa menerbitkan rilis baru di antara produksi dan jadwal tayang.
- Hasilnya `epNNN/angka-bps.json` (contoh `contoh/bps/angka-bps.json`) dan laporan `rev/A-angka-bps-pN.md`.
- `EP=epNNN python3 skrip/gerbang_bps.py` mengecek catatan itu terhadap naskah, layar, deskripsi, dan takarir. Untuk video panjang, beri foldernya sebagai argumen. Pemeriksaan kedaluwarsa setelah 7 hari (ubah lewat `BPS_UMUR_HARI`). Gerbang gagal bila ada angka bersatuan yang belum dicatat sebagai angka BPS, turunan, atau bukan BPS.
- Gerbang otomatis tidak membuka situs BPS. Lulus gerbang tanpa laporan agen belum cukup.
- `versi`: `terbaru`, `sengaja-lama` (dengan alasan), atau `usang` (WAJIB diganti).
- Bila angka diganti, semua angka turunan, gambar, deskripsi, dan komentar sematan ikut dihitung ulang. Untuk video yang sudah jadi, laporkan temuan dulu dan ubah setelah pemakai setuju.

## Gerbang kode

- Semua kode di layar dan di deskripsi dijalankan; keluarannya dicocokkan dengan naskah, layar, dan deskripsi.
- Kode deskripsi tanpa tanda lebih kecil dan lebih besar bila platform menolaknya (R: pakai `%in% 0:30`, `ceiling(p - runif(n))`; Python dan Julia bentuk setara). Jalankan ulang versi deskripsi, lalu cek dengan grep.
- Gaya kode kanal (mis. R memakai `=` untuk penugasan) diperiksa di sini.
- Syarat layar dari panel dicatat dan diperiksa di gerbang ini (mis. kode Julia dibungkus `function`, `using LinearAlgebra`).

## Protokol pemeriksa Sokrates

Setiap pemeriksa membaca semua bahan, mengajukan 4–8 pertanyaan yang menunjuk kalimat, angka, atau bingkai tertentu (asumsi, definisi, bukti, akibat, sudut pandang lain), menjawabnya dari bahan (dan dari rujukan tepercaya bila menyangkut konsep, definisi, atau fakta, dengan rujukan dicatat), memberi label, dan memberi perbaikan konkret beserta dampaknya (TTS ulang, render ulang, atau deskripsi saja). Putaran ulang hanya menilai apakah revisi menutup pertanyaan lama tanpa membuka yang baru. Selera pribadi bukan WAJIB.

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

Pemeriksa yang sama dipakai untuk gerbang lain (ilustrasi, tampilan, deskripsi) dengan bahan yang sesuai. Hasil cek otomatis yang berlabel PERIKSA harus dinilai pemeriksa pasangannya.
