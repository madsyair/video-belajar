"""Gerbang angka BPS: EP=epNNN python3 skrip/gerbang_bps.py   (atau: python3 skrip/gerbang_bps.py FOLDER_EPISODE)
Membaca angka-bps.json (ditulis agen pemeriksa-angka-bps) dan teks episode, lalu mengecek:
(1) episode yang menyebut data BPS punya catatan; (2) tiap angka di catatan benar ada di teks, sama dengan nilai sumber
(boleh dibulatkan), dan periodenya disebut; (3) rilis dan rilis terbaru tercatat dengan tautan, versi tidak usang;
(4) setiap angka bersatuan (%, orang, juta, ...) di teks sudah tercatat sebagai angka BPS, turunan, atau bukan BPS, dan turunannya ada di teks;
(5) pemeriksaan belum lewat BPS_UMUR_HARI hari (bawaan 7).
Gerbang ini tidak membuka situs BPS, tidak menghitung ulang turunan,
dan tidak menangkap angka tanpa satuan; kebenaran sumber tetap tugas agen.
Keluaran: rev/gerbang-bps.json; kode keluar 0 = lulus, 1 = tidak lulus."""
import datetime as dt, glob, json, os, re, sys
from decimal import Decimal
from urllib.parse import urlparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

BERKAS = ["naskah.py", "naskah.json", "narasi-final.md", "scenes.py", "gerak_tambah.py", "render.py", "judul-deskripsi*.md", "deskripsi*.md", "*.srt"]
SEBUT = re.compile(r"\b(BPS|Badan Pusat Statistik|Susenas|Sakernas|Supas|Sensus Penduduk|Sensus Pertanian|Sensus Ekonomi|"
                   r"TPT|TPAK|IHK|(?:tingkat|angka) (?:kemiskinan|pengangguran|inflasi)|penduduk miskin|garis kemiskinan)\b", re.I)
SAT = {k: i for i, k in enumerate("nol satu dua tiga empat lima enam tujuh delapan sembilan".split())}
SKALA = {"ribu": 10**3, "juta": 10**6, "miliar": 10**9, "triliun": 10**12}
KATA = r"(?:nol|satu|dua|tiga|empat|lima|enam|tujuh|delapan|sembilan|sepuluh|sebelas|seratus|seribu|belas|puluh|ratus|ribu)"
SATUAN = r"(?:%|poin persen|(?:juta|miliar|triliun)(?: (?:orang|jiwa|penduduk|rupiah))?|orang|jiwa|penduduk|rupiah)"


def nilai_kata(kata):
    """["dua","ribu","dua","puluh"] -> 2020"""
    total = grup = satu = 0
    for k in kata:
        if k in SAT: satu = SAT[k]
        elif k == "sepuluh": grup += 10
        elif k == "sebelas": grup += 11
        elif k == "seratus": grup += 100
        elif k == "seribu": total += 1000
        elif k == "belas": grup += 10 + satu; satu = 0
        elif k == "puluh": grup += 10 * satu; satu = 0
        elif k == "ratus": grup += 100 * satu; satu = 0
        elif k == "ribu": total += 1000 * (grup + satu); grup = satu = 0
    return total + grup + satu


def rapikan(s):
    """samakan bentuk angka: kata jadi angka, 1.000 jadi 1000, 5 ribu jadi 5000, persen jadi %"""
    s = re.sub(r"\{([^|{}]*)\|[^{}]*\}", r"\1", s)                    # {tampil|lafal} -> tampil
    s = re.sub(r"[\"'][+-]\d+(?:%|Hz)[\"']", " ", s)                  # setelan tempo dan nada TTS
    s = " ".join(s.lower().split())
    s = re.sub(rf"\b({KATA}(?: {KATA})*)(?: koma ((?:{'|'.join(SAT)})(?: (?:{'|'.join(SAT)}))*))?\b",
               lambda m: str(nilai_kata(m[1].split())) + ("," + "".join(str(SAT[k]) for k in m[2].split()) if m[2] else ""), s)
    s = re.sub(r"(?<![\d.,])[1-9]\d{0,2}(?:\.\d{3})+(?![\d.]*\d)", lambda m: m[0].replace(".", ""), s)
    s = re.sub(r"(?<![\d.,])(\d+(?:,\d+)?) ribu\b", lambda m: f"{int(Decimal(m[1].replace(',', '.')) * 1000)}", s)
    s = re.sub(r"(\d) ?(?:persen poin|poin persen)\b", r"\1 poin persen", s)
    return re.sub(r"(\d) ?(?:%|persen\b)", r"\1%", s)


