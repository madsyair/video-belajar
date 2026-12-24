# Judul-deskripsi, halaman siap unggah, penyimpanan, dan penanda

## Gerbang deskripsi

- `judul-deskripsi.md`: judul (kait di 40 karakter pertama; maks 70 untuk video panjang), deskripsi, tag, komentar sematan.
- Tanpa tanda lebih kecil dan lebih besar di deskripsi, tag, dan komentar bila platform menolaknya.
- Deskripsi memuat kode episode yang sudah dijalankan (sesuai gaya kode kanal), sumber angka resmi dengan periode, sumber gambar bila ada potret, dan tautan repositori kode bila kanal punya. Video panjang: bab dengan penanda waktu, episode yang dirangkai, sumber sejarah atau riset, kode lengkap.
- `narasi-final.md`: naskah final + ringkasan pemeriksaan (panel, rumus, angka, tinjauan pemula).

- Angka BPS: jalankan lagi agen `pemeriksa-angka-bps` dan `gerbang_bps.py` pada deskripsi akhir dan sebelum mengunggah. Deskripsi menyebut nama rilis, periode data, dan sumber BPS. Peringatan `rilis berikutnya` ditulis di penanda dan halaman siap unggah supaya dicek ulang.

## Halaman siap unggah

Halaman pribadi per episode atau gabungan, berisi hari, tanggal, dan jam tayang di atas, video, tombol unduh MP4, deskripsi, tag, dan komentar sematan yang bisa disalin, serta berkas pendukung. Simpan salinan HTML-nya bersama hasil (`halaman-siap-unggah-YYYY-MM-DD.html`). Pemakai mengunggah dan menjadwalkan sendiri di platform. Jangan membuat halaman publik tanpa kata pemakai.

## Penyimpanan

- Simpan hasil ke tempat yang ditetapkan catatan kanal (mis. folder Drive per episode).
- Konektor penyimpanan bisa menolak berkas besar (Drive lewat konektor sekitar 7 MB). Berkas lebih besar disimpan di folder bersama proyek dan dilampirkan; katakan terus terang mana yang belum masuk.
- Setelah tiap unggahan, baca ulang metadata berkas untuk memastikan ada.

## Aturan versi `.sebelum-*`

Berkas lama tidak pernah dihapus atau ditimpa. Sebelum menyimpan versi baru dengan nama yang sama, ganti nama berkas lama menjadi `<nama>.sebelum-YYYY-MM-DD-<alasan>` (mis. `.sebelum-2026-12-21-gerak`), lalu simpan yang baru dan catat id atau jalurnya. Konektor sering hanya bisa mengubah berkas yang ia buat sendiri; berkas yang tidak bisa diganti nama dilaporkan. Untuk video panjang, revisi memakai folder sumber dan nama berkas baru (`sumber-vX`, `-vX.mp4`) supaya jejaknya utuh.

## Penanda produksi

- Nama: `PENANDA-<kanal>[-panjang]-<STATUS> (<ringkasan singkat>).md` di folder induk produksi. STATUS: `SEDANG-DIBUAT`, `DIJEDA`, atau status akhir.
- Isi: waktu diperbarui (dengan zona waktu), status tebal, yang selesai (dengan id atau jalur, durasi, LUFS, diam terlama), langkah berikutnya berurutan, hal yang belum diputuskan. Harus cukup untuk sesi lain yang tidak ikut bekerja.
- Saat status berubah: ganti nama penanda lama menjadi `<nama>.sebelum-YYYY-MM-DD-<alasan>`, lalu buat penanda baru. Saat dijeda, tulis jam lanjutnya di nama berkas.
- Tambahkan entri di berkas riwayat kanal saat episode selesai.
- Bila produksi juga dijalankan oleh jadwal otomatis lain, pastikan tidak ada dua jadwal yang mengerjakan episode yang sama.
