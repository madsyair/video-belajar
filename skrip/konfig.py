"""Konfigurasi bersama skrip video-belajar.

Urutan pembacaan: variabel lingkungan > kanal.json > nilai bawaan.
- VB_KERJA  : folder kerja kanal (bawaan: folder saat ini). Episode ada di VB_KERJA/<EP>/.
- VB_KANAL  : jalur kanal.json (bawaan: VB_KERJA/kanal.json). Contoh isi: kanal.contoh.json di akar skill.
- EP        : nama folder episode pendek, mis. ep015.
- PJ        : folder video panjang, mis. VB_KERJA/s02 (dipakai skrip di skrip/panjang/).
Kunci kanal.json dan variabel lingkungannya ada di referensi/konfigurasi-kanal.md.
"""
import glob, json, os

KERJA = os.path.abspath(os.environ.get("VB_KERJA", os.getcwd()))
_jalur = os.environ.get("VB_KANAL", os.path.join(KERJA, "kanal.json"))
_cfg = json.load(open(_jalur, encoding="utf-8")) if os.path.exists(_jalur) else {}


def ambil(kunci, env, bawaan):
    """nilai dari variabel lingkungan env, lalu kanal.json[kunci], lalu bawaan"""
    v = os.environ.get(env)
    if v not in (None, ""):
        return v
    v = _cfg.get(kunci)
    return bawaan if v in (None, "") else v


def jalur(v):
    """jalur relatif dibaca dari VB_KERJA; ~ diperluas; kosong tetap kosong"""
    if not v: return v
    v = os.path.expanduser(str(v))
    return v if os.path.isabs(v) else os.path.join(KERJA, v)


LIB = os.path.dirname(os.path.abspath(__file__))
PREFIKS = ambil("prefiks_berkas", "VB_PREFIKS", "video")          # nama berkas: <prefiks>-epNNN.mp4
NAMA = ambil("nama_kanal", "VB_NAMA", "Nama Kanal")
SLOGAN = ambil("slogan", "VB_SLOGAN", "Belajar pelan-pelan, paham beneran")
HANDLE = ambil("handle", "VB_HANDLE", "")                         # mis. @kanalanda; kosong = tidak ditampilkan
AJAKAN = ambil("ajakan_penutup", "VB_AJAKAN", "Subscribe biar nggak ketinggalan")
JADWAL_PENDEK = ambil("jadwal_pendek", "VB_JADWAL_PENDEK", "Sampai besok!")
JADWAL_PANJANG = ambil("jadwal_panjang", "VB_JADWAL_PANJANG", "Video panjang baru tiap pekan")
LABEL_PANJANG = ambil("label_panjang", "VB_LABEL_PANJANG", "Video panjang")
LOGO = jalur(ambil("logo", "VB_LOGO", ""))                               # PNG opsional untuk pembuka/penutup dan video panjang
MEREK = jalur(ambil("folder_merek", "VB_MEREK", "merek"))
MUSIK = jalur(ambil("trek_musik", "VB_MUSIK", "musik/trek.mp3"))
SUARA = ambil("suara_tts", "VB_SUARA", "id-ID-ArdiNeural")
ASR = jalur(ambil("model_asr", "VB_ASR", "~/asr/sherpa-onnx-whisper-small"))
CRF = ambil("crf", "CRF", "28")
PEMBUKA_S = float(ambil("pembuka_detik", "VB_PEMBUKA_S", 1.2))
PENUTUP_S = float(ambil("penutup_detik", "VB_PENUTUP_S", 3.0))


def folder_ep():
    """-> (EP, folder episode); EP wajib diisi lewat variabel lingkungan"""
    ep = os.environ["EP"]
    return ep, os.path.join(KERJA, ep)


def folder_panjang():
    """folder kerja video panjang (PJ), bawaan VB_KERJA"""
    return os.path.abspath(os.environ.get("PJ", KERJA))


def nama_video(ep, musik=False):
    return f"{PREFIKS}-{ep}{'-musik' if musik else ''}.mp4"


def berkas_merek(jenis, mendatar=False):
    """jenis: 'pembuka' atau 'penutup'; mendatar=True untuk versi 16:9"""
    return os.path.join(MEREK, f"{jenis}{'-169' if mendatar else ''}.mp4")


def pengenal_asr(threads=4):
    """Whisper sherpa-onnx dari folder VB_ASR (berkas *encoder.int8.onnx, *decoder.int8.onnx, *tokens.txt)"""
    import sherpa_onnx

    def cari(pola):
        h = sorted(glob.glob(os.path.join(ASR, pola)))
        if not h:
            raise SystemExit(f"model ASR tidak ditemukan: {os.path.join(ASR, pola)} (atur VB_ASR)")
        return h[0]

    return sherpa_onnx.OfflineRecognizer.from_whisper(
        encoder=cari("*encoder.int8.onnx"), decoder=cari("*decoder.int8.onnx"), tokens=cari("*tokens.txt"),
        language=ambil("bahasa_asr", "VB_BAHASA_ASR", "id"), task="transcribe", num_threads=threads)


def siapkan_proxy():
    """Bila ada bundel CA proxy (~/.ccr/ca-bundle.crt), arahkan certifi ke sana. Kembalikan alamat proxy HTTPS bila ada."""
    ca = os.path.expanduser(os.environ.get("VB_CA", "~/.ccr/ca-bundle.crt"))
    if os.path.exists(ca):
        import certifi
        certifi.where = lambda: ca
    return os.environ.get("HTTPS_PROXY")