def ada(butir, teks):
    return re.search(rf"(?<![\d.,]){re.escape(rapikan(butir))}(?![\w]|[.,]\d)", teks) is not None


def besaran(s):
    """(nilai, setengah satuan digit terakhir) dari "22,7 juta"; None bila tidak berisi angka"""
    m = re.search(r"(-?\d+)(?:,(\d+))?(?: (juta|miliar|triliun))?", rapikan(s))
    if not m: return None
    k = SKALA.get(m[3], 1)
    return Decimal(f"{m[1]}.{m[2] or 0}") * k, Decimal(5) * k / Decimal(10) ** (len(m[2] or "") + 1)


def sama(tampil, sumber):
    """tampil = sumber, atau pembulatan sumber ke ketelitian yang ditampilkan; satuan persen harus sama"""
    a, b = besaran(tampil), besaran(sumber)
    if not a or not b or ("%" in rapikan(tampil)) != ("%" in rapikan(sumber)): return False
    return abs(a[0] - b[0]) <= a[1]


def tanggal(v):
    try: return dt.date.fromisoformat(v)
    except (TypeError, ValueError): return None


def situs_bps(url):
    h = urlparse(url or "").hostname or ""
    return h == "bps.go.id" or h.endswith(".bps.go.id")


def periksa(folder, hari_ini):
    gagal, ingat, isi = [], [], {}
    for pola in BERKAS:
        for f in sorted(glob.glob(os.path.join(glob.escape(folder), pola))):
            isi[os.path.basename(f)] = open(f, encoding="utf-8").read()
    if not isi: return {"LULUS": False, "gagal": [f"tidak ada berkas naskah atau deskripsi di {folder}"]}
    jalur = os.path.join(folder, "angka-bps.json")
    if not os.path.exists(jalur):
        kena = sorted({m[0] for t in isi.values() for m in SEBUT.finditer(re.sub(r"\{([^|{}]*)\|[^{}]*\}", r"\1", t))})
        if not kena: return {"LULUS": True, "gagal": [], "ingat": ["episode tidak menyebut data BPS"]}
        return {"LULUS": False, "gagal": [f"menyebut {', '.join(kena)} tetapi angka-bps.json belum ada; jalankan agen pemeriksa-angka-bps"]}
    c = json.load(open(jalur, encoding="utf-8"))
    teks = {n: rapikan(t) for n, t in isi.items()}; semua = "\n".join(teks.values())
    video = [s for n, s in teks.items() if "deskripsi" not in n]

    d = tanggal(c.get("diperiksa")); batas = int(os.environ.get("BPS_UMUR_HARI", "7"))
    if not d or d > hari_ini: gagal.append("tanggal 'diperiksa' kosong atau tidak sah")
    elif (hari_ini - d).days > batas: gagal.append(f"pemeriksaan sudah {(hari_ini - d).days} hari (batas {batas}); periksa ulang versi rilisnya")
    tayang = tanggal(c.get("tayang"))
    if not c.get("angka"): gagal.append("daftar 'angka' kosong")

    letak = {}
    for i, a in enumerate(c.get("angka", []), 1):
        nama = f"{i}. {a.get('indikator', '?')} {a.get('periode', '')}".strip()
        def salah(p): gagal.append(f"{nama}: {p}")
        for k in ("indikator", "jenis", "cakupan", "periode", "nilai_sumber", "tampil"):
            if not a.get(k): salah(f"'{k}' kosong")
        if a.get("status") != "COCOK": salah(f"status {a.get('status') or 'kosong'}")
        for t in a.get("tampil", []):
            letak[t] = [n for n, s in teks.items() if ada(t, s)]
            if not letak[t]: salah(f"'{t}' tidak ditemukan di teks episode")
            if a.get("nilai_sumber") and not sama(t, a["nilai_sumber"]): salah(f"'{t}' tidak sama dengan nilai sumber {a['nilai_sumber']}")
        if a.get("periode") and rapikan(a["periode"]) not in semua: salah(f"periode '{a['periode']}' tidak disebut di teks episode")
        r, b = a.get("rilis") or {}, a.get("rilis_terbaru") or {}
        for n, x in (("rilis", r), ("rilis_terbaru", b)):
            if not tanggal(x.get("tanggal")): salah(f"tanggal {n} kosong atau tidak sah")
            if not situs_bps(x.get("url")): salah(f"tautan {n} bukan situs bps.go.id")
        lama = (tanggal(r.get("tanggal")) or hari_ini) < (tanggal(b.get("tanggal")) or hari_ini)
        v = a.get("versi")
        if v == "terbaru" and lama: salah(f"ditulis terbaru, padahal ada rilis {b.get('tanggal')} ({b.get('periode')})")
        elif v == "sengaja-lama" and not a.get("alasan_versi"): salah("versi sengaja-lama tanpa 'alasan_versi'")
        elif v == "sengaja-lama" and a.get("periode") and video and not any(rapikan(a["periode"]) in s for s in video):
            salah(f"versi sengaja-lama, tetapi periode '{a['periode']}' hanya disebut di deskripsi, tidak di video")
        elif v == "usang": salah(f"rilis usang; terbaru {b.get('tanggal')} ({b.get('periode')})")
        elif v not in ("terbaru", "sengaja-lama"): salah(f"versi '{v}' tidak dikenal")
        situs = {urlparse(k.get("url", "")).hostname for k in a.get("konfirmasi", [])} - {None}
        if a.get("dibaca_dari") == "bps":
            if not situs: ingat.append(f"{nama}: belum ada konfirmasi berita utama")
        elif a.get("dibaca_dari") in ("salinan-brs", "berita"):
            ingat.append(f"{nama}: halaman BPS belum terbaca langsung (dibaca dari {a['dibaca_dari']})")
            if a["dibaca_dari"] == "berita" and len(situs) < 2: salah("dibaca dari berita, perlu dua situs berita independen")
        else: salah("'dibaca_dari' harus bps, salinan-brs, atau berita")
        n = tanggal((a.get("rilis_berikutnya") or {}).get("tanggal"))
        if n and tayang and n <= tayang: ingat.append(f"{nama}: rilis berikutnya sekitar {n}, sebelum tayang {tayang}; cek ulang sebelum diunggah")

    for t in c.get("turunan", []):
        if not t.get("rumus"): gagal.append(f"turunan '{t.get('tampil')}' tanpa rumus")
        if not t.get("tampil") or not ada(t["tampil"], semua): gagal.append(f"turunan '{t.get('tampil')}' tidak ditemukan di teks episode")
    for t in c.get("bukan_bps", []):
        if not t.get("alasan"): gagal.append(f"bukan_bps '{t.get('tampil')}' tanpa alasan")
    catat = [t for a in c.get("angka", []) for t in a.get("tampil", [])] + [t.get("tampil", "") for k in ("turunan", "bukan_bps") for t in c.get(k, [])]
    kenal = {(x[0], "%" in rapikan(t)) for t in catat if (x := besaran(t))}
    for n, s in teks.items():
        sisa = sorted({m[0] for m in re.finditer(rf"(?<![\d.,])\d+(?:,\d+)? ?{SATUAN}(?!\w)", s) if (besaran(m[0])[0], "%" in m[0]) not in kenal})
        if sisa: gagal.append(f"{n}: belum tercatat: {'; '.join(sisa)}")
    return {"LULUS": not gagal, "gagal": gagal, "ingat": ingat, "letak": letak}


if __name__ == "__main__":
    if len(sys.argv) > 1: folder = sys.argv[1]
    else:
        import konfig as K
        folder = K.folder_ep()[1]
    h = periksa(folder, dt.date.today())
    os.makedirs(os.path.join(folder, "rev"), exist_ok=True)
    json.dump(h, open(os.path.join(folder, "rev", "gerbang-bps.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(json.dumps(h, indent=1, ensure_ascii=False))
    sys.exit(0 if h["LULUS"] else 1)
