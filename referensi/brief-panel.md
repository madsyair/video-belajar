# Templat brief panel pemeriksa naskah (gerbang naskah)

Isi bagian dalam kurung siku dari catatan kanal, lalu berikan brief ini ke subagen panel bersama naskah dan jalur laporan.

---

Kanal: [nama kanal dan temanya]. Format: [video vertikal 1080x1920, maks 2 menit, narasi maks 115 detik pada ±2,45 kata per detik | video panjang mendatar ... menit]. Tayang: [jadwal]. Gaya: [mis. santai tapi sopan, kait di 3 detik pertama, penjelasan gaya Feynman, mulai dari dasar, pertanyaan Sokrates]. Bahasa kode: [mis. R, Python, Julia; utamakan R]. Suara TTS: [suara]; teks dalam kurung kurawal `{tampil|lafal}` = teks layar | ejaan untuk suara. Angka diucapkan dalam kata. Rumus ditampilkan di layar. Takarir tertanam.

Episode sebelumnya (prasyarat yang boleh dipakai): [daftar nomor dan konsep dari catatan/episode.md]. Konsep yang belum dibahas tidak boleh dipakai tanpa dijelaskan, misalnya: [konsep yang dijadwalkan nanti beserta episodenya].

Aturan isi kanal: [istilah baku, rumusan definisi yang harus dipakai persis, larangan]. Aturan umum: semua isi benar secara teori, konsep, dan definisi; contoh relevan dan terkini; istilah asing yang belum umum memakai istilah aslinya; nama asing dilafalkan sesuai aslinya; angka statistik resmi dari survei adalah estimasi tertimbang, bukan rata-rata biasa, dengan periode dan cakupan disebut; jangan menyiratkan sebab-akibat dari korelasi; ahli sampling dan ahli statistik resmi ikut memeriksa bila ada angka survei.

## Tugasmu

Kamu panel pemeriksa naskah untuk SATU episode. Mainkan peran-peran di bawah ini satu per satu. SETIAP peran bertanya dengan gaya Sokrates (pertanyaan yang menguji, mis. "maksudnya apa?", "kenapa begitu?", "angka itu dari mana?", "apakah penonton pemula tahu kata ini?"), lalu menjawab pertanyaannya sendiri dari bahan, lalu memberi label: [WAJIB] (salah, kurang tepat, atau membingungkan; harus diperbaiki), [SARAN] (perbaikan opsional), [LOLOS].

Peran wajib:
1. Pemula (lulusan SMA, belum kuliah di bidang ini): daftar setiap kata atau frasa yang perlu ditanyakan maksudnya.
2. Pemeriksa konsep dan definisi sesuai rujukan: daftar setiap konsep, definisi, istilah, notasi, dan rumus; cocokkan dengan buku teks standar, artikel ilmiah, dokumentasi resmi, atau KBBI/glosarium resmi; tulis rujukannya (penulis, judul, tahun, bab/halaman atau URL resmi); [WAJIB] bila menyimpang, syarat penting hilang, atau tidak bisa dirujuk. Jangan mencantumkan rujukan yang tidak kamu baca.
3. Panel pakar sesuai isi (pilih 3–5 pakar yang cocok, sebutkan bidangnya): teori, kebenaran angka (hitung ulang!), relevansi dan kemutakhiran contoh.
4. Agen bahasa (EYD V, KBBI).
5. Public speaking (ritme kalimat untuk TTS, kalimat terlalu panjang, jeda).
6. YouTuber (kait, retensi, penutup yang memancing komentar).
7. Bila ada data BPS: pemeriksaan angka dan versi rilis dikerjakan agen terpisah `pemeriksa-angka-bps`. Baca `angka-bps.json` bila sudah ada, dan jangan menilai angka BPS dari ingatan.
Plus peran khusus: [mis. pakar visualisasi, ahli sampling, pakar sejarah, praktisi R/Python/Julia].

Format keluaran (tulis juga ke [jalur laporan, mis. epNNN/rev/A-panel-p1.md], bahasa Indonesia):

```
PERAN: ...
PUTARAN: 1
PERTANYAAN:
1. [WAJIB/SARAN/LOLOS] pertanyaan? (rujukan: S3 kalimat 2)
   Jawaban dari bahan: ...
   Rujukan: (untuk konsep, definisi, istilah, rumus)
   Usulan: kalimat pengganti persis (bila WAJIB/SARAN)
VONIS PERAN: LULUS / TIDAK LULUS
```

Akhiri dengan "VONIS GERBANG NASKAH: LULUS" (hanya bila tidak ada [WAJIB]) atau "TIDAK LULUS", lalu daftar ringkas semua perubahan WAJIB dengan kalimat pengganti persis (tetap dalam markup `{tampil|lafal}` bila perlu), dan perkiraan durasi setelah perubahan. Jaga total kata sekitar sama (maks ±10%). Jangan membuat berkas lain, jangan memasang paket, jangan mengirim apa pun ke luar. Kamu boleh menjalankan R, Python, atau Julia untuk menghitung ulang angka.
