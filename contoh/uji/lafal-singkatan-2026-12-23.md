# Uji lafal singkatan, 23 Des 2026

Suara id-ID-ArdiNeural (edge-tts), tempo +0% dan +5%, tiga posisi kalimat (tengah, awal, akhir) per ejaan. Diukur dengan `skrip/ukur_singkatan.py` (Praat/parselmouth), ASR sherpa-onnx Whisper small sebagai pembanding. Data lengkap: `uji-lafal-singkatan-2026-12-23.json`.

## Ambang yang dipakai

- Jeda tak bersuara terpanjang di dalam singkatan ≤ 0,12 dtk.
- Rentang singkatan ≤ 0,30 dtk × jumlah huruf.
- Tanpa bunyi i (F1 < 300 Hz, F2 > 2200 Hz) ≥ 0,05 dtk bila hurufnya tidak memuat I atau Q (30 ms di tiap ujung dibuang).
- Vokal e huruf tunggal: F1 300–720 Hz, F2 ≥ 1900 Hz (batas bawah F1 turun dari 380).

## Hasil per ejaan

| Singkatan | Ejaan TTS | Lulus | Rentang (dtk) | Jeda dalam terpanjang (dtk) | Bunyi i terpanjang (dtk) | ASR |
|---|---|---|---|---|---|---|
| BPS | `B pe es` | 6/6 | 0.59–0.88 | 0.05–0.08 | 0.00–0.01 | Angka ini dihitung oleh BPS. / BPS merilis anggang itu setiap bulan. |
| BPS | `be pe es` | 0/6 | 0.57–0.81 | 0.03–0.07 | 0.06–0.09 | Angka ini dihitung oleh BPS. / BPS merilis angka itu setiap bulan. |
| BPS | `beh, peh, es` | 0/6 | 1.62–1.85 | 0.43–0.49 | 0.02–0.05 | Angka ini dihitung oleh B, P, S. / B. P. S merilis anggak itu setiap bulan. |
| IHK | `i ha ka,` | 6/6 | 0.61–0.70 | 0.05–0.06 | 0.02–0.08 | Angka ini dihitung oleh IHKA. / IHKA merilis anggak itu setiap bulan. |
| TPT | `te pe te` | 4/6 | 0.50–0.76 | 0.04–0.09 | 0.00–0.08 | Angka ini di hitung oleh TPT. / Angka ini dihitung oleh TPT. |
| TPT | `te pe T` | 6/6 | 0.51–0.80 | 0.05–0.09 | 0.00–0.04 | Angka ini dihitung oleh TPT. / Menurut data TPT, angkanya naik. |
| TPT | `T pe T` | 5/6 | 0.52–0.89 | 0.03–0.09 | 0.00–0.08 | Angka ini dihitung oleh TPT. / Menurut data TPT, angkanya naik. |
| TPT | `te pe tè` | 5/6 | 0.52–0.76 | 0.04–0.09 | 0.00–0.05 | Angka ini dihitung oleh TPT. / Menurut data TPT, angkanya naik. |
| TPAK | `te pe a ka` | 6/6 | 0.73–0.86 | 0.06–0.08 | 0.00–0.00 | Angka ini dihitung oleh TPAKA. / Menurut data TPAK, angkannya naik. |
| DPR | `de pe er` | 6/6 | 0.51–0.69 | 0.05–0.09 | 0.00–0.00 | Angka ini dihitung oleh DPR. / DPR merilis angka itu setiap bulan. |
| DKI | `D ka i` | 6/6 | 0.61–0.78 | 0.01–0.06 | 0.02–0.20 | Angka ini dihitung oleh DKI. / DKI merilis angka itu setiap bulan. |
| DKI | `de ka i` | 6/6 | 0.56–0.66 | 0.04–0.08 | 0.00–0.19 | Angka ini dihitung oleh DKI. / Angka ini dihitung oleh Dekai. |
| DKI | `dé ka i` | 6/6 | 0.56–0.66 | 0.04–0.07 | 0.00–0.16 | Angka ini dihitung oleh DKI. / DKI merilis angka itu setiap bulan. |

## Kesimpulan

- Ejaan yang dipakai: BPS `B pe es`, IHK `i ha ka,`, TPT `te pe T`, TPAK `te pe a ka`, DPR `de pe er`, DKI `D ka i`.
- B selalu ditulis "B": "be" polos terbaca "bi" di semua posisi.
- Huruf ber-e di akhir singkatan ditulis huruf besar: "te" di akhir bergeser ke "ti" sebelum koma (TPT `te pe te` gagal di posisi tengah).
- Koma sesudah singkatan bila huruf akhir menyatu dengan kata berikutnya (IHK: "ka bulan" terdengar "kabulan").
- Ejaan lama `beh, peh, es` gagal di ambang pendek: rentang 1,6–1,9 dtk dan jeda 0,43–0,49 dtk.
- DKI dan IHK memuat huruf I, jadi pemeriksa bunyi i tidak dipakai; ASR menulis "DKI" untuk `D ka i` di semua posisi, sedangkan `de ka i` sering terdengar "dekai".
- TPAK: ASR kadang menulis "TPA akan" atau "TPAKA" di awal kalimat; ukuran vokal dan jeda lulus. Dengarkan ulang di episode bila TPAK di awal kalimat.
